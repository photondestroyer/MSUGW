"""Non-pre-registered check: Option B primary with the missing lower-order term D x Irr, and with county-year x Irr
effects. Reads the same design as primary_b; changes nothing on disk."""
import numpy as np
from pilot.replication import primary_b as P
from pilot.common import stats

K = P.K
rows = []
for s in ("kansas_2011_2015", "sw_nebraska", "texas_high_plains"):
    d = P.design(s)
    X = P.X_of(d)
    cy = (d.county + "_" + d.year.astype(str)).to_numpy()
    D_, I = d.deficit_season_mm.to_numpy(float), d.irr.to_numpy(float)
    specs = {
        "primary (as registered)": (X, [d.cell_id.to_numpy(), cy]),
        "+ D x Irr": (np.column_stack([X, D_ * I]), [d.cell_id.to_numpy(), cy]),
        "county-year x Irr effects": (X, [d.cell_id.to_numpy(), np.char.add(cy.astype(str), I.astype(int).astype(str))]),
    }
    for name, (Xs, fe) in specs.items():
        Xw = stats.within(Xs, fe)
        keep = Xw.std(axis=0) > 1e-9 * np.maximum(Xs.std(axis=0), 1e-12)
        keep[0] = keep[1] = True
        f = stats.fe_ols(d.y.to_numpy(float), Xs[:, keep], fe=fe, cluster=d.county.to_numpy())
        b = float(f["beta"][0] * K); se_c = float(np.sqrt(f["cov"][0, 0])) * abs(K)
        se = se_c * float(np.sqrt(f["df_resid"] / max(f["n"] - len(f["beta"]), 1)))   # fixest headline (2026-11-26)
        lo, hi = stats.ci95(b, se, f["n_clusters"])
        lc, hc = stats.ci95(b, se_c, f["n_clusters"])
        rain = float(f["beta"][1] * K)  # rainfed thickness contrast (Abar x D); irrigated = sum
        rows.append((s, name, round(b, 2), round(float(lo), 2), round(float(hi), 2), round(float(lc), 2),
                     round(float(hc), 2), round(rain, 2), round(b + rain, 2)))
        print(rows[-1], flush=True)

import pandas as pd
out = pd.DataFrame(rows, columns=["sample", "spec", "contrast_mm", "lo_mm", "hi_mm", "lo_current_mm", "hi_current_mm",
                                  "rainfed_mm", "irrigated_mm"])
print(out.to_string(index=False))
out.to_csv(__file__.replace(".py", ".csv"), index=False)
