"""wells.nc - the study wells: the 485 RpSy wells (Malakar et al. 2025) first, then every other USGS well in the
conterminous US with a daily water-level record (parameter 72019, depth below land surface) for Stage 4.

Site information (aquifer codes and type, well and hole depth, land-surface altitude, HUC, state/county) comes
from the USGS NWIS site service; Malakar's own attributes (well depth, van Genuchten n/alpha used for RpSyu,
nearest NHD flowline) are kept for the 485 wells. Daily-series spans per statistic come from the USGS Water Data API.
"""
import glob
import os
from collections import defaultdict

import numpy as np
import pandas as pd

import ptx
from ptx import E

log, run, _ = ptx.start("wells")
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/time-series-metadata/items"
SITE = "https://waterservices.usgs.gov/nwis/site/"
NOT_CONUS = {"02", "15", "60", "66", "69", "72", "78"}          # AK, HI, territories (PRISM covers CONUS only)
PRISM_BOX = (-125.0208, 24.0625, -66.4792, 49.9375)

# ---- the 485 RpSy wells -------------------------------------------------------------------------------------
data = os.path.join(ptx.MALAKAR, "RpSy Data", "RpSy Data")
mal_ids = sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(data, "*.csv")))
assert len(mal_ids) == 485, len(mal_ids)
info = pd.read_excel(os.path.join(data, "Site information for all selected wells.xlsx"), dtype={"ID": str})
vg = pd.read_excel(os.path.join(ptx.MALAKAR, "RpSyu_calculations", "RpSyu_calculations", "Van Genutchen Params.xlsx"),
                   dtype={"ID": str})
ns = pd.read_excel(glob.glob(os.path.join(ptx.MALAKAR, "Comparison*", "Comparison*", "NearestStreamAttributes.xlsx"))[0],
                   dtype={"ID": str})
span = pd.read_csv(r"H:\MSU_GWR\data\malakar_2025_zenodo_13323242\well_summary.csv", dtype={"site": str})
for df in (info, vg, ns):
    if set(df["ID"]) != set(mal_ids):
        raise E.DataIntegrityError("Malakar tables do not list the same 485 wells as the RpSy files")

# ---- every daily 72019 series (Water Data API) ----------------------------------------------------------------
series, url, params = [], API, dict(f="json", parameter_code="72019", computation_period_identifier="Daily",
                                    limit=10000, skipGeometry="true")
while url:
    d = ptx.get(run, url, params).json()
    series += [f["properties"] for f in d["features"]]
    url, params = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None), None
spans = defaultdict(dict)
for s in series:
    agency, _, site = s["monitoring_location_id"].partition("-")
    if agency != "USGS":
        continue
    k = s.get("computation_identifier") or s.get("statistic_id")
    b, e = (s.get("begin") or "")[:10], (s.get("end") or "")[:10]
    lo, hi = spans[site].get(k, ("", ""))                     # a site may have several series per statistic
    spans[site][k] = (min(x for x in (lo, b) if x) if (lo or b) else "", max(hi, e))
log.info("%d daily 72019 series at %d USGS sites", len(series), len(spans))

# ---- NWIS site information, 100 sites per request -------------------------------------------------------------
want = sorted(set(spans) | set(mal_ids))
rows, head = [], None
for i in range(0, len(want), 100):
    r = ptx.get(run, SITE, dict(format="rdb", sites=",".join(want[i:i + 100]), siteOutput="expanded", siteStatus="all"))
    h, rr = ptx.rdb(r.text) if r is not None else ([], [])
    head = head or h
    rows += rr
site = pd.DataFrame(rows, columns=head).drop_duplicates("site_no").set_index("site_no")
missing = [s for s in mal_ids if s not in site.index]
if missing:
    raise E.DataIntegrityError(f"NWIS has no site record for {len(missing)} RpSy wells: {missing[:5]}")

lat = pd.to_numeric(site["dec_lat_va"], errors="coerce")
lon = pd.to_numeric(site["dec_long_va"], errors="coerce")
conus = (~site["state_cd"].isin(NOT_CONUS) & lat.between(PRISM_BOX[1], PRISM_BOX[3])
         & lon.between(PRISM_BOX[0], PRISM_BOX[2]))
stage4 = sorted(s for s in spans if s in site.index and conus[s] and s not in set(mal_ids))
order = mal_ids + stage4
log.info("Wells: %d RpSy + %d Stage 4 (CONUS, daily 72019) = %d", len(mal_ids), len(stage4), len(order))

# ---- the table -------------------------------------------------------------------------------------------------
S = site.loc[order]


def col(name, numeric=False):
    v = S[name] if name in S else pd.Series([""] * len(S), index=S.index)
    return pd.to_numeric(v, errors="coerce").astype("float64").values if numeric else v.fillna("").astype(str).values


