"""Do groundwater-dependent ecosystems over a thicker aquifer use more water, and hold it better in dry months, than
those over a thinner aquifer at the same depth to water? Whole High Plains aquifer. EXPLORATORY (analysis_plan.md
section 10, row of 2026-11-29).

Grid and static layers: the gde_buffer 1 km grid (SSEBop) and its static.npz (natural share, LANID irrigated share,
GDE map share, well depth). Added here (thk.npz):
  thk_m     saturated thickness, Haacker water table 2015 minus aquifer base (250 m, area-averaged)
  hres_m    HRES-WTD depth to water (long-term mean; area-averaged), for depth bins of the map definition
GDE pixels (natural >= 0.9, irrigated <= 0.01), two definitions reported side by side:
  wells     a well in the pixel with median depth <= 5 m (independent of satellite data); bins 0-2, 2-5 m (wells)
  map       GDE map share >= 0.5 (partly circular: built from satellite signals); bins 0-2, 2-5, 5-10 m (HRES)
ET products:
  ecostress ECO_L3T_JET v002 ETdaily (mm/day), overpasses July 2018 - August 2020, April-October; the nearest 0.01
            degree cell to each grid pixel (shortcut: nearest, not area-weighted)
  ssebop    MODIS SSEBop v5 monthly sums (mm/month), April-October, 2018-2020 (same window) and 2003-2021
  openet    30 m natural pixels within 500 m of shallow wells (natural_spell panels), all four pilot samples
Per pixel: relative ET = ET minus the mean of all natural, unirrigated pixels of its 0.25 degree block on the same
overpass or month (removes weather and date). Level = mean relative ET; dry response = mean relative ET in dry
months minus other months (dry: block monthly gridMET deficit z > 0.5 against 2003-2021).
Thickness effect: OLS of the pixel outcome on thickness (per 100 m) and depth, 1 degree block effects, errors
clustered by 1 degree block (t, G - 1 below 50); and outcome means by thickness third.
Writes pilot/results/gde_thickness/{effects.csv,thirds.csv,openet.csv,README.md}; caches in
pilot_out/_main/replication/gde_thickness/.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.gde_thickness   (requires gde_buffer static.npz)
"""
import os

import numpy as np

from . import gde_buffer as GB

ECO_FILE = "ECO_L3T_JET_Ogallala_ET (1).nc"
FE_DEG, Z_DRY = 1.0, 0.5
MIN_ECO, MIN_ECO_DRY = 10, 3                  # valid overpasses per pixel: all, and in dry and in other months
BINS = {"wells": ((0, 2), (2, 5)), "map": ((0, 2), (2, 5), (5, 10))}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "gde_thickness")


def cache():
    from .. import config as C
    d = f"{C.LOCAL_OUT}/_main/replication/gde_thickness"
    os.makedirs(d, exist_ok=True)
    return d


def layers(p):
    """thk_m and hres_m on the ET grid (cached)."""
    f = f"{cache()}/thk.npz"
    if os.path.exists(f):
        z = np.load(f)
        return z["thk_m"], z["hres_m"]
    import netCDF4 as nc
    import rasterio
    from .. import config as C
    from ..common import io
    x, y, T = GB.et_grid(p)
    shape = (len(y), len(x))
    h = io.path("haacker_dir")
    with rasterio.open(f"{h}/AqBase_m.tif") as rb, rasterio.open(f"{h}/WTelev_Clip_2015.tif") as rw:
        b, w = rb.read(1).astype("float64"), rw.read(1).astype("float64")
        bad = (b > 1e30) | (w > 1e30) | ~np.isfinite(b) | ~np.isfinite(w)
        thk = np.where(bad, np.nan, np.clip(w - b, 0, None)).astype("float32")
        thk_m = GB.to_grid(thk, rb.transform, rb.crs, T, shape)
    print("thickness done", flush=True)
    d = nc.Dataset(f"{C.MERGED}/HRES-WTD_2015_Ogallala.nc")
    hx, hy, v = np.asarray(d["x"][:]), np.asarray(d["y"][:]), d["b1"]
    v.set_auto_maskandscale(False)
    ci = np.floor((hx - T.c) / T.a).astype("int64")
    n = shape[0] * shape[1]
    s, c = np.zeros(n), np.zeros(n)
    okc = (ci >= 0) & (ci < shape[1])
    for r0 in range(0, len(hy), 1024):
        ri = np.floor((hy[r0:r0 + 1024] - T.f) / T.e).astype("int64")
        blk = np.asarray(v[0, r0:r0 + 1024, :], "float64")
        ok = np.isfinite(blk) & ((ri >= 0) & (ri < shape[0]))[:, None] & okc[None, :]
        idx = (ri[:, None] * shape[1] + ci[None, :])[ok]
        s += np.bincount(idx, weights=blk[ok], minlength=n)
        c += np.bincount(idx, minlength=n)
    d.close()
    hres_m = np.divide(s, c, out=np.full(n, np.nan), where=c > 0).reshape(shape).astype("float32")
    np.savez_compressed(f, thk_m=thk_m, hres_m=hres_m)
    print("HRES done", flush=True)
    return thk_m, hres_m


