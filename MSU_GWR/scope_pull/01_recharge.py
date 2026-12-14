"""recharge_rpsy_malakar2025.nc - daily RpSy and RpSyu at the 485 wells (Malakar et al. 2025, Zenodo 13323242),
values exactly as in the published CSVs, on one daily axis (days without a value are NaN)."""
import os

import numpy as np
import pandas as pd

import ptx
from ptx import E

log, run, pieces = ptx.start("recharge")
w = ptx.wells()
ids = [s for s, m in zip(w["site_no"], w["in_malakar"]) if m == 1]
folder = os.path.join(ptx.MALAKAR, "RpSy Data", "RpSy Data")
frames = {s: pd.read_csv(os.path.join(folder, f"{s}.csv"), parse_dates=["Date"]) for s in ids}
t0 = min(f["Date"].min() for f in frames.values())
t1 = max(f["Date"].max() for f in frames.values())
n = (t1 - t0).days + 1
rpsy = np.full((len(ids), n), np.nan, "float64")
rpsyu = np.full((len(ids), n), np.nan, "float64")
for i, s in enumerate(ids):
    f = frames[s]
    if list(f.columns) != ["Date", "RpSy (m)", "RpSyu (m)"] or f["Date"].duplicated().any():
        raise E.DataIntegrityError(f"{s}.csv: unexpected columns or duplicate dates")
    k = (f["Date"] - t0).dt.days.values
    rpsy[i, k], rpsyu[i, k] = f["RpSy (m)"].values, f["RpSyu (m)"].values
pieces.save("all", dict(rpsy=rpsy, rpsyu=rpsyu))
sub = {k: v[: len(ids)] for k, v in w.items()}
ptx.write_nc(os.path.join(ptx.OUT, "recharge_rpsy_malakar2025.nc"), dict(well=len(ids), time=n),
             dict(ptx.well_coords(sub), time=(("time",), np.arange(n, dtype="int32"),
                                              dict(units=f"days since {t0:%Y-%m-%d} 00:00:00", calendar="standard"))),
             {"rpsy": dict(dims=("well", "time"), dtype="float64", fill=np.nan, chunks=(64, 3653),
                           attrs=dict(units="m", long_name="daily recharge per unit specific yield (RpSy)")),
              "rpsyu": dict(dims=("well", "time"), dtype="float64", fill=np.nan, chunks=(64, 3653),
                            attrs=dict(units="m", long_name="RpSy with specific yield varying with water-table depth"))},
             [("all", {"rpsy": (slice(None), slice(None)), "rpsyu": (slice(None), slice(None))})], pieces,
             dict(title="Daily RpSy and RpSyu at the 485 wells",
                  source="Malakar et al. 2025, ESSD 17, 1515-1528; data doi:10.5281/zenodo.13323242 (RpSy Data.zip)",
                  comment="Copied value for value from the published CSVs (float64). RpSy is recharge per unit "
                          "specific yield, not a recharge volume; magnitudes are not comparable between wells."))
log.info("%d wells, %s to %s", len(ids), t0.date(), t1.date())