def mal(df, column, numeric=True):
    m = df.set_index("ID")[column].reindex(order)
    return m.astype("float64").values if numeric else m.fillna("").astype(str).values


sp = span.set_index("site").reindex(order)
stats = ["Mean", "Max", "Min", "Median"]
coords = {
    "site_no": (("well",), np.array(order), dict(long_name="USGS site number")),
    "in_malakar": (("well",), np.array([1] * len(mal_ids) + [0] * len(stage4), "i1"),
                   dict(long_name="1 = one of the 485 RpSy wells (Malakar et al. 2025); 0 = Stage 4 well",
                        flag_values=np.array([0, 1], "i1"), flag_meanings="stage4 rpsy_well")),
    "lat": (("well",), lat.loc[order].values, dict(units="degrees_north", long_name="dec_lat_va (NWIS)")),
    "lon": (("well",), lon.loc[order].values, dict(units="degrees_east", long_name="dec_long_va (NWIS)")),
    "coord_datum": (("well",), col("dec_coord_datum_cd"), dict(long_name="datum of lat/lon (NWIS)")),
    "station_nm": (("well",), col("station_nm"), {}),
    "state_cd": (("well",), col("state_cd"), dict(long_name="state FIPS code")),
    "county_cd": (("well",), col("county_cd"), dict(long_name="county FIPS code")),
    "huc_cd": (("well",), col("huc_cd"), dict(long_name="hydrologic unit code")),
    "alt_va": (("well",), col("alt_va", True), dict(units="ft", long_name="land-surface altitude")),
    "alt_datum_cd": (("well",), col("alt_datum_cd"), {}),
    "well_depth_va": (("well",), col("well_depth_va", True), dict(units="ft", long_name="well depth below land surface")),
    "hole_depth_va": (("well",), col("hole_depth_va", True), dict(units="ft", long_name="hole depth below land surface")),
    "nat_aqfr_cd": (("well",), col("nat_aqfr_cd"), dict(long_name="national aquifer code (USGS principal aquifer)")),
    "aqfr_cd": (("well",), col("aqfr_cd"), dict(long_name="local aquifer code")),
    "aqfr_type_cd": (("well",), col("aqfr_type_cd"),
                     dict(long_name="aquifer type: U unconfined single, N unconfined multiple, C confined single, "
                                    "M confined multiple, X mixed")),
    "construction_dt": (("well",), col("construction_dt"), dict(long_name="construction date (YYYYMMDD, NWIS)")),
    "malakar_depth": (("well",), mal(info, "depth (m)"), dict(units="m", long_name="well depth in Malakar's site table")),
    "vg_n": (("well",), mal(vg, "n"), dict(long_name="van Genuchten n (POLARIS 100-200 cm), used for RpSyu")),
    "vg_alpha": (("well",), mal(vg, "alpha"), dict(units="log10(kPa-1)", long_name="van Genuchten alpha (POLARIS)")),
    "malakar_stream_dist": (("well",), mal(ns, "NEAR_DIST"),
                            dict(units="m", long_name="distance to the nearest NHD flowline (Malakar; -1 none found)")),
    "malakar_stream_comid": (("well",), mal(ns, "COMID"), dict(long_name="NHDPlus COMID of that flowline")),
    "malakar_stream_name": (("well",), mal(ns, "GNIS_NAME", False), {}),
    "malakar_stream_ftype": (("well",), mal(ns, "FTYPE", False), {}),
    "rpsy_start": (("well",), sp["start"].fillna("").astype(str).str[:10].values, dict(long_name="first RpSy day")),
    "rpsy_end": (("well",), sp["end"].fillna("").astype(str).str[:10].values, dict(long_name="last RpSy day")),
}
for st in stats:
    coords[f"dv_{st.lower()}_begin"] = (("well",), np.array([spans.get(s, {}).get(st, ("", ""))[0] for s in order]),
                                        dict(long_name=f"first day of the daily {st} 72019 series (Water Data API)"))
    coords[f"dv_{st.lower()}_end"] = (("well",), np.array([spans.get(s, {}).get(st, ("", ""))[1] for s in order]),
                                      dict(long_name=f"last day of the daily {st} 72019 series"))
ptx.write_nc(os.path.join(ptx.OUT, "wells.nc"), {"well": len(order)}, coords, {}, [], None,
             dict(title="Study wells: RpSy wells and Stage 4 USGS daily water-level wells",
                  source="USGS NWIS site service (siteOutput=expanded); USGS Water Data API time-series-metadata; "
                         "Malakar et al. 2025, doi:10.5281/zenodo.13323242"))
w = ptx.wells()
assert list(w["site_no"]) == order and np.allclose(w["lat"], coords["lat"][1], equal_nan=True)
log.info("wells.nc: %d wells (%d RpSy, %d Stage 4)", len(order), len(mal_ids), len(stage4))
