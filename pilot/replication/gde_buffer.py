"""Groundwater-dependent ecosystems (Rohde et al. 2024 map), shallow wells and extra ET over the whole High Plains
aquifer. EXPLORATORY (analysis_plan.md section 10, row of 2026-11-28, GDE request).

Grid: MODIS SSEBop v5 ET (about 1 km, dekadal, 2003-2022), the whole aquifer. Static layers on that grid:
  gde_frac   GDE area / analysed area (Rohde 30 arc-second layers, area-averaged)
  natural    share of MCD12Q1 500 m pixels in IGBP classes 1-11 (forest, shrub, savanna, grass, wetland), 2003-2021
  irrig      share of the pixel irrigated in LANID in any of 2005, 08, 11, 14, 17, 20
             (shortcut: every third year; read all years if irrigated pasture matters more)
  tpi        elevation minus the mean of the surrounding 11 x 11 pixels (GLO-30); negative = low ground
  dtw_m      median depth to water of the wells in the pixel (merged well file, 2003-2021, >= 2 records)
Writes pilot_out/_main/replication/gde_buffer/static.npz.
Run:  python -m pilot.replication.gde_buffer static      (then: ... run)
"""
import os
import sys

import numpy as np

YEARS = list(range(2003, 2022))          # full growing seasons of the ET record (it ends May 2022)
LANID_YEARS = [2005, 2008, 2011, 2014, 2017, 2020]


def paths():
    from .. import config as C
    from ..common import io
    m = C.MERGED
    cache = f"{C.LOCAL_OUT}/_main/replication/gde_buffer"
    os.makedirs(cache, exist_ok=True)
    return dict(et=f"{m}/MODIS_ET_SSEBop_Merged_Ogallala.nc", mcd=f"{m}/MCD12Q1_v061_500m_Ogallala.nc",
                gde=f"{m}/USGS data/derived_usgs/GDE_30arcsec_Ogallala_CF.nc", lanid=io.path("lanid"),
                dem=io.path("dem"), gridmet=io.path("gridmet"), wells=io.path("wells_ts"), cache=cache)


def et_grid(p):
    """The ET grid: lon, lat of pixel centres and the affine transform."""
    import netCDF4 as nc
    from affine import Affine
    d = nc.Dataset(p["et"])
    x, y = np.asarray(d["x"][:]), np.asarray(d["y"][:])
    d.close()
    dx, dy = (x[-1] - x[0]) / (len(x) - 1), (y[0] - y[-1]) / (len(y) - 1)
    return x, y, Affine(dx, 0, x[0] - dx / 2, 0, -dy, y[0] + dy / 2)


def pixel_of(lon, lat, T, shape):
    """Flat ET-pixel index of each point, -1 outside the grid."""
    c = np.floor((lon - T.c) / T.a).astype("int64")
    r = np.floor((lat - T.f) / T.e).astype("int64")
    ok = (r >= 0) & (r < shape[0]) & (c >= 0) & (c < shape[1])
    return np.where(ok, r * shape[1] + c, -1)


def to_grid(src, src_T, src_crs, T, shape):
    """Area average of a source array (or rasterio band) onto the ET grid."""
    from rasterio.warp import Resampling, reproject
    out = np.full(shape, np.nan, "float32")
    kw = {} if src_T is None else dict(src_transform=src_T, src_crs=src_crs, src_nodata=np.nan)
    reproject(src, out, dst_transform=T, dst_crs="EPSG:4326", dst_nodata=np.nan, resampling=Resampling.average,
              warp_mem_limit=128, **kw)
    return out