def dry_table(p, nb):
    """Block x year x month: dry (deficit z > Z_DRY against its block-month 2003-2021 normal)."""
    import pandas as pd
    f = f"{cache()}/deficit.parquet"
    if os.path.exists(f):
        w = pd.read_parquet(f)
    else:
        w = GB.monthly_deficit(p, nb)
        w.to_parquet(f, index=False)
    g = w.groupby(["block", "month"]).deficit_mm
    w["dry"] = (w.deficit_mm - g.transform("mean")) / g.transform("std") > Z_DRY
    return w


class Acc:
    """Per-pixel sums of relative ET in dry and other months."""

    def __init__(self, n):
        self.s = {k: np.zeros(n) for k in ("dry", "oth")}
        self.n = {k: np.zeros(n) for k in ("dry", "oth")}

    def add(self, rel, dry):
        ok = np.isfinite(rel)
        for k, m in (("dry", ok & dry), ("oth", ok & ~dry)):
            self.s[k][m] += rel[m]
            self.n[k][m] += 1

    def out(self, prefix):
        mean = {k: np.divide(self.s[k], self.n[k], out=np.full(len(self.s[k]), np.nan), where=self.n[k] > 0)
                for k in self.s}
        nt = self.n["dry"] + self.n["oth"]
        lvl = np.divide(self.s["dry"] + self.s["oth"], nt, out=np.full(len(nt), np.nan), where=nt > 0)
        return {f"{prefix}_level": lvl, f"{prefix}_dry_resp": mean["dry"] - mean["oth"],
                f"{prefix}_n": nt, f"{prefix}_n_dry": self.n["dry"], f"{prefix}_n_oth": self.n["oth"]}


def relative(v, blocks, nb):
    """v minus the mean of finite v in its block."""
    ok = np.isfinite(v)
    s = np.bincount(blocks[ok], weights=v[ok], minlength=nb)
    c = np.bincount(blocks[ok], minlength=nb)
    m = np.divide(s, c, out=np.full(nb, np.nan), where=c > 0)
    return v - m[blocks]


def pixel_table(p, s):
    """One row per natural unirrigated pixel: static layers and ET outcomes of every product (cached)."""
    import datetime as dt
    import netCDF4 as nc
    import pandas as pd
    from .. import config as C
    f = f"{cache()}/pixels.parquet"
    if os.path.exists(f):
        return pd.read_parquet(f)
    thk, hres = layers(p)
    lon, lat = np.meshgrid(s["lon"], s["lat"])
    nat = ((s["natural"] >= 0.9) & (s["irrig"] <= 0.01)).ravel()
    use = np.flatnonzero(nat)
    blocks_all = GB.block_of(lat, lon).ravel()
    nb = int(blocks_all.max()) + 1
    blocks = blocks_all[use]
    w = dry_table(p, nb)
    dry = {(y, m): np.zeros(nb, bool) for y, m in w[["year", "month"]].drop_duplicates().itertuples(index=False)}
    for (y, m), g in w.groupby(["year", "month"]):
        dry[(y, m)][g.block.to_numpy()] = g.dry.to_numpy()
    out = dict(pix=use, lon=lon.ravel()[use], lat=lat.ravel()[use], block=blocks,
               thk_m=thk.ravel()[use], hres_m=hres.ravel()[use], dtw_well_m=s["dtw_m"].ravel()[use],
               gde_frac=s["gde_frac"].ravel()[use], tpi=s["tpi"].ravel()[use])
    # ECOSTRESS: nearest 0.01 degree cell
    e = nc.Dataset(f"{C.MERGED}/{ECO_FILE}")
    e.set_auto_mask(False)
    elat, elon = np.asarray(e["lat"][:]), np.asarray(e["lon"][:])
    ei = np.clip(np.rint((elat[0] - out["lat"]) / (elat[0] - elat[1])).astype(int), 0, len(elat) - 1)
    ej = np.clip(np.rint((out["lon"] - elon[0]) / (elon[1] - elon[0])).astype(int), 0, len(elon) - 1)
    acc = Acc(len(use))
    times = [dt.datetime(2000, 1, 1) + dt.timedelta(seconds=float(t)) for t in e["time"][:]]
    for k, t in enumerate(times):
        if not (4 <= t.month <= 10) or (t.year, t.month) not in dry:
            continue
        v = np.asarray(e["ETdaily"][k], "float64")[ei, ej]
        v[(v < 0) | (v > 20)] = np.nan
        if np.isfinite(v).sum() < 50:
            continue
        acc.add(relative(v, blocks, nb), dry[(t.year, t.month)][blocks])
        if k % 200 == 0:
            print(f"  ECOSTRESS {k}/{len(times)}", flush=True)
    e.close()
    out.update(acc.out("eco"))
    # SSEBop monthly sums
    d = nc.Dataset(p["et"])
    et = d["et"]
    et.set_auto_maskandscale(False)
    ym = (np.datetime64("1970-01-01") + np.asarray(d["time"][:]).astype("timedelta64[D]")).astype("datetime64[M]")
    a_same, a_all = Acc(len(use)), Acc(len(use))
    for y in GB.YEARS:
        for m in GB.MONTHS:
            ks = np.where(ym == np.datetime64(f"{y}-{m:02d}"))[0]
            mon = np.zeros(len(use))
            for k in ks:
                a = et[int(k)].ravel()[use].astype("float64")
                a[a == -32768] = np.nan
                mon += a
            rel, dr = relative(mon, blocks, nb), dry[(y, m)][blocks]
            a_all.add(rel, dr)
            if y >= 2018:
                a_same.add(rel, dr)
        print("  SSEBop", y, flush=True)
    d.close()
    out.update(a_same.out("ssebop1820"))
    out.update(a_all.out("ssebop0321"))
    t = pd.DataFrame(out)
    t.to_parquet(f, index=False)
    return t


