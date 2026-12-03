"""Fetch the irrigation-source data of the Nov27 extension (pilot/extension_downloads.md items 8-9), approved by the
analyst on 2026-11-30. Raw files go to merged_datasets/extension_downloads_2026-11-30/raw/ (never edited).
  Colorado  CDSS irrigated lands: Republican basin (2010, 2015-2023) and Division 1 (1956-2020) file geodatabases
  Oklahoma  OWRB water rights map service: permitted groundwater wells (layer 5) and dedicated lands (layer 6) of
            the 9 aquifer counties, every field except ENTITY_NAME (permit holder's name: no personal data)
  Nebraska  not reachable from this network (*.ne.gov refuses connections); see SOURCES.md for the Colab route
Run:  python -m pilot.replication.fetch_extension
"""
import json
import os
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "merged_datasets", "extension_downloads_2026-11-30")
RAW = os.path.join(ROOT, "raw")
CO = ["Republican_Irrigated_FGB.zip", "Div1_Irrigated_Lands_gdb.zip"]
OK_URL = "https://owrb.csa.ou.edu/server/rest/services/Water_Rights/Water_Rights/MapServer"
OK_COUNTIES = ["Beaver", "Beckham", "Cimarron", "Dewey", "Ellis", "Harper", "Roger Mills", "Texas", "Woodward"]
OK_LAYERS = {5: "ok_permitted_groundwater_wells", 6: "ok_dedicated_lands", 3: "ok_sw_areas_of_use"}
UA = {"User-Agent": "research-data-fetch (python urllib)"}


