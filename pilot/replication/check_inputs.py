"""Check the replication exports (OpenET v2.1 Texas / Nebraska tiles, SMAP L3E box) once they are on H:.

Reads NO ET value: OpenET coverage comes from the observation-count bands only (count_<model> > 0 and not the
255 fill), so the check is allowed before the round 2 plan is committed and before any ET of these regions is read.
For each region (pilot/replication/regions.py):
  OpenET  every tile x year: file present (region folder for new tiles, the Kansas folder for shared ones), months
          held, and for May-September the share of region-county aquifer pixels where at least 4 of the 6 models
          have a cloud-free observation (the D21 model count; pixel level, not yet the 80% cell rule), and where at
          least 1 has (the image footprint). Overlapping zone-13/14 tiles are reported per tile.
  SMAP    first and last day, missing days, gaps of 7+ days, and per region box and year the share of 9 km
          cell-days (May-September) with a valid retrieval of the D16 overpass under the D17 quality rule
          (phase1.t1_3_smap_dates._valid).
Writes pilot/results/complete_round_2026_11/inputs/{openet_coverage,smap_support,smap_gaps}.csv and inputs_check.md.
Run:  python -m pilot.replication.check_inputs   (root = PILOT_LOCAL_DRIVE, default the Drive mount)
"""
import glob
import os

import numpy as np

from . import regions as RG

MODELS = ["disalexi", "eemetric", "geesebal", "ptjpl", "sims", "ssebop"]
NO_COUNT = 255
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "inputs")


def openet_path(root, region, tile, year):
    r = RG.ALL[region]
    folder = (r["tile_folders"][tile] if "tile_folders" in r
              else r["openet_folder"] if tile in r["new_tiles"] else RG.KS_OPENET)
    return f"{root}/{folder}/{year}/{tile}/OPENET_v2_1_monthly_30m_tiles_{tile}_{year}_Ogallala.nc"


def region_mask(ds, counties):
    """Pixels of the tile's frame inside the region's counties and the aquifer polygon (the file's roi_mask).
    The frame attribute holds the tile's CRS and upper-left corner on OpenET's 30 m grid."""
    import json
    from affine import Affine
    from rasterio.features import rasterize
    F = json.loads(ds.getncattr("frame"))
    m = rasterize([(g, 1) for g in counties.to_crs(F["crs"]).geometry], out_shape=(F["h"], F["w"]),
                  transform=Affine(30.0, 0, F["x0"], 0, -30.0, F["y0"]), fill=0, dtype="uint8")
    return (m == 1) & (np.asarray(ds["roi_mask"][:]) == 1)


def openet_coverage(root, region, counties):
    import netCDF4 as nc
    import pandas as pd
    rows = []
    for tile in RG.REGIONS[region]["new_tiles"] + RG.REGIONS[region]["shared_tiles"]:
        mask = None
        for year in RG.YEARS:
            p = openet_path(root, region, tile, year)
            base = dict(region=region, tile=tile, year=year, shared=tile in RG.REGIONS[region]["shared_tiles"])
            if not os.path.exists(p):
                rows.append(dict(base, status="missing"))
                continue
            ds = nc.Dataset(p)
            ds.set_auto_maskandscale(False)
            if mask is None:
                mask = region_mask(ds, counties)
                rr, cc = np.where(mask.any(axis=1))[0], np.where(mask.any(axis=0))[0]
                win = (slice(rr.min(), rr.max() + 1), slice(cc.min(), cc.max() + 1)) if len(rr) else None
            t = pd.to_datetime(ds["time"][:], unit="D", origin="1970-01-01")
            held = sorted(set(t.month))
            if win is None:
                rows.append(dict(base, status="no region pixels", months=str(held)))
                ds.close()
                continue
            mk = mask[win]
            for m in RG.MONTHS:
                if m not in held:
                    rows.append(dict(base, month=m, status="month missing", months=str(held)))
                    continue
                k = int(np.where(t.month == m)[0][0])
                ok = np.stack([(lambda c: (c != NO_COUNT) & (c > 0))(np.asarray(ds[f"count_{mod}"][k][win]))
                               for mod in MODELS])[:, mk]
                n = ok.sum(axis=0)
                rows.append(dict(base, month=m, status="ok", months=str(held), n_px=int(mk.sum()),
                                 share_any=float((n >= 1).mean()), share_ge4=float((n >= 4).mean()),
                                 share_ge4_of_any=float((n >= 4).sum() / max((n >= 1).sum(), 1)),
                                 **{f"share_{mod}": float(ok[i].mean()) for i, mod in enumerate(MODELS)}))
            ds.close()
        print(f"  {region} {tile} done")
    return pd.DataFrame(rows)