def fit(t, yv):
    """Slope of yv on thickness per 100 m, with depth, 1 degree block effects, block clusters."""
    from ..common import stats
    fe = (np.floor(t.lat / FE_DEG) * 1000 + np.floor(t.lon / FE_DEG)).astype(int).to_numpy()
    X = np.column_stack([t.thk_m.to_numpy() / 100, t.depth.to_numpy()])
    f = stats.fe_ols(t[yv].to_numpy(float), X, fe=[fe], cluster=fe)
    fx = f["df_resid"] / max(f["n"] - len(f["beta"]), 1)
    se = float(np.sqrt(max(f["cov"][0, 0] * fx, 0)))
    lo, hi = stats.ci95(float(f["beta"][0]), se, f["n_clusters"])
    g = t.assign(fe=fe).groupby("fe").thk_m          # blocks that carry the estimate: >1 pixel, thickness spread
    informative = int(((g.size() > 1) & (g.std() > 5)).sum())
    return dict(slope_per_100m=float(f["beta"][0]), se=se, lo=float(lo), hi=float(hi), pixels=f["n"],
                blocks=f["n_clusters"], blocks_with_thk_spread=informative)


PRODUCTS = {"ecostress": ("eco", "mm/day"), "ssebop_2018_2020": ("ssebop1820", "mm/month"),
            "ssebop_2003_2021": ("ssebop0321", "mm/month")}


def analyse(t):
    import pandas as pd
    eff, thr = [], []
    t = t[t.thk_m >= 1]                       # zero thickness: aquifer edge or base above water table, left out
    for defn, bins in BINS.items():
        base = t[t.dtw_well_m <= 5].assign(depth=t.dtw_well_m) if defn == "wells" else \
            t[t.gde_frac >= GB.RICH].assign(depth=t.hres_m)
        for lo, hi in bins:
            b = base[(base.depth >= lo) & (base.depth < hi)]
            for prod, (pre, unit) in PRODUCTS.items():
                for outc in ("level", "dry_resp"):
                    yv = f"{pre}_{outc}"
                    m = np.isfinite(b[yv])
                    if pre == "eco":
                        m &= b.eco_n >= MIN_ECO
                        if outc == "dry_resp":
                            m &= (b.eco_n_dry >= MIN_ECO_DRY) & (b.eco_n_oth >= MIN_ECO_DRY)
                    s = b[m]
                    key = dict(definition=defn, depth_bin=f"{lo}-{hi} m", product=prod, outcome=outc, unit=unit)
                    if len(s) < 10:
                        eff.append(dict(key, pixels=len(s), note="fewer than 10 pixels"))
                        continue
                    eff.append(dict(key, mean_thk_m=s.thk_m.mean(), mean_outcome=s[yv].mean(), **fit(s, yv)))
                    q = np.quantile(s.thk_m, [1 / 3, 2 / 3])
                    for name, mm in (("thin", s.thk_m <= q[0]), ("mid", (s.thk_m > q[0]) & (s.thk_m < q[1])),
                                     ("thick", s.thk_m >= q[1])):
                        thr.append(dict(key, third=name, thk_from_m=s.thk_m[mm].min(), thk_to_m=s.thk_m[mm].max(),
                                        pixels=int(mm.sum()), mean_outcome=s[yv][mm].mean(),
                                        mean_depth_m=s.depth[mm].mean()))
    return pd.DataFrame(eff), pd.DataFrame(thr)


