# Part 13. State of the art (as found, November 2026)

An asterisk marks a source read directly, at least its abstract and the passages quoted (open web pages or copies in your project folders); the others rest on search summaries or general knowledge. This list is not exhaustive.

| Theme | Current position | Work | Still open |
|---|---|---|---|
| Where dependent ecosystems are\* | first global dryland map from satellite greenness, water, ET and temperature signals | @rohde2024a; @rohde2024brief | volume of water used; evidence independent of those signals |
| Ecological thresholds\* | standardised groundwater thresholds from 38 years of Landsat in California | @rohde2024b | transfer elsewhere; causal depth effect |
| Rooting-zone storage | global estimates from fluxes, and larger ones from gravity\* | @stocker2023; @zhao2025 | splitting soil, rock and groundwater |
| Groundwater in global ET | plant access added to a satellite evaporation model | @hulsman2023 | validation where access is known |
| Water-stress thresholds\* | global critical soil moisture from L-band dry-downs | @fu2024 | not linked to depth to water |
| Drought water access from ET | demand tracking, California preprint\* | @zhang2026 | attributing the source |
| Duration of buffering | model: groundwater effect fades beyond about 2 years\* | @mu2021 | test against observations |
| Depth to water | 30 m machine-learned map, United States | @ma2026 | circular as an exposure inside climate strata |
| Storage monitoring | gravity-based groundwater product; joint soil-moisture and gravity assimilation | @g3p2026; @ghaneei2026 | model dependence [@getirana2025] |
| Pumped buffering\* | depletion reduces the ability to hold yields and area; losses rise non-linearly | @mieno2023 | other regions; area versus depth |
| Causal machine learning | groundwater reported as a strong control on the spatial pattern of forest photosynthesis, United States | @giardina2026 | observation-based depth; drought-time behaviour |
| ET reliability for drought | OpenET and GLEAM reported to capture too little year-to-year variation, tested with gravity and in situ data | @zhao2025et | other regions; irrigated land; thermal members singly |
| Multi-year drought | impacts compared across regions; depth proposed as an explanation | @ruijsch2025 | test the depth explanation directly |
| Drought propagation\* | longer, weaker droughts in groundwater; more lengthening where deeper (3,200+ wells) | @lenthall2026 | the same for ecosystem function |
| Recovery of aquifers\* | compiled cases of recovery after interventions | @jasechko2026 | whether ecosystems recovered too |

**One-line summary.** The field can map *where* extra water access probably exists and estimate *total* storage use. It cannot yet state, with validated uncertainty, **how much drought-period function groundwater supplies, for how long, and when it fails.** That sentence is a candidate opening for your paper, once you have searched properly for work that already answers it.

Limitations the directly read sources state or that follow from them: gravity-based storage is a coarse lower bound and trend removal may remove natural variability [@zhao2025]; the fade result comes from one model with weakly constrained water tables and roots [@mu2021]; a satellite null result may reflect coarse ET and modelled depth [@oconnor2019].

# Part 14. What your pilot and plans teach

Numbers in this part are from your own pilot summary document, not from the literature.

## 14.1 Lessons from the aquifer-thickness pilot

| What was found | What it means | Design response |
|---|---|---|
| Pooled contrast −3.5 mm (−6.0 to −0.9) of July–August ET, 20 m against 70 m per 200 mm of deficit; no sample excludes zero alone | a small effect, visible only pooled | compute the minimum detectable effect first; seek stronger contrasts |
| Rainfed placebo about as negative as the main effect in Nebraska (−6.3) and Texas (−16.9); near zero in Kansas (−0.7) | differences between places are not excluded outside Kansas | within-place and within-footprint comparisons |
| The effect does not grow across years with drought, and sits in July–August | either not the dose response a buffer predicts, **or** the ET product damps year-to-year variation [@zhao2025et] | **cheap first test:** compare OpenET's year-to-year signal with a water balance, towers or its thermal members in the pilot counties; then event-based timing tests (ideas 1 and 5) |
| Thickness strongly predicts the irrigated share of cropland | the buffer may act on **area** more than on water per field | decompose both margins (idea 7) |
| Thickness error of about 9 to 14 m; no correction possible in Texas | exposure error limits power | repeated or independent exposure measures |
| The soil-moisture version of the contrast changes sign between samples | conclusions depend on how drought is measured | the pilot's code uses observed SMAP Level 3 over reference footprints (a sound choice, away from irrigation); compare the number and spread of those footprints between samples, and report several drought measures |
| The pilot follows a fixed set of fields | adjustment elsewhere is invisible | independent support: in California, ET on active fields tracked demand while fallowing rose [@zhang2026] (preprint) |

**The most important distinction.** The pilot measures pathway C: pumping supply controlled by saturated thickness, on irrigated fields. "Groundwater buffering of ecosystems" is mainly pathways A and B: **depth to water and hydraulic connection, on natural vegetation.** The pilot's methods transfer; its result does not.

## 14.2 Points to settle in the research plan

| Plan element | Issue | Option |
|---|---|---|
| Residual uses root-zone moisture and plant type as predictors | both can be consequences of access (Part 2.4) | weather-only expectation trained on no-access land; report total effect |
| "Strong" buffering needs ET, fluorescence and canopy water together | shared inputs reduce independence | independence audit (idea 3) |
| Volume plausibility rule | currently qualitative | gravity-constrained ledger (idea 2) |
| Reversibility only where storage rebounds | correct and demanding | add regions with a large rebound after a long drought |
| Satellite soil moisture used mainly through vegetation optical depth in version 3 | the dry-down record is unused | stress-onset timing (idea 1) |
| No test of whether methods recover a known buffer | truth is unobservable | synthetic benchmark (idea 4) |
