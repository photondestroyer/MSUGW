"""Round 2, Stage 2 (D34): OpenET over each cohort cell's BASELINE-IRRIGATED pixels, June-August 2016-2024.

A 30 m OpenET pixel counts when the LANID pixel nearest its centre is irrigated in >= COHORT_MIN_IRR_YEARS (4) of
the label years 2011-2015. The mask is built once per tile (pixel centres -> EPSG:5070 -> LANID row/col) and cached.
Per cell, month and variable (ensemble and the six models): the mean over masked pixels with a valid value (models:
count > 0, et_cells.valid_pixels); missing unless >= 80% of the masked pixels are valid (the D21 share). Output per
cell-year: June, July, August, and July + August (both months valid). Reuses the et_cells tile machinery.
Status: the Kansas result was seen on 2026-11-17, so results built on this are exploratory. Written only to
pilot/results/complete_round_2026_11/stage2/pixel_et (not under the gated pilot outputs); run while the freeze
deviation for the decision-log text edit (proposed_by only) was still to be recorded.
Run:  PILOT_RUN_MODE=main PILOT_WORKERS=4 python -m pilot.phase3.pixel_et
"""
import os

import numpy as np

MONTHS = [6, 7, 8]
LABEL_YEARS = list(range(2011, 2016))
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results",
                   "complete_round_2026_11", "stage2", "pixel_et")


def irr_mask(F, strip=512, label_years=None):
    """Baseline-irrigated pixels of one tile frame F (crs, x0, y0, w, h; 30 m), from LANID 2011-2015 (or the
    given label years: the Kansas 2011-2015 sample is labelled from 2006-2010)."""
    from pyproj import Transformer
    from .. import config as C
    from ..common import io
    ln = io.lanid()
    years = [int(v) for v in ln["time"][:]]
    ti = [years.index(y) for y in (label_years or LABEL_YEARS)]
    inv = ~io.lanid_transform(ln)
    var = ln["irrigated"]
    H, Wd = var.shape[1:]
    tf = Transformer.from_crs(F["crs"], "EPSG:5070", always_xy=True)
    out = np.zeros((F["h"], F["w"]), bool)
    cx = F["x0"] + 30.0 * (np.arange(F["w"]) + 0.5)
    for r0 in range(0, F["h"], strip):
        r1 = min(r0 + strip, F["h"])
        X, Y = np.meshgrid(cx, F["y0"] - 30.0 * (np.arange(r0, r1) + 0.5))
        x, y = tf.transform(X.ravel(), Y.ravel())
        col, row = inv * (np.asarray(x), np.asarray(y))
        col, row = np.floor(col).astype(np.int64), np.floor(row).astype(np.int64)
        ok = (row >= 0) & (row < H) & (col >= 0) & (col < Wd)
        if not ok.any():
            continue
        a0, a1, b0, b1 = row[ok].min(), row[ok].max() + 1, col[ok].min(), col[ok].max() + 1
        lab = np.stack([np.asarray(var[t, a0:a1, b0:b1]) for t in ti])          # (5, h, w)
        n_irr = (lab == 1).sum(axis=0)
        m = np.zeros(len(row), bool)
        m[ok] = n_irr[row[ok] - a0, col[ok] - b0] >= C.COHORT_MIN_IRR_YEARS
        out[r0:r1] = m.reshape(r1 - r0, F["w"])
    ln.close()
    return out


def pixel_part(job):
    """Worker: per cell and month of one tile-year, sums and counts over baseline-irrigated pixels."""
    import pandas as pd
    from .. import config as C
    from ..common import zonal
    from ..phase1 import et_cells as ET
    ids, ds, ts = ET.open_job(job)
    r0, r1, c0, c1 = job["window"]
    mask = np.unpackbits(np.load(job["mask_path"])["m"])[:job["frame"]["h"] * job["frame"]["w"]].astype(bool)
    mask = mask.reshape(job["frame"]["h"], job["frame"]["w"])[r0:r1, c0:c1]
    ids = np.where(mask, ids, -1)
    n = job["n"]
    present = np.unique(ids[ids >= 0])
    if not len(present):
        ds.close()
        return None
    _, n_mask = zonal.total(ids, np.ones(ids.shape), n)
    out = []
    for mo, k in ts:
        t = (k, *job["window"])
        rec = dict(cell=job["cell_id"][present], year=job["year"], month=mo, n_mask=n_mask[present])
        ens = ET.read_at(ds, C.ET_ENSEMBLE, t).astype("float64")
        ens[ens == ET.FILL] = np.nan
        s, c = zonal.total(ids, ens, n)
        rec[f"{C.ET_ENSEMBLE}_sum"], rec[f"{C.ET_ENSEMBLE}_n"] = s[present], c[present]
        for m in C.ET_MODELS:
            raw = ET.read_at(ds, f"et_{m}", t)
            v = raw.astype("float64")
            v[~ET.valid_pixels(ds, m, t, et=raw)] = np.nan
            s, c = zonal.total(ids, v, n)
            rec[f"et_{m}_sum"], rec[f"et_{m}_n"] = s[present], c[present]
        out.append(pd.DataFrame(rec))
    ds.close()
    return pd.concat(out, ignore_index=True) if out else None