def openet_check():
    """30 m OpenET natural pixels at shallow wells (natural_spell panels): thickness at the well, county effects."""
    import netCDF4 as nc
    import pandas as pd
    import rasterio
    from pyproj import Transformer
    from .. import config as C
    from ..common import io, stats
    from . import drought_timing as DT
    w = nc.Dataset(io.path("wells_ts"))
    lat, lon = np.ma.filled(w["lat"][:], np.nan), np.ma.filled(w["lon"][:], np.nan)
    w.close()
    h = io.path("haacker_dir")
    rows = []
    with rasterio.open(f"{h}/AqBase_m.tif") as rb, rasterio.open(f"{h}/WTelev_Clip_2015.tif") as rw:
        for sample in ("kansas_2011_2015", "kansas_2016_2024", "sw_nebraska", "texas_high_plains"):
            wm = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/natural_well_month.parquet")
            wm = wm[wm.band == "shallow"].drop_duplicates(["st", "year", "month"])
            st = wm.st.drop_duplicates().to_numpy()
            x, y = Transformer.from_crs(4326, rb.crs, always_xy=True).transform(lon[st], lat[st])
            b = np.array([v[0] for v in rb.sample(zip(x, y))], float)
            ww = np.array([v[0] for v in rw.sample(zip(x, y))], float)
            thk = pd.Series(np.where((b > 1e30) | (ww > 1e30), np.nan, ww - b), index=st)
            wm["rel"] = wm.et - wm.groupby(["county", "year", "month"]).et.transform("mean")
            wm = wm.merge(DT.monthly_weather(sample)[["county", "year", "month", "k"]], on=["county", "year", "month"])
            g = wm.groupby("st")
            u = pd.DataFrame(dict(county=g.county.first(), level=g.rel.mean(),
                                  dry_resp=wm[wm.k >= 0].groupby("st").rel.mean() - wm[wm.k < 0].groupby("st").rel.mean()))
            u["thk_m"] = thk
            for outc in ("level", "dry_resp"):
                s = u.dropna(subset=[outc, "thk_m"])
                s = s[s.groupby("county").county.transform("size") > 1]
                if s.county.nunique() < 3:
                    rows.append(dict(sample=sample, outcome=outc, wells=len(s), note="fewer than 3 counties"))
                    continue
                f = stats.fe_ols(s[outc].to_numpy(float), (s.thk_m.to_numpy() / 100)[:, None],
                                 fe=[s.county.to_numpy()], cluster=s.county.to_numpy())
                fx = f["df_resid"] / max(f["n"] - 1, 1)
                se = float(np.sqrt(max(f["cov"][0, 0] * fx, 0)))
                lo, hi = stats.ci95(float(f["beta"][0]), se, f["n_clusters"])
                rows.append(dict(sample=sample, outcome=outc, unit="mm/month", wells=f["n"], counties=f["n_clusters"],
                                 mean_thk_m=s.thk_m.mean(), slope_per_100m=float(f["beta"][0]), se=se, lo=lo, hi=hi))
    return pd.DataFrame(rows)


def main():
    from .. import config as C
    from ..core.errors import PipelineStop
    if C.RUN_MODE != "main":
        raise PipelineStop("run with PILOT_RUN_MODE=main")
    p = GB.paths()
    s = np.load(f"{p['cache']}/static.npz")
    s = {k: s[k] for k in s.files}
    t = pixel_table(p, s)
    eff, thr = analyse(t)
    oe = openet_check()
    os.makedirs(OUT, exist_ok=True)
    eff.to_csv(f"{OUT}/effects.csv", index=False)
    thr.to_csv(f"{OUT}/thirds.csv", index=False)
    oe.to_csv(f"{OUT}/openet.csv", index=False)
    r = lambda d: d.round(3).to_string(index=False)
    with open(f"{OUT}/README.md", "w", encoding="utf-8") as fh:
        fh.write("# GDE ET over thick and thin aquifer (exploratory)\n\n" + __doc__ + "\n\n## Effects\n\n```\n"
                 + r(eff) + "\n```\n\n## Thirds\n\n```\n" + r(thr) + "\n```\n\n## OpenET 30 m check\n\n```\n" + r(oe)
                 + "\n```\n")
    print(r(eff))
    print(r(oe))


if __name__ == "__main__":
    main()