def natural_share(p, T, shape, lo=1, hi=11):
    """Share of each pixel's MCD12Q1 cells in IGBP classes lo..hi, over the years (default: natural vegetation)."""
    import netCDF4 as nc
    d = nc.Dataset(p["mcd"])
    ny, nx = d["lat"].shape
    ids = np.empty((ny, nx), "int32")
    for r in range(0, ny, 512):
        ids[r:r + 512] = pixel_of(np.asarray(d["lon"][r:r + 512]), np.asarray(d["lat"][r:r + 512]), T, shape)
    days = np.asarray(d["time"][:]).astype("int64").astype("timedelta64[D]")
    years = (np.datetime64("1970-01-01") + days).astype("datetime64[Y]").astype(int) + 1970
    n = shape[0] * shape[1]
    hit, tot = np.zeros(n), np.zeros(n)
    lc = d["LC_Type1"]
    lc.set_auto_maskandscale(False)
    for t in np.where(np.isin(years, YEARS))[0]:
        v = lc[int(t)]
        ok = (ids >= 0) & (v != 255)
        tot += np.bincount(ids[ok], minlength=n)
        hit += np.bincount(ids[ok], weights=((v[ok] >= lo) & (v[ok] <= hi)).astype(float), minlength=n)
    d.close()
    return (hit / np.where(tot > 0, tot, np.nan)).reshape(shape).astype("float32")


