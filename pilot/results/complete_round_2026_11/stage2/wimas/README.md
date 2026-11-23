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
| link rows, 37 study counties | 48783 |
| IRR, groundwater, A/V right-point pairs | 48030 |
| points serving more than one right | 7609 |
| units | 21205 |
| duplicate point records (dropped, all copies) | 0 |
| linked points found in the use table | 32565 |
| linked points NOT in the use table | 5615 |
| units with a clear one-cell link | 14138 |
| units with thickness | 17018 |
| corn units | 5862 |
| unit-years flagged: missing | 0 |
| unit-years flagged: zero_use | 50072 |
| unit-years flagged: use_no_acres | 35 |
| unit-years flagged: depth_gt_1000 | 272 |

Clean unit-years (no flag): 187742 of 238121; units 15461; with a clear cell link 142029.

## Applied depth of clean unit-years by year (mm)

| year | count | 25% | 50% | 75% |
|---|---|---|---|---|
| 2011 | 1.47e+04 | 316 | 437 | 545 |
| 2012 | 1.46e+04 | 318 | 423 | 518 |
| 2013 | 1.46e+04 | 231 | 334 | 457 |
| 2014 | 1.46e+04 | 239 | 328 | 430 |
| 2015 | 1.46e+04 | 218 | 311 | 401 |
| 2016 | 1.45e+04 | 189 | 282 | 375 |
| 2017 | 1.44e+04 | 205 | 299 | 394 |
| 2018 | 1.44e+04 | 190 | 275 | 365 |
| 2019 | 1.42e+04 | 158 | 253 | 362 |
| 2020 | 1.43e+04 | 231 | 319 | 415 |
| 2021 | 1.43e+04 | 226 | 324 | 419 |
| 2022 | 1.44e+04 | 308 | 415 | 510 |
| 2023 | 1.42e+04 | 206 | 301 | 393 |
