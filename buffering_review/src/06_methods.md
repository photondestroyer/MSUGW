# Part 6. Methods for detecting and measuring the buffer

Nine families. Each answers a different estimand (Part 2.2) and fails differently.

| | Method | Estimand | Primary data | Assumption that must hold |
|---|---|---|---|---|
| B1 | Dry-period persistence mapping | presence of access | greenness, ET | persistence reflects the water source |
| B2 | No-access expectation (residual) | E1 | ET, weather | reference land stands in for the removed access |
| B3 | Water-deficit ledger | E1 lower bound | ET, rain, soil moisture | soil storage is known |
| B4 | Dry-down dynamics | E3 | soil moisture, ET, temperature | surface signals reflect total supply |
| B5 | Drought-sensitivity contrast | E2 | ET panel, access variable | nothing else changes sensitivity with access |
| B6 | Resistance and recovery | E4 | long records | consistent sensors and composition |
| B7 | Natural experiments | E1, E2 causal | wells, ET, events | the water-table change has no other route to function |
| B8 | Model counterfactual | E1 | process model | model physics and parameters |
| B9 | Source tracing on the ground | source share | isotopes, sap flow, water levels | sample represents the area |

## B1. Persistence mapping

Find vegetation that stays green or keeps evaporating when rain and surroundings suggest it should not. Used to map dependent ecosystems in California [@howard2010], Australia [@barron2014; @doody2017] and globally in drylands [@rohde2024a], and to separate climate from management effects in long Landsat records [@huntington2016]. **Limit:** it says *where* water is available, not *how much* nor *from which source*.

## B2. No-access expectation

$$\hat B_{it} = F_{it} - f_{ref}(X_{it}, \text{site})$$

where $f_{ref}$ is learned **only** on land judged to have no access (your version 3 plan). A physical relative compares thermal ET with a model that has no groundwater: $\Delta = ET_{thermal} - ET_{model}$, which reveals moisture sources and sinks the model neglects, including shallow groundwater and irrigation [@hain2015].

**Traps:** extrapolating a learned model outside its training conditions [@meyer2021]; optimistic skill from spatially random validation [@ploton2020]; conditioning on mediators (Part 2.4).

## B3. Water-deficit ledger

Accumulate $ET - P$ through dry periods; the largest deficit bounds the water the vegetation drew from storage [@gao2014; @wangerlandsson2016]. Snow must be accounted for [@dralle2021]. Compared with soil capacity, deficits reveal bedrock water use [@mccormick2021] and global rooting-zone storage [@stocker2023]. Gravity gives a second, flux-independent route [@zhao2025] (Part 7). **For groundwater** add the depth condition: a deficit beyond soil capacity *and* a water table within reach.

## B4. Dry-down dynamics

Follow each dry spell from the last effective rain. Define stress onset, for example

$$T_{stress} = \min\{t : EF(t) < \kappa\, EF_0\}$$

with $EF_0$ the wet-state evaporative fraction and κ fixed in advance. Access should delay or remove onset, flatten the $EF$–$\theta$ relation and lower the apparent threshold [@feldman2018; @fu2024; @akbar2018]. At a semi-arid riparian site with groundwater supplied by river exchange, latent heat flux was sustained longer than at an upland site, although monthly flux showed no simple relation to water-table depth [@missik2021].

## B5. Drought-sensitivity contrast

The E2 panel regression of Part 2.2. A related device is **demand tracking**, the slope of actual-ET anomalies against reference-ET anomalies:

