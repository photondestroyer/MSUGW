# Part 6. Observations: what each data set can and cannot say

## 6.1 The holdings in revision 2

| Data (as listed in revision 2) | What it measures | Assumes or hides | Reading |
|---|---|---|---|
| Landsat 30 m indices | reflectance: greenness, canopy and surface water | clouds; instrument changes over the record | @tucker1979; @badgley2017; @gao1996; @campsvalls2021; @roy2016 |
| OpenET 30 m monthly ET | thermal-driven fraction of reference ET, filled between overpasses | weather forcing; weaker outside cropland | @melton2022; @volk2024 |
| SSEBop 1 km ET | simplified energy balance | coarse; same family of inputs | @senay2013 |
| ECOSTRESS 70 m | surface temperature and ET at varied times of day | irregular sampling, from 2018 | @fisher2020 |
| OCO-2 and OCO-3 fluorescence | light re-emitted during photosynthesis | sparse soundings | @sun2017; @porcarcastell2021 |
| GOSIF | gridded fluorescence estimate | built using MODIS and weather: **not independent** | @li2019sif |
| SMAP vegetation optical depth | water in the canopy (and biomass) | 9 km; from 2015 | @konings2019; @momen2017 |
| SMAP level-4 root zone | model constrained by satellite brightness | a model estimate, 9 km | @reichle2019 |
| gridMET | daily weather on about 4 km cells | local storms missed | @abatzoglou2013 |
| GRACE mascons | change in all stored water | resolution of hundreds of kilometres | @watkins2015 |
| Wells | water level at a point | uneven in space, season and year | @haacker2016; @jasechko2024 |
| Water-table depth map | long-term mean modelled from wells, climate and terrain | errors of metres | @ma2026 |
| Soils, crops, terrain | soil water capacity, land cover, relative height | survey and classification error | @boryan2011; @nobre2011 |
| Dependent-ecosystem map | likelihood of groundwater dependence | derived from satellite signals | @rohde2024a |
| Flux towers | ET and carbon exchange, about a field | very few on the aquifer (Part 1.4) | @pastorello2020 |

## 6.2 Which data sets are independent of each other

Agreement between data built from the same inputs proves little. This audit is the compiler's; confirm each product's inputs in its documentation.

| Family (shared inputs) | Members | Can independently confirm |
|---|---|---|
| Landsat optical and thermal | indices, OpenET members, Landsat irrigation maps, part of the dependent-ecosystem map | nothing else in this family |
| MODIS and weather | SSEBop (MODIS), MODIS greenness, GOSIF | Landsat results only partly (shared weather) |
| Weather grids | gridMET in the rain-only model, drought indices, reference ET inside OpenET | none of these for rainfall error |
| Orbiting fluorescence | OCO-2, OCO-3, TROPOMI | yes, at coarse scale |
| Microwave | SMAP optical depth and surface moisture | yes, at 9 km |
| Gravity | GRACE and GRACE-FO | yes, at regional scale |
| Ground truth | wells, logger wells, towers, metered pumping, isotopes | yes, locally |

A text rule follows: **report a finding as confirmed only when it holds in two families that share no input.**

## 6.3 Soil moisture: making it primary without breaking the plan

Revision 2's rule R2 keeps exposure out of the expectation model. Satellite soil moisture is observed **after** irrigation and shallow groundwater have acted, so it must not be an input there, and it should not define drought events that are then compared between exposed and unexposed land. Use the rain-fed soil bucket for both. Satellite soil moisture can then carry four roles.

**Role 1: evidence of hidden supply.** Within one SMAP footprint, all 30 m pixels share the weather. During a dry-down regress each pixel's ET fraction on the footprint's surface moisture percentile $\tilde\theta$:

$$\frac{ET_p(t)}{ET_0(t)} = a_p + b_p\,\tilde\theta(t) + e_p(t)$$

