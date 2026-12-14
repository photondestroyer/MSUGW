# Part 2. The vocabulary

## 2.1 The one-sentence problem

During drought some vegetation keeps using water, fixing carbon and staying hydrated although rain and shallow soil moisture cannot explain it; the question is **how much of that persistence groundwater provides, where it stops, and whether it can last.**

A global map estimates about 8.3 million km² of groundwater-dependent ecosystems in drylands, more than half of them where groundwater storage is declining and only about a fifth with some legal protection [@rohde2024a; @rohde2024brief]. Well records show widespread rapid declines, with some recoveries [@jasechko2024]. Groundwater itself, including the life inside aquifers, has been argued to be an overlooked keystone system [@sacco2024]. For the wider picture, read reviews of groundwater in the changing water cycle [@kuang2024] and of groundwater sustainability [@gleeson2020].

## 2.2 Drought words

| Term | Meaning | Typical measure |
|---|---|---|
| Meteorological drought | less water arriving than normal | precipitation or water-balance indices |
| Soil-moisture (agricultural) drought | root-zone water below normal | soil moisture percentiles |
| Hydrological drought | low rivers, lakes and groundwater | streamflow and storage deficits [@vanloon2015] |
| Groundwater drought | water tables or storage below normal | standardised groundwater indices [@bloomfield2013] |
| Ecological drought | water shortage that pushes ecosystems beyond their ability to cope | ecosystem response [@crausbay2017] |
| Human-modified drought | drought caused or changed by water use and management | attribution [@vanloon2016] |

Ecologists often use "drought" without defining intensity or baseline; state yours [@slette2019].

## 2.3 Stability words (use them exactly)

| Term | Meaning |
|---|---|
| **Resistance** | how little function drops during the disturbance |
| **Recovery** | how far function rebounds afterwards, relative to the low point |
| **Resilience** | used in two ways: return to the pre-disturbance level [@lloret2011], or speed of return after a small disturbance [@pimm1984]. Say which one you mean [@hodgson2015; @ingrisch2018] |
| **Buffering** | a *reduction of the effect of a disturbance* because of an extra supply or store |
| **Threshold** | a value of a driver beyond which the response changes sharply |
| **Tipping point / critical transition** | a self-reinforcing shift to another state; may show slowing recovery beforehand [@scheffer2009] |
| **Hysteresis** | the system does not retrace its path when the driver returns |
| **Legacy effect** | drought impacts that persist after weather returns to normal [@anderegg2015] |

> **Buffering is not resilience.** Buffering is about *what supplies the system during* a drought; resilience is about *how it returns*. A buffered ecosystem can still fail to recover once the buffer is exhausted.

## 2.4 Water words

| Term | Meaning |
|---|---|
| **Depth to water (water-table depth)** | distance from the ground to the water table. Controls whether roots and capillary rise can reach it |
| **Saturated thickness** | thickness of the water-filled aquifer. Controls how much water wells can supply, **not** whether roots can reach it |
| **Storage** | volume of water held (thickness times specific yield, for unconfined aquifers) |
| **Root zone** | soil and weathered rock that roots draw from |
| **Root-zone storage capacity** | largest water deficit the vegetation can draw down [@wangerlandsson2016; @stocker2023] |
| **Capillary rise** | upward flow from the water table into drier soil |
| **Rock moisture** | water in weathered bedrock above the water table [@rempe2018] |
| **Hydraulic redistribution** | roots moving water between soil layers, often upward at night [@caldwell1998] |
| **Phreatophyte** | plant that draws water from the water table or its capillary fringe [@naumburg2005] |
| **Obligate / facultative** | cannot do without groundwater / uses it when available |
| **Extinction depth** | water-table depth below which groundwater evapotranspiration becomes negligible [@shah2007] |

## 2.5 Groundwater-dependent ecosystems (GDEs)

A common three-part division [@eamus2006; @eamus2015]:

1. ecosystems **inside** aquifers and caves;
2. ecosystems fed by **surface expression** of groundwater (springs, rivers' baseflow, wetlands);
3. vegetation relying on **subsurface presence** of groundwater (roots reaching the capillary fringe).

Satellite ET and soil moisture can speak about types 2 and 3 only. Reviews of how these interactions are monitored and modelled are given by @orellana2012, and of what managing groundwater for ecosystem function requires by @saito2021.

## 2.6 Four pathways, one of them an impostor

| Pathway | Mechanism | Controlling variable | Who benefits |
|---|---|---|---|
| **A. Direct access** | roots and capillary rise | depth to water, rooting depth, soil texture | natural and rain-fed vegetation |
| **B. Discharge subsidy** | groundwater feeds streams, springs, wetlands, valley floors | hydraulic connection, head gradient | aquatic and riparian systems |
| **C. Pumped supply** | irrigation from wells | saturated thickness, well capacity, rules, prices | irrigated crops and managed land |
| **D. Impostor: deep soil and rock water** | stored rain in deep soil or bedrock, not groundwater | rooting depth, weathering depth | woody vegetation in many uplands [@mccormick2021; @hahm2019] |

Every satellite "excess" of function can come from A, B, C or D, from lateral surface water, or from data error. **A top-journal paper states which pathway it measures and how it excludes the others.** Your aquifer-thickness pilot measures pathway C. "Buffering provided to ecosystems" is mainly A and B.

## 2.7 Words the plan uses

| Term | Meaning |
|---|---|
| **Dry-down event** | a drought episode with a stated start and end rule, from the shared catalogue (S0.4) |
| **Reference population** | land and years assumed to use only rain, used to train the expectation (P1.1) |
| **Rain-only expectation** | what vegetation would show with this weather and soil if rain were its only water |
| **Residual, excess** | observed minus expected |
| **Subsidy index** | one number combining the standardised excess of several signals (P1.4) |
| **State** | monthly label of a pixel: rain-coupled, subsidised, stressed, bare, or water (P1.5) |
| **Exposure** | the access whose effect is studied, here groundwater within reach (P2.1) |
| **HAND** | height above the nearest drainage: how high a point sits above its local channel |
| **Aridity index** | long-term rain divided by reference ET |
| **Specific yield** | water released per unit fall of the water table, as a fraction |
| **Area of applicability** | where a model's inputs resemble its training data well enough to trust it |
| **Coverage** | share of observations that fall inside a stated prediction interval |
| **Known-zero land** | land where the true excess is believed to be zero, used to count false alarms |
| **Placebo (negative control)** | a test where no effect should appear |