def irrigated_share(p, T, shape):
    import netCDF4 as nc
    from affine import Affine
    d = nc.Dataset(p["lanid"])
    v = d["irrigated"]
    v.set_auto_maskandscale(False)
    years = np.asarray(d["time"][:])
    ts = [int(np.where(years == y)[0][0]) for y in LANID_YEARS]
    H, W = v.shape[1] // 10 * 10, v.shape[2] // 10 * 10
    coarse = np.zeros((H // 10, W // 10), "float32")
    x, y = np.asarray(d["x"][:2]), np.asarray(d["y"][:2])
    px = float(x[1] - x[0])
    for r in range(0, H, 2560):
        h = min(2560, H - r)
        any_irr = np.zeros((h, W), bool)
        for t in ts:
            any_irr |= v[t, r:r + h, :W] == 1
        coarse[r // 10:(r + h) // 10] = any_irr.reshape(h // 10, 10, W // 10, 10).mean(axis=(1, 3))
        print(f"  LANID rows {r + h}/{H}", flush=True)
    src_T = Affine(10 * px, 0, float(x[0]) - px / 2, 0, -10 * px, float(y[0]) + px / 2)
    wkt = d["crs"].getncattr("crs_wkt")
    d.close()
    return to_grid(coarse, src_T, wkt, T, shape)


def well_depth(p, T, shape):
    """Per pixel: median over its wells of each well's median depth to water (m), and the number of wells."""
    import netCDF4 as nc
    import pandas as pd
    w = nc.Dataset(p["wells"])
    st, yr = np.asarray(w["station_index"][:]), np.asarray(w["year"][:])
    dtw = np.ma.filled(w["depth_to_water"][:].astype("float64"), np.nan) * 0.3048
    dup, inpoly = np.asarray(w["duplicate_of_other_source"][:]), np.asarray(w["in_polygon"][:]) == 1
    lat, lon = np.ma.filled(w["lat"][:], np.nan), np.ma.filled(w["lon"][:], np.nan)
    w.close()
    ok = np.isfinite(dtw) & (dtw >= 0) & (dtw < 300) & (dup == 0) & inpoly[st] & np.isin(yr, YEARS)
    s = pd.DataFrame(dict(st=st[ok], dtw=dtw[ok])).groupby("st").dtw.agg(["median", "size"])
    s = s[s["size"] >= 2].reset_index()
    s["pix"] = pixel_of(lon[s.st], lat[s.st], T, shape)
    g = s[s.pix >= 0].groupby("pix")["median"].agg(["median", "size"])
    d, n = np.full(shape[0] * shape[1], np.nan, "float32"), np.zeros(shape[0] * shape[1], "int16")
    d[g.index], n[g.index] = g["median"], g["size"]
    return d.reshape(shape), n.reshape(shape)


def static():
    import netCDF4 as nc
    import rasterio
    from affine import Affine
    from scipy.ndimage import uniform_filter
    p = paths()
    x, y, T = et_grid(p)
    shape = (len(y), len(x))
    print("GDE map", flush=True)
    d = nc.Dataset(p["gde"])
    gx, gy = np.asarray(d["x"][:]), np.asarray(d["y"][:])
    dx, dy = gx[1] - gx[0], gy[1] - gy[0]
    gT = Affine(dx, 0, gx[0] - dx / 2, 0, dy, gy[0] - dy / 2)
    g, a = (to_grid(np.ma.filled(d[v][:].astype("float32"), np.nan), gT, "EPSG:4326", T, shape)
            for v in ("GDE_frac_GA", "AA_frac_GA"))
    d.close()
    gde = np.where(a >= 0.1, g / np.where(a > 0, a, np.nan), np.nan).astype("float32")
    print("MCD12Q1", flush=True)
    natural = natural_share(p, T, shape)
    print("wells", flush=True)
    dtw, nw = well_depth(p, T, shape)
    print("DEM", flush=True)
    with rasterio.open(p["dem"]) as r:
        z = to_grid(rasterio.band(r, 1), None, None, T, shape)
    z = np.where(z > -1000, z, np.nan)
    have = np.isfinite(z)
    mean = uniform_filter(np.where(have, z, 0).astype("float64"), 11) / np.maximum(uniform_filter(have * 1.0, 11), 1e-9)
    tpi = np.where(have, z - mean, np.nan).astype("float32")
    print("LANID", flush=True)
    irrig = irrigated_share(p, T, shape)
    np.savez_compressed(f"{p['cache']}/static.npz", gde_frac=gde, aa_frac=a, natural=natural, irrig=irrig, tpi=tpi,
                        dtw_m=dtw, n_wells=nw, lon=x, lat=y)
    describe()


def describe():
    """Distributions used to set the group thresholds (no ET is read)."""
    s = np.load(f"{paths()['cache']}/static.npz")
    s = {k: s[k] for k in s.files}
    nat = (s["natural"] >= 0.9) & (s["irrig"] <= 0.01) & np.isfinite(s["gde_frac"])
    inside = np.isfinite(s["aa_frac"])
    print("pixels inside aquifer", inside.sum(), " natural, not irrigated, analysed", nat.sum())
    print("gde_frac quantiles (natural)", np.nanquantile(s["gde_frac"][nat], [.1, .25, .5, .75, .9, .95]).round(3))
    for lo, hi in ((0, .05), (.05, .25), (.25, .5), (.5, 1.01)):
        m = nat & (s["gde_frac"] >= lo) & (s["gde_frac"] < hi)
        w = m & np.isfinite(s["dtw_m"])
        d = s["dtw_m"][w]
        print(f"  GDE {lo:.2f}-{min(hi, 1):.2f}: pixels {m.sum()}, with wells {w.sum()}, shallow<=5 {(d <= 5).sum()}, "
              f"deep>=20 {(d >= 20).sum()}, median depth {np.median(d) if len(d) else np.nan:.1f} m")
    print("analysed share where natural>=0.9 vs natural<0.1:",
          round(float(np.nanmean(s["aa_frac"][inside & (s["natural"] >= 0.9)])), 2),
          round(float(np.nanmean(s["aa_frac"][inside & (s["natural"] < 0.1)])), 2))


RICH, POOR = 0.5, 0.05       # GDE share of the analysed area: GDE-rich, GDE-poor
SHALLOW, DEEP = 5.0, 20.0    # m depth to water, as natural_spell
LOW = -2.0                   # m: tpi at or below this is low ground
BLOCK_DEG = 0.25             # comparisons are made inside blocks of this size, month by month
MONTHS = range(4, 11)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "gde_buffer")


def block_of(lat, lon):
    return (np.floor((lat - 31.0) / BLOCK_DEG) * 100 + np.floor((lon + 107.0) / BLOCK_DEG)).astype("int64")


def block_means(values, blocks, mask, nb):
    """Mean of the finite values of the masked pixels in each block, and their number."""
    m = mask & np.isfinite(values)
    n = np.bincount(blocks[m], minlength=nb)
    s = np.bincount(blocks[m], weights=values[m], minlength=nb)
    return np.divide(s, n, out=np.full(nb, np.nan), where=n > 0), n


def selftest():
    rng = np.random.default_rng(0)
    blocks, a = rng.integers(0, 5, 2000), rng.random(2000) < .5
    v = blocks * 10.0 + 7.0 * a + rng.normal(0, .1, 2000)
    assert np.allclose(block_means(v, blocks, a, 5)[0] - block_means(v, blocks, ~a, 5)[0], 7, atol=.1)


def contrasts(s):
    """name: (group A mask, group B mask, fewest pixels per group in a block). All on natural, unirrigated pixels;
    the GDE groups also lie in the map's analysed area, the well groups need not."""
    nat = (s["natural"] >= 0.9) & (s["irrig"] <= 0.01)
    rich, poor = nat & (s["gde_frac"] >= RICH), nat & (s["gde_frac"] <= POOR)
    sh, dp, low = nat & (s["dtw_m"] <= SHALLOW), nat & (s["dtw_m"] >= DEEP), s["tpi"] <= LOW
    return {"gde_rich_minus_poor": (rich, poor, 5),                      # map only: circular, descriptive
            "shallow_minus_deep": (sh, dp, 1),                           # wells only: independent of the map
            "shallow_minus_deep_low_ground": (sh & low, dp & low, 1),    # valley that reaches water vs dry valley
            "shallow_minus_deep_gde_rich": (sh & rich, dp & rich, 1),
            "shallow_minus_deep_gde_poor": (sh & poor, dp & poor, 1),
            "gde_rich_minus_poor_deep_wells": (rich & dp, poor & dp, 1)}  # the map where roots cannot reach water


def monthly_deficit(p, nb):
    """Block x year x month reference ET minus rain (gridMET pet - pr), April-October."""
    import netCDF4 as nc
    import pandas as pd
    d = nc.Dataset(p["gridmet"])
    lon, lat = np.meshgrid(np.asarray(d["lon"][:]), np.asarray(d["lat"][:]))
    b = block_of(lat, lon).ravel()
    inb = (b >= 0) & (b < nb)
    days = np.datetime64("1900-01-01") + np.asarray(d["time"][:]).astype("int64").astype("timedelta64[D]")
    ym = days.astype("datetime64[M]")
    pet, pr = d["pet"], d["pr"]
    pet.set_auto_maskandscale(False)
    pr.set_auto_maskandscale(False)
    out = []
    for y in YEARS:
        for m in MONTHS:
            t = np.where(ym == np.datetime64(f"{y}-{m:02d}"))[0]
            e, r = (v[t[0]:t[-1] + 1].astype("float64") for v in (pet, pr))
            e[e == 32767], r[r == 32767] = np.nan, np.nan
            mean, n = block_means((e - r).sum(0).ravel() * 0.1, np.where(inb, b, 0), inb, nb)
            k = np.where(n > 0)[0]
            out.append(pd.DataFrame(dict(block=k, year=y, month=m, deficit_mm=mean[k])))
    d.close()
    return pd.concat(out, ignore_index=True)


def block_panel(p, s, C=None):
    """contrast x block x year x month: mean ET (mm) of groups A and B, their difference G."""
    import netCDF4 as nc
    import pandas as pd
    lon, lat = np.meshgrid(s["lon"], s["lat"])
    blocks, C = block_of(lat, lon).ravel(), contrasts(s) if C is None else C
    nb = int(blocks.max()) + 1
    use = np.flatnonzero(np.logical_or.reduce([(a | b).ravel() for a, b, _ in C.values()]))
    C = {k: (a.ravel()[use], b.ravel()[use], n) for k, (a, b, n) in C.items()}
    blocks = blocks[use]
    d = nc.Dataset(p["et"])
    et = d["et"]
    et.set_auto_maskandscale(False)
    days = np.datetime64("1970-01-01") + np.asarray(d["time"][:]).astype("timedelta64[D]")
    ym = days.astype("datetime64[M]")
    irr = np.nan_to_num(s["irrig"]).ravel()
    out = []
    for y in YEARS:
        for m in MONTHS:
            t = np.where(ym == np.datetime64(f"{y}-{m:02d}"))[0]
            if len(t) != 3:
                raise ValueError(f"{y}-{m}: {len(t)} dekads")
            month = np.zeros(et.shape[1] * et.shape[2], "float64")
            for k in t:
                a = et[int(k)].ravel().astype("float64")
                a[a == -32768] = np.nan
                month += a
            if (y, m) == (2012, 7):                    # georeferencing check: irrigated land must line up with high ET
                g = month.reshape(s["irrig"].shape)
                inside = np.isfinite(s["aa_frac"]).ravel() & np.isfinite(month)
                for dc in (-5, -2, 0, 2, 5):
                    v = np.roll(g, dc, axis=1).ravel()
                    ok = inside & np.isfinite(v)
                    print(f"  georef check, ET shifted {dc:+d} columns: corr with irrigation "
                          f"{np.corrcoef(v[ok], irr[ok])[0, 1]:.3f}; zero share {np.mean(v[ok] == 0):.3f}", flush=True)
            v = month[use]
            for name, (a, b, mn) in C.items():
                ma, na = block_means(v, blocks, a, nb)
                mb, nbb = block_means(v, blocks, b, nb)
                k = np.where((na >= mn) & (nbb >= mn))[0]
                out.append(pd.DataFrame(dict(contrast=name, block=k, year=y, month=m, A=ma[k], B=mb[k],
                                             G=ma[k] - mb[k], n_A=na[k], n_B=nbb[k])))
        print("  ET", y, flush=True)
    d.close()
    return pd.concat(out, ignore_index=True)


def over_units(df, unit="block"):
    """Mean over units (each unit's own mean first) of G, A and B, with the t(n-1) 95% interval of G."""
    from scipy import stats as st
    g = df.groupby(unit)[["G", "A", "B"]].mean()
    n = len(g)
    h = st.t.ppf(0.975, n - 1) * g.G.std() / np.sqrt(n) if n > 1 else np.nan
    return dict(units=n, G_mm=g.G.mean(), lo=g.G.mean() - h, hi=g.G.mean() + h, A_mm=g.A.mean(), B_mm=g.B.mean())


def map_vs_wells(s):
    """Does the GDE map point at shallow water? Pixels holding a well, by GDE share."""
    import pandas as pd
    nat = (s["natural"] >= 0.9) & (s["irrig"] <= 0.01)
    have = np.isfinite(s["dtw_m"]) & np.isfinite(s["gde_frac"])
    rows = []
    for pop, m0 in (("all well pixels", have), ("natural well pixels", have & nat)):
        for lo, hi in ((0, POOR), (POOR, 0.25), (0.25, RICH), (RICH, 1.01)):
            m = m0 & (s["gde_frac"] >= lo) & (s["gde_frac"] < hi)
            d = s["dtw_m"][m]
            rows.append(dict(population=pop, gde_from=lo, gde_below=min(hi, 1), pixels=int(m.sum()),
                             share_shallow=float((d <= SHALLOW).mean()), share_deep=float((d >= DEEP).mean()),
                             median_depth_m=float(np.median(d)), mean_tpi_m=float(np.nanmean(s["tpi"][m]))))
    return pd.DataFrame(rows)


def openet_check(p):
    """The 30 m OpenET well panels of natural_spell, shallow wells split by the GDE share at the well."""
    import netCDF4 as nc
    import pandas as pd
    from .. import config as C
    from . import drought_timing as DT
    d = nc.Dataset(p["gde"])
    gx, gy = np.asarray(d["x"][:]), np.asarray(d["y"][:])
    g, a = (np.ma.filled(d[v][:].astype("float32"), np.nan) for v in ("GDE_frac_GA", "AA_frac_GA"))
    d.close()
    w = nc.Dataset(p["wells"])
    lat, lon = np.ma.filled(w["lat"][:], np.nan), np.ma.filled(w["lon"][:], np.nan)
    w.close()
    rows = []
    for sample in ("sw_nebraska", "texas_high_plains"):
        wm = pd.read_parquet(f"{C.LOCAL_OUT}/_main/replication/{sample}/natural_well_month.parquet")
        wm = wm.drop_duplicates(["st", "year", "month"])
        i = np.clip(np.rint((lat[wm.st.to_numpy()] - gy[0]) / (gy[1] - gy[0])).astype(int), 0, len(gy) - 1)
        j = np.clip(np.rint((lon[wm.st.to_numpy()] - gx[0]) / (gx[1] - gx[0])).astype(int), 0, len(gx) - 1)
        wm["gde"] = np.divide(g[i, j], a[i, j], out=np.full(len(wm), np.nan, "float32"), where=a[i, j] > 0)
        deep = wm[wm.band == "deep"].groupby(["county", "year", "month"]).et.mean().rename("B")
        sh = wm[wm.band == "shallow"]
        for name, part in (("shallow_all", sh), ("shallow_gde_rich", sh[sh.gde >= RICH]),
                           ("shallow_gde_poor", sh[sh.gde <= POOR])):
            t = part.groupby(["county", "year", "month"]).et.mean().rename("A").to_frame().join(deep, how="inner")
            t["G"] = t.A - t.B
            t = t.reset_index().merge(DT.monthly_weather(sample), on=["county", "year", "month"])
            for cond, m in (("all months", t.k > -9), ("dry months", t.k >= 0), ("not dry", t.k < 0)):
                if m.any():
                    rows.append(dict(sample=sample, group=f"{name} minus deep", condition=cond,
                                     wells=int(part.st.nunique()), **over_units(t[m], "county")))
    return pd.DataFrame(rows)


def run():
    import pandas as pd
    from . import drought_timing as DT
    selftest()
    p = paths()
    s = np.load(f"{p['cache']}/static.npz")
    s = {k: s[k] for k in s.files}
    os.makedirs(OUT, exist_ok=True)
    map_vs_wells(s).to_csv(f"{OUT}/map_vs_wells.csv", index=False)
    pp = f"{p['cache']}/panel.parquet"                  # delete it to read the ET again
    if os.path.exists(pp):
        panel = pd.read_parquet(pp)
    else:
        panel = block_panel(p, s)
        panel.to_parquet(pp, index=False)
    t = with_weather(p, panel)
    t.to_parquet(f"{p['cache']}/block_month.parquet", index=False)
    level, spell, yearly, blocks = [], [], [], []
    for name, c in t.groupby("contrast", sort=False):
        for cond, m in (("all months", c.k > -9), ("dry months", c.k >= 0), ("not dry", c.k < 0)):
            level.append(dict(contrast=name, condition=cond, month="Apr-Oct", **over_units(c[m])))
            level += [dict(contrast=name, condition=cond, month=str(mo), **over_units(g))
                      for mo, g in c[m].groupby("month")]
        sp = c.assign(county=c.block.astype(str), shallow=c.A, deep=c.B)
        n = {"shallow": c.groupby("block").n_A.first().sum(), "deep": c.groupby("block").n_B.first().sum()}
        spell += DT.spell_rows(sp, name, n)
        by = c.groupby(["block", "year"]).agg(G=("G", "sum"), A=("A", "sum"), B=("B", "sum"), months=("G", "size"),
                                              deficit_mm=("deficit_mm", "sum"), dry_months=("k", lambda k: (k >= 0).sum()))
        by = by[by.months == len(MONTHS)].reset_index()
        yearly += [dict(contrast=name, year=y, deficit_mm=g.deficit_mm.mean(), dry_months=g.dry_months.mean(),
                        **over_units(g)) for y, g in by.groupby("year")]
        b = c.groupby("block")[["G", "A", "B", "n_A", "n_B"]].mean()
        b["G_dry"] = c[c.k >= 0].groupby("block").G.mean()
        blocks.append(b.reset_index().assign(contrast=name))
    blocks = pd.concat(blocks)
    blocks["lat"] = 31.0 + (blocks.block // 100 + 0.5) * BLOCK_DEG
    blocks["lon"] = -107.0 + (blocks.block % 100 + 0.5) * BLOCK_DEG
    blocks["region"] = np.where(blocks.lat >= 40, "north (40N+)",
                                np.where(blocks.lat >= 37, "central (37-40N)", "south (below 37N)"))
    reg = t.merge(blocks[["block", "region"]].drop_duplicates(), on="block")
    reg = pd.DataFrame([dict(contrast=n, region=r, condition=cond, **over_units(g[m]))
                        for (n, r), g in reg.groupby(["contrast", "region"], sort=False)
                        for cond, m in (("all months", g.k > -9), ("dry months", g.k >= 0), ("not dry", g.k < 0))
                        if m.any()])
    spell = pd.DataFrame(spell).rename(columns={"sample": "contrast", "shallow_cells": "A_pixels",
                                                "deep_cells": "B_pixels", "county_months": "block_months",
                                                "counties": "blocks"})
    spell["outcome"] = spell.outcome.map({"G": "G", "shallow": "A", "deep": "B"})
    tables = dict(level=pd.DataFrame(level), spell=spell, yearly=pd.DataFrame(yearly), blocks=blocks, regions=reg,
                  openet_30m=openet_check(p))
    for k, v in tables.items():
        v.to_csv(f"{OUT}/{k}.csv", index=False)
    r = lambda v: v.round(2).to_string(index=False)                       # noqa: E731
    print(r(pd.read_csv(f"{OUT}/map_vs_wells.csv")))
    print(r(tables["level"].query("month == 'Apr-Oct' or (month == '7' and condition == 'all months')")))
    print(r(spell.query("outcome == 'G'")[["contrast", "months_since_onset", "dry_minus_normal_mm", "lo_mm", "hi_mm",
                                             "block_months", "blocks", "normal_G_mm"]]))
    print(r(tables["yearly"].query("contrast in ['gde_rich_minus_poor', 'shallow_minus_deep', "
                                   "'shallow_minus_deep_low_ground']")))
    print(r(reg))
    print(r(tables["openet_30m"]))


def with_weather(p, panel):
    """Adds each block-month's deficit and k, the months since dry-spell onset (-1 = not dry)."""
    from . import drought_timing as DT
    w = DT.spell_index(monthly_deficit(p, int(panel.block.max()) + 1).rename(columns={"block": "county"}))
    w = w.rename(columns={"county": "block"}).astype({"block": "int64"})
    t = panel.merge(w, on=["block", "year", "month"])
    assert len(t) == len(panel), "a block-month has no weather"
    return t


def buffering(t, land):
    """Per comparison: the extra ET over all months, and how it and each group change in dry-spell months
    (block x calendar-month effects, block clusters). A positive change of G means group A loses less: buffering."""
    from . import drought_timing as DT
    rows = []
    for name, c in t.groupby("contrast", sort=False):
        dry = (c.k >= 0).to_numpy(float)[:, None]
        fe, cl = [(c.block.astype(str) + "_" + c.month.astype(str)).to_numpy()], c.block.astype(str).to_numpy()
        r = dict(land=land, contrast=name, **over_units(c))
        for v in ("G", "A", "B"):
            f, _, ci = DT.fit(c[v].to_numpy(float), dry, fe, cl)
            r.update({f"dry_change_{v}": f["beta"][0], f"dry_change_{v}_lo": ci[0][0], f"dry_change_{v}_hi": ci[0][1]})
        rows.append(r)
    return rows


def cropland():
    """The shallow-minus-deep comparison on rainfed cropland, set beside the natural-vegetation run (run first)."""
    import pandas as pd
    p = paths()
    s = np.load(f"{p['cache']}/static.npz")
    s = {k: s[k] for k in s.files}
    crop = natural_share(p, et_grid(p)[2], s["tpi"].shape, 12, 12)             # IGBP 12: cropland
    rain = (crop >= 0.9) & (s["irrig"] <= 0.01)
    sh, dp, low = rain & (s["dtw_m"] <= SHALLOW), rain & (s["dtw_m"] >= DEEP), s["tpi"] <= LOW
    C = {"shallow_minus_deep": (sh, dp, 1), "shallow_minus_deep_low_ground": (sh & low, dp & low, 1)}
    lon, lat = np.meshgrid(s["lon"], s["lat"])
    block = block_of(lat, lon)
    nat = pd.read_parquet(f"{p['cache']}/block_month.parquet")
    rows = buffering(nat[nat.contrast.isin(list(C) + ["gde_rich_minus_poor"])], "natural vegetation")
    for name, (a, b, _) in C.items():
        both = np.intersect1d(block[a], block[b]).size
        print(f"{name}: rainfed cropland pixels shallow {a.sum()}, deep {b.sum()}, blocks with both {both}", flush=True)
        if not both:
            C = {k: v for k, v in C.items() if k != name}            # nothing to compare: no row, no ET read
    if C:
        t = with_weather(p, block_panel(p, s, C))
        t.to_parquet(f"{p['cache']}/block_month_cropland.parquet", index=False)
        rows += buffering(t, "rainfed cropland")
    out = pd.DataFrame(rows)
    out.to_csv(f"{OUT}/buffering.csv", index=False)
    print(out.round(2).T.to_string())


if __name__ == "__main__":
    {"static": static, "describe": describe, "run": run, "cropland": cropland}[sys.argv[1]]()