def get(url, path=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        data = r.read()
    if path:
        with open(path, "wb") as f:
            f.write(data)
    return data


def ok_layer(layer):
    """All features of one layer in the 9 counties, paged by OBJECTID (service max 2000), without ENTITY_NAME."""
    meta = json.loads(get(f"{OK_URL}/{layer}?f=json"))
    fields = [f["name"] for f in meta["fields"] if f["name"] not in ("ENTITY_NAME", "SHAPE")]
    where = "COUNTY IN (" + ",".join(f"'{c}'" for c in OK_COUNTIES) + ")"
    ids = json.loads(get(f"{OK_URL}/{layer}/query?" + urllib.parse.urlencode(
        dict(where=where, returnIdsOnly="true", f="json"))))["objectIds"]
    ids = sorted(ids)
    feats = []
    for i in range(0, len(ids), 1000):
        q = dict(objectIds=",".join(map(str, ids[i:i + 1000])), outFields=",".join(fields), outSR=4326, f="geojson")
        feats += json.loads(get(f"{OK_URL}/{layer}/query?" + urllib.parse.urlencode(q)))["features"]
    assert len(feats) == len(ids), (layer, len(feats), len(ids))
    assert all("ENTITY_NAME" not in f["properties"] for f in feats)
    return dict(type="FeatureCollection", features=feats)


def compile_gpkg():
    """compiled/irrigation_source_CO_OK.gpkg (EPSG:5070): Colorado irrigated parcels with their supply class
    (groundwater only / surface water only / both / none, from GW_ID* and SW_WDID*), Republican basin wells without
    WELL_NAME (often an owner's name), and the Oklahoma wells and dedicated lands (irrigation flag)."""
    import glob
    import geopandas as gpd
    import pandas as pd
    import pyogrio
    out = os.path.join(ROOT, "compiled")
    os.makedirs(out, exist_ok=True)
    gp = os.path.join(out, "irrigation_source_CO_OK.gpkg")
    if os.path.exists(gp):
        os.remove(gp)
    keep = ["CAL_YEAR", "DIV", "DISTRICT", "PARCEL_ID", "CROP_TYPE", "IRRIG_TYPE", "ACRES"]
    parcels = []
    for g, pre, yrs in ((glob.glob(f"{RAW}/extracted/Republican_Irrigated_FGB/**/*.gdb", recursive=True)[0],
                         "Repub_Irrig_", range(2010, 2026)),
                        (glob.glob(f"{RAW}/extracted/Div1_Irrigated_Lands_gdb/**/*.gdb", recursive=True)[0],
                         "Div1_Irrig_", (2010, 2015, 2020))):
        layers = {n for n, _ in pyogrio.list_layers(g)}
        for y in yrs:
            if f"{pre}{y}" not in layers:
                continue
            d = gpd.read_file(g, layer=f"{pre}{y}").to_crs(5070)
            d.geometry = d.geometry.force_2d()
            filled = lambda x: x.fillna("").astype(str).apply(lambda c: c.str.strip()).ne("").any(axis=1)
            sw, gw = filled(d.filter(like="SW_WDID")), filled(d.filter(regex="^GW_ID"))    # empty = ' ' in CDSS
            d["supply"] = (gw & ~sw).map({True: "groundwater only"}).fillna("")
            d.loc[sw & ~gw, "supply"] = "surface water only"
            d.loc[sw & gw, "supply"] = "both"
            d.loc[~sw & ~gw, "supply"] = "none recorded"
            d["source_layer"] = f"{pre}{y}"
            parcels.append(d[keep + ["supply", "source_layer", "geometry"]])
    p = pd.concat(parcels, ignore_index=True)
    p.to_file(gp, layer="co_irrigated_parcels", driver="GPKG")
    g = glob.glob(f"{RAW}/extracted/Republican_Irrigated_FGB/**/*.gdb", recursive=True)[0]
    w = gpd.read_file(g, layer="Repub_Wells_2024").drop(columns=["WELL_NAME"]).to_crs(5070)
    w.geometry = w.geometry.force_2d()
    w.to_file(gp, layer="co_republican_wells_2024", driver="GPKG")
    for name in OK_LAYERS.values():
        o = gpd.read_file(os.path.join(RAW, f"{name}.geojson")).to_crs(5070)
        assert "ENTITY_NAME" not in o.columns
        o["irrigation"] = o.PRIMARY_PURPOSE.astype(str).str.contains("rrig", case=False)
        o.to_file(gp, layer=name, driver="GPKG")
    summ = p.groupby(["source_layer", "supply"]).ACRES.agg(["size", "sum"]).round(0)
    print(summ.to_string())
    return summ


CO_DWR = "https://dwr.state.co.us/Rest/GET/api/v2/groundwater/waterlevels/wells/"
CO_DWR_COUNTIES = ["ADAMS", "ARAPAHOE", "ELBERT", "KIT CARSON", "LINCOLN", "LOGAN", "MORGAN", "PHILLIPS", "SEDGWICK",
                   "WASHINGTON", "WELD", "YUMA"]          # within D23's 40 km of the colorado_ext counties
CO_DROP = ("wellName", "contact")                       # owner / contact names: never stored


def co_dwr():
    """Colorado DWR water-level measurements per county (all years), without owner or contact names."""
    out = os.path.join(RAW, "co_dwr_waterlevels")
    os.makedirs(out, exist_ok=True)
    for c in CO_DWR_COUNTIES:
        p = os.path.join(out, f"{c.replace(' ', '_').lower()}.json")
        if os.path.exists(p):
            continue
        rows, page = [], 1
        while True:
            q = urllib.parse.urlencode(dict(format="json", county=c, pageSize=50000, pageIndex=page))
            d = json.loads(get(f"{CO_DWR}?{q}"))
            rows += [{k: v for k, v in r.items() if k not in CO_DROP} for r in d["ResultList"]]
            if page >= d.get("PageCount", 1):
                break
            page += 1
        assert all(k not in r for r in rows for k in CO_DROP)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(rows, fh)
        print(c, len(rows), "measurements", flush=True)


def co_dwr_measurements(pause=0.3):
    """Every measurement of the DWR wells whose record overlaps 2011-2024 (one request per well, sequential),
    joined to the well's location; owner and contact names dropped. Writes co_dwr_measurements.json (resumable)."""
    import glob
    import time
    src = os.path.join(RAW, "co_dwr_waterlevels")
    p = os.path.join(RAW, "co_dwr_measurements.json")
    done = json.load(open(p)) if os.path.exists(p) else {}
    wells = [r for f in sorted(glob.glob(f"{src}/*.json")) for r in json.load(open(f))
             if (r.get("porEnd") or "")[:4] >= "2011" and (r.get("porStart") or "9")[:4] <= "2024"]
    for i, w in enumerate(wells):
        k = str(w["wellId"])
        if k in done:
            continue
        url = f"{CO_DWR.replace('/wells/', '/wellmeasurements/')}?" + urllib.parse.urlencode(
            dict(format="json", wellId=k, pageSize=5000))
        for attempt in range(5):                       # the DWR server resets connections now and then
            try:
                d = json.loads(get(url))
                break
            except OSError as e:
                print(f"well {k}: {e}; retry in {30 * (attempt + 1)} s", flush=True)
                json.dump(done, open(p, "w"))
                time.sleep(30 * (attempt + 1))
        else:
            raise RuntimeError(f"DWR well {k} failed 5 times; rerun to resume")
        done[k] = dict(latitude=w.get("latitude"), longitude=w.get("longitude"), usgsSiteId=w.get("usgsSiteId"),
                       aquifers=w.get("aquifers"), county=w.get("county"), elevation=w.get("elevation"),
                       m=[(r.get("measurementDate"), r.get("depthToWater")) for r in d["ResultList"]])
        if i % 100 == 0:
            json.dump(done, open(p, "w"))
            print(f"{i}/{len(wells)} wells", flush=True)
        time.sleep(pause)
    json.dump(done, open(p, "w"))
    print(len(done), "wells,", sum(len(v["m"]) for v in done.values()), "measurements", flush=True)


def main():
    os.makedirs(RAW, exist_ok=True)
    co_dwr()
    co_dwr_measurements()
    for f in CO:
        p = os.path.join(RAW, f)
        if not os.path.exists(p):
            get(f"https://dnrftp.state.co.us/CDSS/GIS/{f}", p)
        print(f, os.path.getsize(p), "bytes", flush=True)
    for layer, name in OK_LAYERS.items():
        p = os.path.join(RAW, f"{name}.geojson")
        if not os.path.exists(p):
            with open(p, "w", encoding="utf-8") as fh:
                json.dump(ok_layer(layer), fh)
        print(name, os.path.getsize(p), "bytes", flush=True)
    compile_gpkg()


if __name__ == "__main__":
    main()
