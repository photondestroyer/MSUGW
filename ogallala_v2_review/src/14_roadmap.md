# Part 15. Doing it: pilot, study plan and your decisions

## 15.1 A pilot in a smaller region of interest

Revision 2 already defines seven focus landscapes. A pilot should test the **whole chain** where truth is best.

| Option | Pathway tested | Independent truth | Weakness |
|---|---|---|---|
| FL5 Sheridan-6 and surroundings | irrigation | reported water use by point of diversion; a dated policy change | one treated district; little natural groundwater signal |
| FL2 Nebraska Sand Hills | natural groundwater | wells; published ET and water-balance measurements [@billesbach2012]; tower US-SdH, 2004 to 2009 | tower predates later droughts and satellite soil moisture; some wells sparse |
| FL4 Arkansas River and Great Bend Prairie | riparian and shallow water, with pumping | wells, stream gauges, Kansas water-use records | several water sources overlap |

**Compiler's suggestion (your decision):** pair FL5 (does the machinery find water we know was applied?) with FL2 (can it find water nobody applied?). Add FL4 only after both pass, because it mixes the two.

## 15.2 Cheap checks to run first

| # | Check | Why first | Needs |
|---|---|---|---|
| 1 | depth-map error against wells, per focus landscape | decides whether exposure can be defined from the map | holdings only |
| 2 | plot regional GRACE storage, north, centre, south, with gaps | shows whether G1 and G3 have any power | holdings, extended series |
| 3 | OpenET year-to-year variation against a water balance or towers | if damped, drought-year excess is biased | holdings; tower data |
| 4 | synthetic harness with measured depth error and a zero-lag case | shows what Paper 3 can claim before it is built | code only |
| 5 | within-footprint slope of ET against surface soil moisture in FL2 and FL5 | first test of idea 1 | holdings |

## 15.3 Pilot work packages

| WP | Content | Gate to pass | Stop or change if |
|---|---|---|---|
| 0 | choose quantities (Part 7), smallest effect worth detecting, withheld sites; register | written and dated | no agreement on the quantity |
| 1 | inputs and error audit (checks 1 to 3) | error budget per landscape | errors exceed the effect sought |
| 2 | harness with those errors | planted effects recovered; false positives at the stated rate | no estimator passes |
| 3 | rain-only benchmark (idea 8) | beats climatology and the fallow-trained baseline on held-out reference land | no gain over the simple baseline |
| 4 | detection against pumping and known-zero land | pass marks of P1.2 and P1.6 | known-zero excess too frequent |
| 5 | effect designs with placebos | designs agree; placebos near zero | sign disagreement |
| 6 | scale to more landscapes | pilot report written first | any earlier gate reopened |

## 15.4 What your thickness pilot teaches this plan

Your aquifer-thickness pilot concerns **pumped supply to irrigated fields**, controlled by saturated thickness. It informs the irrigation thread, Design D and above all version 3's new step on irrigated buffering and saturated thickness (Part 10). It does not measure access by natural vegetation, which depends on depth to water and hydraulic connection. If its weak year-to-year pattern arose partly from damped ET variation [@zhao2025et], Paper 1's excess shares that weakness: hence check 3.

## 15.5 Study plan and mastery checklist

| Weeks | Study | You have mastered it when you can ... |
|---|---|---|
| 1 | Parts 1 to 3 | explain depth, thickness, storage and the four pathways without notes |
| 2 | ET and soil water: @seneviratne2010; @allen1998; @melton2022; @volk2024 | say how OpenET fills the days between overpasses and when that fails |
| 3 | groundwater and plants: @eamus2015; @fan2017; @miguezmacho2021; @mccormick2021 | argue whether a given excess could be rock water |
| 4 | gravity: @tapley2019; @landerer2020; @vishwakarma2018; @rateb2020 | state what GRACE cannot resolve here and why |
| 5 | expectation models: @burrell2017; @kratzert2019; @boser2024 | build a rain-only baseline and break it with leakage on purpose |
| 6 | calibration and transfer: @romano2019; @meyer2021; @barber2023 | explain why coverage on reference land proves nothing about exposed land |
| 7 and 8 | causal inference: @pearl2009; @cinelli2022; @stuart2010; @chernozhukov2018 | draw the diagram and justify every control |
| 9 | panels and policy: @callaway2021; @rambachan2023; @conley2011 | say what parallel drought responses means for your land |
| 10 | thresholds and errors: @andersen2009; @muggeo2003; @kuchenhoff1997; @sivula2020 | show by simulation how depth error hides a step |
| 11 | resilience and hysteresis: @ingrisch2018; @beisner2003; @smith2023 | distinguish delay from alternative states |
| 12 | design: @nosek2018; @roberts2017; @ploton2020 | write the registered analysis plan |

Do one small exercise per week on your own data; reading alone will not reveal the failure modes.

## 15.6 Beyond the High Plains

Revision 2 moves other basins to future work. Plan for transfer now by keeping each step's local inputs replaceable.

| Local input | Elsewhere | Cost of replacing it |
|---|---|---|
| Landsat 30 m ET (OpenET, western United States) | global ET products, or a thermal model run yourself | coarser; weaker field detail [@fisher2017; @miralles2025] |
| Cropland Data Layer and national irrigation maps | global irrigation maps [@siebert2015] | static and coarse |
| dense well records | sparse or absent; global compilations [@jasechko2024] and modelled depth [@fan2013] | exposure error grows sharply |
| pumping records | rarely available | volume validation falls back on gravity and water balance |
| gravity | global | unchanged: the one input that transfers fully |

Choose the next region by contrast (a natural-dominated dryland and a recovering aquifer), and state where the method is invalid: persistent cloud, snow-dominated water balance, dense canopy for microwave retrievals, and strong surface-water irrigation.

## 15.7 Decisions that are yours

These are the open questions of revision 2, with points to weigh. The report does not decide them.

| Question | Weigh |
|---|---|
| keep FL1 to FL7? | where independent truth exists (15.1) matters more than number of sites |
| 30 m depth and 10 m height rules | v3 replaces the single depth rule with a ladder per class; local knowledge of deep rooting changes it |
| access to pumping and label data | without metered or reported volumes, P1.7 has no independent test |
| publish Paper 1 data separately? | a data paper forces documentation; it also exposes errors early |
| Colab or lab server | reproducibility and storage of about 3.5 TB of Landsat (revision 2) |
| thermal canopy temperature in the rain-only model | from 2018 only: keeps training shorter, or keep it as an independent check |
| one growing season or class calendars | winter wheat and rangeland differ; one season biases some classes |
| venues | Part 13.3 |

**One more decision this report raises:** whether to implement revision 2, version 3, or version 3 for Papers 1 and 2 with revision 2 plus Part 11 for Paper 3. The third follows from the findings here, and it is still your choice.
