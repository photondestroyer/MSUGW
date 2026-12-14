# Part 10. Causal inference toolbox

| Design | Uses | Key assumption | Typical failure here |
|---|---|---|---|
| Matching [@stuart2010] | similar places with and without access | no unmeasured confounder | valley position differs in more than water |
| Doubly robust continuous exposure [@kennedy2017] | dose-response over depth | as above, plus overlap | few deep sites in wet climates |
| Causal forests [@wager2018], double machine learning [@chernozhukov2018] | effects that vary by place | as above | flexible models cannot fix confounding |
| Panel with place and time effects [@dell2014; @blanc2017] | drought years against normal years | sensitivity not driven by other traits | your pilot's placebo problem |
| Difference-in-differences, staggered timing [@callaway2021] | policy or pumping start dates | parallel trends | anticipation, spill-overs |
| Regression discontinuity [@imbens2008] | management boundaries | nothing else jumps at the line | boundaries drawn along hydrology |
| Synthetic control [@abadie2010] | one treated region | untreated combination tracks it | few donors |
| Time-series causal discovery [@runge2019] | lagged links among fluxes and storage | no hidden common drivers | weather drives everything |

**Mandatory defences**

- **Negative controls:** outcomes or places that cannot respond to the buffer [@lipsitch2010].
- **Wet-year placebo** and **shifted-exposure** randomisation.
- **Sensitivity to unmeasured confounding** [@vanderweele2017].
- **Spatially and cluster-robust errors** [@conley1999; @cameron2015].
- **Errors in the exposure** bias slopes towards zero; model them [@fuller1987].
- **Control the false discovery rate** across many pixels or tests [@benjamini1995].
- **Preregister** the primary test and minimum effect [@nosek2018].

# Part 11. Validation

## 11.1 Ground truth

| Source | Validates | Limit |
|---|---|---|
| Flux towers [@pastorello2020] | ET and photosynthesis, EF | energy closure; few sites with water-table loggers |
| Sap flow [@poyatos2021] | transpiration and its decline | trees, small areas |
| Isotopes [@evaristo2017] | water source | campaigns, upscaling |
| Wells and logger sawtooth [@jasechko2024; @loheide2005] | depth, groundwater ET | wells rarely under natural vegetation |
| Tree die-off database [@hammond2022] | failures of function | presence records only |
| Dependent-ecosystem atlases [@howard2010; @doody2017; @rohde2024a] | location of access | partly built from the same satellite signals (greenness; for the global map also ET and temperature) |
| Crop yield statistics | outcome on managed land | county scale, management |
| Irrigation maps [@siebert2015; @xie2019] | separating pathway C | omission in wet years |

## 11.2 Five levels

1. **Inputs:** bias of ET, rain and soil moisture locally; triple collocation where possible [@gruber2016; @mccoll2014].
2. **Signal:** does the metric behave as expected at sites with known access and known no-access?
3. **Attribution:** does it vanish with depth, in wet periods and in negative controls?
4. **Budget:** are summed subsidies compatible with gravity and pumping (closure [@pan2012])?
5. **Transfer:** held-out regions and droughts, with block cross-validation [@roberts2017; @ploton2020] and a stated area of applicability [@meyer2021].

## 11.3 The missing level: synthetic truth

The buffer is never observed (Part 2.1). A method can therefore be tested for **recovery of a known answer** only in a simulated world: generate data with an integrated groundwater and land model, degrade them to satellite resolution and noise, apply each method, and score the error. This is standard in observing-system simulation experiments and was not found for buffering metrics in one targeted search.

## 11.4 Checklist before submission

- [ ] Estimand, pathway, area and period stated for each number.
- [ ] Exposure built without the outcome.
- [ ] At least two ET families, one thermal.
- [ ] Wet-period placebo and negative control reported.
- [ ] Minimum detectable effect computed beforehand.
- [ ] Ground sites with and without access, withheld from fitting.
- [ ] Irrigated, surface-water-fed and rain-only land separated.
- [ ] Null and contrary results reported.

# Part 12. Global scope

## 12.1 Global building blocks

| Need | Products | Warning |
|---|---|---|
| Water-table depth | global model maps [@fan2013; @verkaik2024]; continental machine learning, United States [@ma2026] | modelled; errors largest where access matters |
| Rooting depth and storage | root biogeography [@schenk2002; @fan2017]; storage from fluxes [@stocker2023] and gravity [@zhao2025] | disagreements are large |
| Dependent ecosystems | dryland map [@rohde2024a] | not independent of greenness |
| ET | GLEAM4, which includes plant access to groundwater [@miralles2025; @hulsman2023]; tower upscaling [@jung2019] | modelled access; weak interannual variation reported [@zhao2025et] |
| Soil moisture | CCI long record [@dorigo2017]; SMAP [@entekhabi2010] | dense vegetation, frozen ground |
| Storage | mascons [@watkins2015; @save2016]; groundwater product [@g3p2026] | footprint |
| Irrigation | global areas [@siebert2015] | change through time |

## 12.2 Strategy for global claims

1. Stratify by aridity, biome, depth class, rooting strategy and human use.
2. Publish a **validity mask**: where the method cannot work (dense forest for surface microwave, mountains, snow, regions below the gravity footprint, irrigated land if the claim is natural).
3. Report **detectability** (smallest subsidy distinguishable from zero) as a map.
4. Validate in at least one region per climate class before mapping it.
5. Prefer a global **test of a hypothesis** (for example the fade with drought length) over a global map of an unvalidated quantity.
