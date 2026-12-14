"""usgs_daily_water_levels_wells.nc - USGS daily water levels (parameter 72019, depth below land surface, ft) at every
study well: daily mean, maximum, minimum and median wherever USGS computes them, whole record, values as USGS
serves them. Each value's approval/qualifier codes are kept as bit flags.

Source: USGS NWIS daily-values service, 50 sites per request; a batch that keeps failing is fetched site by site
from the USGS Water Data API instead (same values, different service).
"""
import os
from datetime import date

import numpy as np

import ptx
from ptx import E

log, run, pieces = ptx.start("usgs_levels")
DV = "https://waterservices.usgs.gov/nwis/dv/"
API = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items"
STATS = {"00003": "mean", "00001": "max", "00002": "min", "00008": "median"}
EPOCH = date(1800, 1, 1)
BATCH = 50
# code bits: A approved, P provisional, e estimated, < and > (value beyond a limit), any other qualifier
BITS = {"A": 1, "P": 2, "e": 4, "<": 8, ">": 16}


def flag(code):
    f = 0
    for tok in str(code).replace(",", " ").split():
        f |= BITS.get(tok, 32)
    return f


def dnum(s):
    y, m, d = map(int, s[:10].split("-"))
    return (date(y, m, d) - EPOCH).days


def from_dv(sites):
    """{(site, stat): {day: (value, flag)}} from the NWIS daily-values service; None if it keeps failing."""
    try:
        r = ptx.get(run, DV, dict(format="rdb", sites=",".join(sites), parameterCd="72019", statCd="all",
                                  startDT="1800-01-01"), tries=4)
    except E.PipelineStop as e:
        log.warning("NWIS dv failed for a batch (%s) - using the Water Data API", e)
        return None
    if r is None:
        return {}
    out, head, buf = {}, None, []
    for line in r.text.splitlines():                       # the RDB holds one table per site, each with a header
        if not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        if cells[0] == "agency_cd":
            head, buf = cells, None
            continue
        if buf is None:                                    # the field-width line after a header
            buf = []
            continue
        site, day = cells[1], dnum(cells[2])
        for j, h in enumerate(head):
            parts = h.split("_")
            if len(parts) == 3 and parts[1] == "72019" and parts[2] in STATS and j + 1 < len(cells) and cells[j]:
                try:
                    v = float(cells[j])
                except ValueError:                         # e.g. 'Eqp', 'Dry', 'Ice' in the value column
                    continue
                cd = cells[j + 1] if head[j + 1] == h + "_cd" else ""
                d = out.setdefault((site, parts[2], parts[0]), {})
                d[day] = (v, flag(cd))
    merged = {}                                            # several series per statistic: keep the longest
    for (site, st, ts), d in out.items():
        k = (site, st)
        if k not in merged or len(d) > len(merged[k]):
            merged[k] = d
    return merged


def from_api(sites):
    out = {}
    for s in sites:
        url, params = API, dict(f="json", monitoring_location_id=f"USGS-{s}", parameter_code="72019", limit=10000,
                                skipGeometry="true", properties="time,value,statistic_id,approval_status,qualifier")
        while url:
            r = ptx.get(run, url, params)
            if r is None:
                break
            d = r.json()
            for f in d["features"]:
                p = f["properties"]
                if p.get("statistic_id") not in STATS or p.get("value") in (None, ""):
                    continue
                try:
                    v = float(p["value"])
                except ValueError:
                    continue
                cd = ("A" if p.get("approval_status") == "Approved" else "P") + " " + " ".join(p.get("qualifier") or [])
                out.setdefault((s, p["statistic_id"]), {})[dnum(p["time"])] = (v, flag(cd))
            url, params = next((ln["href"] for ln in d.get("links", []) if ln.get("rel") == "next"), None), None
    return out


w = ptx.wells()
sites = list(w["site_no"])
keys = [(f"b{k:04d}", k * BATCH, min(len(sites), (k + 1) * BATCH)) for k in range((len(sites) + BATCH - 1) // BATCH)]
for key, a, b in keys:
    if pieces.done(key):
        continue
    batch = sites[a:b]
    got = from_dv(batch)
    if got is None:
        got = from_api(batch)
    days = [d for v in got.values() for d in v]
    lo, hi = (min(days), max(days)) if days else (0, 0)
    arr = {f"depth_{nm}": np.full((len(batch), hi - lo + 1), np.nan, "float32") for nm in STATS.values()}
    arr.update({f"flag_{nm}": np.zeros((len(batch), hi - lo + 1), "uint8") for nm in STATS.values()})
    for (s, st), d in got.items():
        i = batch.index(s)
        k = np.fromiter(d.keys(), int) - lo
        vals = np.array([x[0] for x in d.values()], "float32")
        fl = np.array([x[1] for x in d.values()], "uint8")
        arr[f"depth_{STATS[st]}"][i, k], arr[f"flag_{STATS[st]}"][i, k] = vals, fl
    pieces.save(key, arr, dict(lo=int(lo), hi=int(hi), sites=len(batch), with_data=len({s for s, _ in got})))
    log.info("batch %s: %d of %d sites have daily values, days %d..%d", key, len({s for s, _ in got}), len(batch), lo, hi)

lo = min(pieces.index[k]["meta"]["lo"] for k, _, _ in keys if pieces.index[k]["meta"]["hi"])
hi = max(pieces.index[k]["meta"]["hi"] for k, _, _ in keys)
n = hi - lo + 1
variables, placements = {}, []
for nm in STATS.values():
    variables[f"depth_{nm}"] = dict(dims=("well", "time"), dtype="float32", fill=np.float32(np.nan), chunks=(64, 3653),
                                    attrs=dict(units="ft", long_name=f"daily {nm} depth to water below land surface "
                                                                      f"(USGS parameter 72019)"))
    # fill 0 = no value and no code, also for days outside every batch's span (netCDF's default would be 255)
    variables[f"flag_{nm}"] = dict(dims=("well", "time"), dtype="uint8", fill=np.uint8(0), chunks=(64, 3653),
                                   attrs=dict(long_name=f"USGS codes of depth_{nm} as bits (0 = no value)",
                                              flag_masks=np.array([1, 2, 4, 8, 16, 32], "u1"),
                                              flag_meanings="approved provisional estimated less_than greater_than "
                                                            "other_qualifier"))
for key, a, b in keys:
    m = pieces.index[key]["meta"]
    if not m["hi"] and not m["lo"]:
        continue                                            # a batch without any daily value
    sl = (slice(a, b), slice(m["lo"] - lo, m["hi"] - lo + 1))
    placements.append((key, {v: sl for v in variables}))
t0 = date.fromordinal(EPOCH.toordinal() + lo)
ptx.write_nc(os.path.join(ptx.OUT, "usgs_daily_water_levels_wells.nc"), dict(well=len(sites), time=n),
             dict(ptx.well_coords(w), time=(("time",), np.arange(n, dtype="int32"),
                                            dict(units=f"days since {t0} 00:00:00", calendar="standard"))),
             variables, placements, pieces,
             dict(title="USGS daily water levels (72019) at the study wells",
                  source=f"{DV} (NWIS daily values, statCd=all); fallback {API}",
                  comment="Depth below land surface in feet as USGS serves it (larger = deeper). Where USGS has more "
                          "than one series of a statistic at a site, the longest is kept."))
log.info("%d wells, %s to %s", len(sites), t0, date.fromordinal(EPOCH.toordinal() + hi))
