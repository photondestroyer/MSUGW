# Part 1. Orientation: the question, the plan and what to settle first

## 1.1 The research question in plain words

Over the High Plains aquifer, vegetation can go on transpiring, photosynthesising and holding water through drought when it reaches water that this season's rain did not supply: a shallow water table, or water pumped from the aquifer. **How much function does that water protect, where does the protection fail, does it return, and is it paid for by emptying the aquifer?** Satellites give evapotranspiration (ET), soil moisture, vegetation state and gravity; wells give the water table. Nobody observes the same land with and without its groundwater, so every answer rests on a constructed comparison.

## 1.2 The plan on one page

| Stage | Months | Produces | Question answered | Gate |
|---|---|---|---|---|
| Step 0, S0.1 to S0.7 | 1 to 6 | two grids, quality rules, weather drivers, drought catalogue, groundwater and terrain layers, registered plan, synthetic test cubes | none (no buffering result is examined) | G0 |
| Paper 1, P1.1 to P1.7 | 4 to 16 | monthly map of water use that rain does not explain, its likely source, its volume | when and where does vegetation use water rain did not supply? | G1 |
| Paper 2, P2.1 to P2.7 | 14 to 28 | effect of groundwater access by four designs; sustainability classes | does access sustain function, and is it sustainable? | G2 |
| Paper 3, P3.1 to P3.8 | 22 to 34 | thresholds, distance to failure, recovery and hysteresis, order of decline | where does buffering fail, does it return, how does failure unfold? | G3 |

The central device is a **rain-only expectation model**: learn what vegetation does when rain is its only water, apply it everywhere, and read the excess as subsidy. It is a way of constructing the missing comparison. Its descendants in dryland ecology are rain-use-efficiency and residual-trend methods [@noymeir1973; @huxman2004; @evans2004; @burrell2017], and in groundwater ecology the idea of a groundwater subsidy [@lowry2010].

## 1.3 Your topic against the plan

Your topic names ET and soil moisture as primary variables, GRACE as the most important data set, extensive validation, global scope and a successful pilot in a smaller region. Revision 2 does not cover all of these in the same way.

| Requirement | Revision 2 | Version 3 | Where this report treats it |
|---|---|---|---|
| ET as primary | yes: OpenET, SSEBop, ECOSTRESS | yes, adds a water-balance bound | Parts 6, 9 |
| Soil moisture as primary | no: root-zone moisture drives and checks; microwave data give canopy water | bound uses root-zone water capacity; satellite microwave data used for canopy water | Part 6.3 proposes four roles |
| GRACE central | only a basin-scale volume check in P2.7 | a check of order of magnitude | Part 6.4 proposes three uses and their limits |
| Extensive validation | a pass test for every step; synthetic cubes | adds known-zero sets, well-anchored exposure | Part 12 |
| Global scope | High Plains only; others are future work | unchanged | Part 15.6 |
| Pilot in a smaller region | seven focus landscapes | unchanged | Part 15.1 |

## 1.4 Read this before implementing revision 2 as written

### Checked against your files and public records

1. **The water-table map is a long-term mean, not a 2015 state (v3, Checked).** The public record of the product [@ma2026] describes a long-term mean built from well observations spanning 1914 to 2023, with a nationwide test error of 14.94 m (root mean square). P2.1 forms depth at drought onset as this map, called a 2015 baseline, plus a well anomaly. In depleted areas a century-long mean is not the 2015 depth.
2. **Depth errors are large against the margins used (Checked in your repository).** `plan_v3_build/checks/wtd_wells.json` compares the map with the 2000 to 2023 median at 24,667 aquifer wells: correlation 0.90, bias −3.5 m (map too shallow), root-mean-square error 13.9 m; 5.2 m where wells show 5 m or less; bias −9.9 m where wells show more than 30 m. These figures were computed on the older map file; version 3 says to repeat them on the newer one. P2.1 defines access with a 2 m margin above rooting depth, and P3.1 asks for a break located within ±1 m.
3. **Few flux towers lie on the aquifer (Checked).** Of 291 sites in your reduced list (`AmeriFlux_NEON_sites.xlsx`, sheet `sites_reduced_HH`), three fall on the mapped aquifer: US-SdH (grassland, 2004 to 2009), US-AR2 (grassland, 2009 to 2012, 0.4 km inside the edge) and US-xSL (cropland, 2017 to 2021). None covers the 2022 drought in that list. The Mead pair named in P1.4 lies 8 to 11 km outside (v3). Newer or unlisted records may exist: check the AmeriFlux and NEON portals.
4. **Keep satellite soil moisture out of the expectation model (Checked).** Revision 2 lists the satellite root-zone product as a supply driver and check. The time-varying drivers in your code are weather and a rain-fed soil bucket (`DYN_INPUTS` in `paper1/config.py`), which is right: a satellite-constrained wetness can carry irrigation or shallow water into the "rain-only" expectation.

### Already identified by version 3 (follow it)

| Problem in revision 2 | Direction of the answer in version 3 |
|---|---|
| the residual mixes irrigation, groundwater, run-on and several errors | separate them by their signatures in time and space; three estimators |
| too little rain-only reference land in the wetter part of the aquifer under the 30 m rule | depth rule per vegetation class with a tested ladder |
| annual irrigation maps and the dependent-ecosystem map are derived from vegetation signals | the ecosystem map is not a selection rule or strong label; irrigation maps are checked against registries |
| recent-season greenness inputs can absorb a persistent subsidy | test without them; switch where they absorb too much |
| coverage guarantees assume calibration and target land are alike | weighted conformal calibration [@barber2023] |
| matching on pre-drought function removes part of the effect | pre-event function is not a matching variable |
| vegetation type lies on the path from groundwater to function | report total and within-type effects |
| low ground is wetter with or without groundwater | compare valleys that reach groundwater with dry valleys |
| sustainability classes rest on signals coinciding | water balance per unit that estimates specific yield and net inflow |

### Open: not found in either plan

| Issue | Why it matters | Where |
|---|---|---|
| Paper 3 has not had the detailed revision that Papers 1 and 2 received | it carries the threshold, recovery and mechanism claims | Part 11 |
| order of decline can be an artefact of unequal noise and revisit | a noisier signal is detected later and seems to lag | Part 11 |
| loops between water level and function can come from delay alone | delay is not alternative stable states | Part 11 |
| gravity data enter only at the end | they are the only measurement that sees all storage | Part 6.4 |
| soil moisture is not used as evidence of hidden supply | drying surface soil with sustained ET is the signature of buffering | Parts 6.3, 14 |
| the gravity series in the holdings ends in September 2024 | the core period runs to 2025 | Part 6.4 |

## 1.5 The three habits that make this publishable

1. **Name the quantity before the method** (Part 7). "Buffering" can mean millimetres of water, a weaker drought response, days of delay, faster recovery or a failure depth.
2. **Validate with something the result was not built from** (Part 12).
3. **Write down what would prove you wrong before looking** [@nosek2018], as step S0.7 already requires.
