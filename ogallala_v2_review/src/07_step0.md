# Part 8. Implementing Step 0: the shared foundation

Step 0 looks at no buffering result. Errors made here pass silently into all three papers.

## 8.1 S0.1 Two grids and a crosswalk

**Master.** The modifiable areal unit problem: results change with the size and placement of blocks [@jelinski1996]. Exact pixel mapping against resampling. **Failure modes.** Mixed field edges in 480 m blocks (v3's geometry calculation: a block lying wholly inside a pivot circle exists for only about 11% of pivots, and one at least 80% inside for about 77%, so keep within-block distributions); projections across map zones. Report headline effects by scale and treat disagreement as information, as rule R4 intends (v3 repeats them at four scales).

## 8.2 S0.2 One quality layer

**Master.** Landsat cross-sensor adjustment [@roy2016]; microwave and fluorescence quality flags. **Failure mode.** Sensor changes that line up with wet or dry periods (v3). Plant a known defect in a test and show the rule catches it, as the plan requires.

## 8.3 S0.3 Supply and demand drivers

**Master.**

| Index | Measures | Reading |
|---|---|---|
| SPI | rainfall anomaly | @stagge2015 |
| SPEI | rain minus evaporative demand | @vicente2010; @stagge2015 |
| EDDI | evaporative demand alone | @hobbins2016 |
| VPD | dryness of the air | @novick2016; @fu2022 |

Drought indices act at different time scales on different vegetation [@vicente2013]. Gridded weather comes from @abatzoglou2013.

**Failure modes.** Fitting indices on the period you test (leakage); one rain product (local storms). **Keep the soil bucket rain-only** and use it for the whole period, so that there is no break in 2015 and no irrigation signal in a driver. Check it against satellite root-zone estimates [@reichle2019] without feeding them in.

## 8.4 S0.4 Drought event catalogue

**Master.** Drought monitor categories [@svoboda2002]; flash drought [@otkin2018]; runs of extreme evaporative demand [@kukal2025]; drought as a continuum [@vanloon2024].

**Failure modes.** Thresholds chosen after seeing results; events defined with data that irrigation affects. **Open:** define the flash-drought variant from the rain-only bucket, not from satellite soil moisture, so that exposed and unexposed land share the same event dates.

## 8.5 S0.5 Groundwater exposure and dynamics

**Master.** Trend estimation robust to outliers; irregular and seasonal well sampling; modelled depth maps [@fan2013; @ma2026].

**Failure modes.**

- The depth map is a long-term mean with errors of metres (Part 1.4).
- Wells are measured mostly in a few months, and v3 reports large gaps after 2016 in four states: onset depth is then a spring value or missing.
- Wells sit where people pump; shallow natural areas are under-sampled.

**v3:** takes exposure from wells, counts a block as measured only within 5 km of a recently measured well, and draws errors. Publish that coverage as a map.

## 8.6 S0.6 Terrain position

**Master.** Height above nearest drainage [@nobre2011]. **Failure mode.** Low position means shallow water, run-on and different soil at once; the dry-valley comparison of v3 is the answer.

## 8.7 S0.7 Registered plan and synthetic test cubes

**Master.** Preregistration [@nosek2018]; false discovery rate [@benjamini1995]; planting known effects.

**Make the harness hard.** Plant effects together with the problems that will hide them.

| Plant | Then add |
|---|---|
| subsidy of known size | persistence through all months; rain error shared by neighbours |
| threshold at known depth | depth error of the size measured at wells |
| lag between signals | each sensor's noise, revisit and gaps; also a **zero-lag** case |
| no effect at all | terrain-correlated soil differences, to measure false positives |

A pipeline that recovers effects only in clean synthetic data has not been tested.
