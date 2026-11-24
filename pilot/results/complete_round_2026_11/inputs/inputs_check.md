# Replication inputs check (no ET value read)

root: `H:/MSU_GWB/drive_local/MSUGWB`

## OpenET v2.1

| region | status | tile_years_or_months |
|---|---|---|
| sw_nebraska | ok | 405 |
| texas_high_plains | ok | 810 |

Pixel-weighted over tiles and May-September (overlapping zone tiles counted on each tile):

| region | year | n_px | share_any | share_ge4 |
|---|---|---|---|---|
| sw_nebraska | 2016 | 222010350 | 0.915 | 0.914 |
| sw_nebraska | 2017 | 222010350 | 0.902 | 0.9 |
| sw_nebraska | 2018 | 222010350 | 0.918 | 0.917 |
| sw_nebraska | 2019 | 222010350 | 0.92 | 0.92 |
| sw_nebraska | 2020 | 222010350 | 0.92 | 0.919 |
| sw_nebraska | 2021 | 222010350 | 0.916 | 0.915 |
| sw_nebraska | 2022 | 222010350 | 0.926 | 0.926 |
| sw_nebraska | 2023 | 222010350 | 0.919 | 0.918 |
| sw_nebraska | 2024 | 222010350 | 0.925 | 0.925 |
| texas_high_plains | 2016 | 963733170 | 0.54 | 0.539 |
| texas_high_plains | 2017 | 963733170 | 0.531 | 0.529 |
| texas_high_plains | 2018 | 963733170 | 0.524 | 0.521 |
| texas_high_plains | 2019 | 963733170 | 0.522 | 0.521 |
| texas_high_plains | 2020 | 963733170 | 0.541 | 0.541 |
| texas_high_plains | 2021 | 963733170 | 0.54 | 0.54 |
| texas_high_plains | 2022 | 963733170 | 0.54 | 0.538 |
| texas_high_plains | 2023 | 963733170 | 0.542 | 0.542 |
| texas_high_plains | 2024 | 963733170 | 0.542 | 0.542 |

## SMAP L3E

SPL3SMP_E_TX_NE_rep_20261119.nc: 2015-03-31 to 2026-11-18, 4166 days, 85 missing, 2 gaps of 7+ days; overpass am, D17 {'retrieval_qual_flag_bit0': 0}

| region | year | days | cells | share_valid |
|---|---|---|---|---|
| texas_high_plains | 2015 | 152 | 6900 | 0.339 |
| texas_high_plains | 2016 | 151 | 6900 | 0.387 |
| texas_high_plains | 2017 | 153 | 6900 | 0.39 |
| texas_high_plains | 2018 | 153 | 6900 | 0.381 |
| texas_high_plains | 2019 | 120 | 6900 | 0.379 |
| texas_high_plains | 2020 | 153 | 6900 | 0.407 |
| texas_high_plains | 2021 | 153 | 6900 | 0.393 |
| texas_high_plains | 2022 | 108 | 6900 | 0.378 |
| texas_high_plains | 2023 | 153 | 6900 | 0.369 |
| texas_high_plains | 2024 | 153 | 6900 | 0.394 |
| texas_high_plains | 2025 | 153 | 6900 | 0.394 |
| texas_high_plains | 2026 | 153 | 6900 | 0.398 |
| sw_nebraska | 2015 | 152 | 3774 | 0.403 |
| sw_nebraska | 2016 | 151 | 3774 | 0.457 |
| sw_nebraska | 2017 | 153 | 3774 | 0.456 |
| sw_nebraska | 2018 | 153 | 3774 | 0.454 |
| sw_nebraska | 2019 | 120 | 3774 | 0.439 |
| sw_nebraska | 2020 | 153 | 3774 | 0.47 |
| sw_nebraska | 2021 | 153 | 3774 | 0.471 |
| sw_nebraska | 2022 | 108 | 3774 | 0.456 |
| sw_nebraska | 2023 | 153 | 3774 | 0.45 |
| sw_nebraska | 2024 | 153 | 3774 | 0.478 |
| sw_nebraska | 2025 | 153 | 3774 | 0.479 |
| sw_nebraska | 2026 | 153 | 3774 | 0.476 |

Gaps of 7+ days:

| start | end | days |
|---|---|---|
| 2019-06-20 | 2019-07-22 | 33 |
| 2022-08-07 | 2022-09-19 | 44 |