Land that draws only on near-surface water loses ET as the footprint dries ($b_p > 0$). Land with a deeper supply keeps a high $a_p$ and a $b_p$ near zero. This needs no rain-only model. Limits: the satellite senses about the top 5 cm; a study of SMAP drying rates found them governed largely by surface conditions [@shellito2018] (search summary); irrigation inside the footprint raises $\tilde\theta$, so mask or model it.

**Role 2: a clock.** Surface drying marks when a dry spell begins and when evaporation turns water-limited; soil-moisture series have been used to identify that transition [@dong2022; @fu2024], and drying times analysed globally [@mccoll2017; @akbar2018].

**Role 3: a storage term.** The water-balance bound of v3 charges the root-zone capacity against ET minus rain. Observed surface drawdown can narrow the surface part of that term. It cannot see the whole root zone.

**Role 4: a check on irrigation states.** Irrigation raises satellite soil moisture where it is extensive; this has been detected with SMAP [@lawston2017] and examined for mapping irrigation [@brocca2018; @huang2025; @crow2025]. Use it to test the monthly states at 9 km.

**Records to extend.** Revision 2's table lists the root-zone product to May 2024. v3 plans to rebuild the SMAP files to 2026.

## 6.4 GRACE: the most important data set, used within its limits

**What it is.** Twin satellites measure changes in the distance between them, from which monthly changes in all stored water are derived [@tapley2004; @tapley2019; @landerer2020]. It sees soil water, snow, surface water and groundwater **together**.

$$\Delta GWS = \Delta TWS - \Delta SM - \Delta SWE - \Delta SW$$

**Resolution.** Revision 2's table gives about 0.5°. That is the spacing of the grid on which mascon solutions are delivered; the information behind it is much coarser, of the order of a few hundred kilometres [@watkins2015; @save2016; @vishwakarma2018]. The aquifer, about 455,000 km², holds only a handful of independent values. GRACE can contrast north with south. It cannot test a county, a management district or a landscape.

**Work on this aquifer.** Seasonal storage from GRACE compared with well levels [@strassberg2007; @strassberg2009]; processing choices tested here for small basins [@longuevergne2010]; comparison with about 23,000 wells over 14 US aquifers, with correlations of 0.52 to 0.95 [@rateb2020] (search summary); effects of climate and irrigation on US aquifer estimates [@scanlon2021]. Read cautions on overestimation and plausibility [@long2016; @getirana2025; @arifin2025; @arifin2026].

**Weaknesses of the way P2.7 forms groundwater storage.** Subtracting satellite soil moisture from total storage can start only in 2015, while the core period starts in 2008; the root-zone product describes about the top metre, while unsaturated zones here can be thick and slow [@mcmahon2006]. Use several soil-moisture estimates, including models that run over the whole period [@rodell2004; @munoz2021], report the spread, and compare with wells. GRACE has a gap between the two missions (about a year, 2017 to 2018), and the holdings end in September 2024: extend them.

**Three uses worth building.**

| Use | Question | How | Falsifies |
|---|---|---|---|
| G1 volume closure | are Paper 1's consumption volumes physically possible? | regional $U \approx N - \Delta S/\Delta t$, with *N* from recharge and flow estimates | summed excess far larger or smaller than storage change allows |
| G2 ET audit | does OpenET vary between years as water balance requires? | compare annual ET anomalies with $P - Q - \Delta TWS$ [@rodell2004b; @zhao2025et] | damped or biased drought-year ET |
| G3 regional experiment | did the north buffer 2012 and 2022 at less storage cost than the south? | storage drawdown per unit rain deficit beside ET persistence, north, centre, south | no contrast, or one explained by climate |

**A trap.** Statistically sharpened (downscaled) GRACE products learn fine patterns from predictors such as ET and vegetation [@miro2018; @seyoum2019]. Using one to explain ET or vegetation would be circular. Keep gravity at its own scale.
