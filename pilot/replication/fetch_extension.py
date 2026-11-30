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
OK_LAYERS = {5: "ok_permitted_groundwater_wells", 6: "ok_dedicated_lands"}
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


def main():
    os.makedirs(RAW, exist_ok=True)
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