def smap_check(root):
    import netCDF4 as nc
    import pandas as pd
    from .. import decisions as D
    from ..phase1.t1_3_smap_dates import _valid
    files = sorted(p for p in glob.glob(f"{root}/{RG.SMAP_FOLDER}/{RG.SMAP_PREFIX}*.nc") if "ckpt" not in p)
    if not files:
        return None, None, f"no {RG.SMAP_PREFIX}*.nc in {root}/{RG.SMAP_FOLDER}"
    ds = nc.Dataset(files[-1])
    tu = ds["time"].units                                    # "days since 2015-03-31 12:00:00"
    days = pd.to_datetime(tu.split("since ")[1]) + pd.to_timedelta(ds["time"][:], unit="D")
    days = pd.DatetimeIndex(days.normalize())
    full = pd.date_range(days.min(), days.max(), freq="D")
    miss = full.difference(days)
    gaps, run = [], []
    for d in miss:
        if run and (d - run[-1]).days > 1:
            gaps.append(run)
            run = []
        run.append(d)
    if run:
        gaps.append(run)
    gaps = pd.DataFrame([dict(start=g[0].date(), end=g[-1].date(), days=len(g)) for g in gaps if len(g) >= 7])
    ps = D.value("D16")["overpass"]
    d17 = D.value("D17")
    lat, lon = np.asarray(ds["lat"][:]), np.asarray(ds["lon"][:])
    rows = []
    for region, r in RG.REGIONS.items():
        b = r["box"]
        cells = (lon >= b[0]) & (lon <= b[2]) & (lat >= b[1]) & (lat <= b[3])
        for year in sorted(set(days.year)):
            idx = np.where((days.year == year) & days.month.isin(RG.MONTHS))[0]
            if not len(idx):
                continue
            sm = np.ma.filled(ds[f"soil_moisture_{ps}"][idx], np.nan).astype(float)
            ok = _valid(sm, ds[f"retrieval_qual_flag_{ps}"][idx], d17)[:, cells]
            rows.append(dict(region=region, year=year, days=len(idx), cells=int(cells.sum()),
                             share_valid=float(ok.mean())))
    ds.close()
    note = (f"{os.path.basename(files[-1])}: {days.min().date()} to {days.max().date()}, {len(days)} days, "
            f"{len(miss)} missing, {len(gaps)} gaps of 7+ days; overpass {ps}, D17 {d17}")
    return pd.DataFrame(rows), gaps, note


def main():
    import geopandas as gpd
    from .. import config as C
    from ..common import report
    root = C.LOCAL_DRIVE
    os.makedirs(OUT, exist_ok=True)
    counties = gpd.read_file(sorted(glob.glob(f"{C.LOCAL_OUT}/_main/counties/*/counties.gpkg"))[-1])
    cov = __import__("pandas").concat([openet_coverage(root, reg, counties[counties.region == reg])
                                       for reg in RG.REGIONS], ignore_index=True)
    cov.to_csv(f"{OUT}/openet_coverage.csv", index=False)
    sup, gaps, note = smap_check(root)
    lines = ["# Replication inputs check (no ET value read)", "", f"root: `{root}`", "", "## OpenET v2.1", ""]
    st = cov.groupby(["region", "status"]).size().reset_index(name="tile_years_or_months")
    lines += [report.md(st), ""]
    ok = cov[cov.status == "ok"]
    if len(ok):
        summ = ok.assign(w4=ok.share_ge4 * ok.n_px, wa=ok.share_any * ok.n_px).groupby(["region", "year"]).agg(
            n_px=("n_px", "sum"), w4=("w4", "sum"), wa=("wa", "sum"))
        summ["share_ge4"], summ["share_any"] = summ.w4 / summ.n_px, summ.wa / summ.n_px
        lines += ["Pixel-weighted over tiles and May-September (overlapping zone tiles counted on each tile):", "",
                  report.md(summ[["n_px", "share_any", "share_ge4"]].reset_index().round(3)), ""]
    lines += ["## SMAP L3E", "", note, ""]
    if sup is not None:
        sup.to_csv(f"{OUT}/smap_support.csv", index=False)
        gaps.to_csv(f"{OUT}/smap_gaps.csv", index=False)
        lines += [report.md(sup.round(3)), "", "Gaps of 7+ days:", "", report.md(gaps) if len(gaps) else "none"]
    with open(f"{OUT}/inputs_check.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("written", OUT)


if __name__ == "__main__":
    main()