$$k = \frac{\text{cov}(ET_a', ET_o')}{\text{var}(ET_o')}$$

Positive tracking during drought means supply still meets rising demand. A California preprint (not peer reviewed), covering 2008 to 2024, found that forests and croplands kept positive tracking under severe drought while grasslands and shrublands were weak or negative; forest responses were consistent with access to subsurface storage, cropland responses with managed water. Tracking on **active** fields stayed positive while more cropland was fallowed, and late-period tracking was lower at 54.9% of grid cells, with larger declines where more groundwater storage was lost [@zhang2026]. Your drought project computes a related quantity, so read this preprint closely.

## B6. Resistance, recovery and resilience indicators

Lloret-type ratios [@lloret2011] compare access classes across drought events. Autocorrelation-based "resilience" from satellites is widely used [@verbesselt2016; @forzieri2022; @smith2022], but merging instruments can create artificial changes in these indicators [@smith2023].

## B7. Natural experiments

Water tables move for reasons unrelated to this year's weather: water export and pumping in Owens Valley, California [@elmore2006]; decline along the San Pedro River, Arizona [@stromberg1996]; floodplain decline with non-linear canopy response [@kath2014]; statewide standardised thresholds in California [@rohde2024b]; and pumping restrictions in Kansas [@deines2019] (used in your version 3 plan). Synthetic-control estimators build the missing counterfactual from untreated places [@abadie2010].

## B8. Model counterfactual

Run the same model with and without groundwater. A study of south-east Australia found that groundwater added about 110 mm per year of ET where the water table was shallower than 5 m and about 22 mm per year at 5 to 10 m, cooled canopies by up to 5 °C in individual heatwaves, and that its effect faded in droughts longer than about two years [@mu2021]. These are **model results**, with water tables and roots poorly constrained. See also @maxwell2016, @hulsman2023 and differentiable hybrids [@shen2023].

## B9. Ground source tracing

Isotope mixing [@evaristo2017], sap flow [@poyatos2021] and water-table sawtooth analysis [@loheide2005]. These are your validation anchors, not your mapping tool.

# Part 7. What GRACE can do for buffering

## 7.1 Three jobs, one limit

GRACE measures total water storage change over regions of hundreds of kilometres [@tapley2019; @landerer2020; @vishwakarma2018]. It can (1) say how much stored water a region used in a drought, (2) track whether the store is running down or refilling, and (3) check ET products independently. It **cannot** see a riparian strip, a field or an aquifer layer by itself.

## 7.2 The ledger that does not need an ET product

Over a basin and a window,

$$ET = P - Q - \frac{\Delta TWS}{\Delta t}$$

The approach has long been used to estimate basin ET [@rodell2004b]. In a rainless window with little runoff, $-\Delta TWS \approx \int ET\,dt$: gravity measures how much storage paid for that ET. Comparing it with satellite ET during droughts tests exactly the conditions in which products are weakest. A recent study did this across western United States basins and reported that OpenET and GLEAM capture too little of the year-to-year variation [@zhao2025et].

## 7.3 Partitioning the drawdown

$$\Delta TWS = \Delta S_{surface} + \Delta S_{soil} + \Delta S_{deep} + \Delta S_{gw} + \Delta S_{snow}$$

Only the left side is observed. Separating terms needs models or other data; using model soil moisture to isolate groundwater has been criticised because deep model layers behave like shallow groundwater [@getirana2025]. For ecosystem buffering this matters less than it seems: **"storage below the surface layer" is itself a useful quantity** if you name it honestly.

## 7.4 Root-zone storage seen from orbit

The largest multi-year drawdown in the 2002–2022 gravity record, after removing trends attributed to pumping, gave a median rooting-zone storage capacity of 221 mm (interquartile range 129 to 389 mm), larger than flux- and rooting-depth-based estimates and exceeding what 2 m of soil holds on nearly half of vegetated land [@zhao2025]. Two lessons: ecosystems draw on deep stores, and **the trend that was removed is the groundwater signal a buffering study wants**.

## 7.5 Drought and slow-state indicators

Storage-deficit drought measures [@thomas2014; @houborg2012] and assimilated groundwater indicators [@li2019] describe the *state of the buffer*. For large aquifers, a gravity-based groundwater drought index has been turned into reliability, resilience and vulnerability measures [@thomas2017]. Interannual changes in land water storage also track the global carbon sink [@humphrey2018]. A recent global gravity-based groundwater product is available [@g3p2026].

## 7.6 Rules for using gravity in this research

1. State the footprint and never print gravity results on a fine grid.
2. Use at least three mascon solutions [@watkins2015; @save2016; @loomis2019] and carry their spread.
3. Handle the 2017–2018 gap explicitly; reconstructed months are model output [@humphrey2019].
4. Where pumping is large, GRACE mostly sees pumping; test natural-ecosystem claims where it is small, or account for it.
5. Future constellations promise finer detail but their data do not yet exist [@gerdener2026].
