# WIMAS panel, Kansas 2011-2023 (round 2, D35; built, not yet modelled)

Round 2, Stage 2: the WIMAS panel, Kansas 2011-2023 (decision D35). Builds and cleans it; no model is fitted here.

Units: points of diversion (PoD) joined by shared water rights. Rights and PoDs form a graph (a right links its
PoDs); each connected group is one unit, so a PoD that serves several rights is counted once. Only irrigation (IRR),
groundwater (G), appropriated or vested (A, V) rights, from the WIMAS right-to-point downloads (pilot test/WIMAS/raw,
one file per county by raw_index.csv).
Use per PoD and year: ACRES_YYYY and AF_USED_IRR_YYYY of the KGS points-of-diversion table, summed per unit.
Outcomes per unit-year: acres share (acres / the unit's largest reported acres), withdrawal (acre-feet), applied depth
(mm = acre-feet / acres x 304.8). Flags (counted): missing year, zero use, use without acres, depth above 1000 mm,
duplicate PoD records (dropped).
Link to cells (departure, D35): the quarter section holding each PoD; a unit has a clear link when all its PoDs lie
in one cell. Thickness: cell mean A over 2011-2023 (Check 2.4), capped at 70 m (D34); corn unit: linked cell corn in
>= 2 of 2013-2015 (D05).
Run:  PILOT_RUN_MODE=main python -m pilot.phase3.wimas_panel


## Counts

| step | n |
|---|---|
| link rows, 35 study counties | 46296 |
| IRR, groundwater, A/V right-point pairs | 45543 |
| points serving more than one right | 7150 |
| units | 20273 |
| duplicate point records (dropped, all copies) | 0 |
| linked points found in the use table | 31009 |
| linked points NOT in the use table | 5330 |
| units with a clear one-cell link | 13564 |
| units with thickness | 16360 |
| corn units | 5757 |
| unit-years flagged: missing | 0 |
| unit-years flagged: zero_use | 46122 |
| unit-years flagged: use_no_acres | 33 |
| unit-years flagged: depth_gt_1000 | 258 |

Clean unit-years (no flag): 181256 of 227669; units 14885; with a clear cell link 137692.

## Applied depth of clean unit-years by year (mm)

| year | count | 25% | 50% | 75% |
|---|---|---|---|---|
| 2011 | 1.42e+04 | 324 | 442 | 549 |
| 2012 | 1.41e+04 | 323 | 426 | 520 |
| 2013 | 1.41e+04 | 233 | 336 | 460 |
| 2014 | 1.41e+04 | 241 | 330 | 432 |
| 2015 | 1.4e+04 | 221 | 315 | 404 |
| 2016 | 1.4e+04 | 192 | 285 | 378 |
| 2017 | 1.39e+04 | 209 | 302 | 396 |
| 2018 | 1.39e+04 | 193 | 279 | 367 |
| 2019 | 1.37e+04 | 162 | 258 | 365 |
| 2020 | 1.38e+04 | 236 | 323 | 419 |
| 2021 | 1.38e+04 | 232 | 329 | 422 |
| 2022 | 1.39e+04 | 315 | 419 | 513 |
| 2023 | 1.38e+04 | 211 | 305 | 396 |