def main():
    import logging
    import pandas as pd
    from .. import config as C
    from ..common import grids, io
    from ..core.errors import PipelineStop
    from ..phase1 import et_cells as ET
    from .explore_t1_by_month import _Ctx
    if C.RUN_MODE != "main":
        raise PipelineStop("reads the frozen main-mode cells: run with PILOT_RUN_MODE=main")

    class Ctx(_Ctx):
        log = logging.getLogger("pilot.pixel_et")
        check_budget = staticmethod(lambda: None)
    ctx = Ctx()
    parts = f"{OUT}/parts"
    os.makedirs(parts, exist_ok=True)
    cells, scope = ET.scoped_cells(ctx)
    scope = scope & (cells.role == "cohort").to_numpy()
    print(f"cohort cells in scope: {int(scope.sum())}", flush=True)

    # ══════ STEP P-1  baseline-irrigated masks, one per tile (cached) ══════
    frames = io.tile_frames("openet")
    mdir = f"{C.shared_root()}/irrmask"
    os.makedirs(mdir, exist_ok=True)
    mpath = {}
    for tile in C.KS_TILES:
        F = frames.get(tile)
        if F is None:
            continue
        p = f"{mdir}/irrmask_{grids.frame_key(F)}.npz"
        if not os.path.exists(p):
            m = irr_mask(F)
            np.savez_compressed(p, m=np.packbits(m.ravel()))
            print(f"mask {tile}: {m.mean():.3f} of the frame baseline-irrigated", flush=True)
        mpath[tile] = p

    # ══════ STEP P-2  tile-years -> parts (resumable) ══════
    done = set(os.listdir(parts))
    jobs = ET.tile_jobs(ctx, cells, scope, C.PANEL_YEARS, MONTHS, done=done, n=len(cells),
                        cell_id=cells.cell_id.to_numpy())
    for j in jobs:
        j["mask_path"] = mpath[j["tile"]]
    print(f"{len(jobs)} tile-years to read ({len(done)} done before)", flush=True)
    for key, df in ET.run_jobs(ctx, pixel_part, jobs):
        if df is not None:
            df.to_parquet(f"{parts}/{key}.parquet", index=False)
        print("  part", key, flush=True)

    # ══════ STEP P-3  cell means (>= 80% of masked pixels valid), cell-year table ══════
    allp = pd.concat([pd.read_parquet(f"{parts}/{f}") for f in sorted(os.listdir(parts))], ignore_index=True)
    allp = allp.groupby(["cell", "year", "month"], as_index=False).sum()
    vars_ = [C.ET_ENSEMBLE] + [f"et_{m}" for m in C.ET_MODELS]
    for v in vars_:
        ok = (allp[f"{v}_n"] >= 0.8 * allp.n_mask) & (allp.n_mask > 0)
        allp[v] = np.where(ok, allp[f"{v}_sum"] / allp[f"{v}_n"].clip(lower=1), np.nan)
    wide = allp.pivot_table(index=["cell", "year"], columns="month", values=vars_ + ["n_mask"])
    wide.columns = [f"{v}_m{m}" for v, m in wide.columns]
    wide = wide.reset_index()
    for v in vars_:
        wide[f"{v}_julaug"] = wide[f"{v}_m7"] + wide[f"{v}_m8"]                 # NaN unless both months valid
    wide = wide.rename(columns={"cell": "cell_id", "n_mask_m7": "n_irr_px"}).drop(
        columns=[c for c in wide.columns if c.startswith("n_mask_")], errors="ignore")
    wide.to_parquet(f"{OUT}/pixel_et_cell_year.parquet", index=False)
    print(f"cell-years {len(wide)}, cells {wide.cell_id.nunique()}; July+August ensemble valid "
          f"{wide[f'{C.ET_ENSEMBLE}_julaug'].notna().mean():.3f}; median baseline-irrigated pixels per cell "
          f"{wide.n_irr_px.median():.0f}", flush=True)


if __name__ == "__main__":
    main()
