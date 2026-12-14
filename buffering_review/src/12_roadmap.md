# Part 17. Study roadmap, researchers and journals

## 17.1 Sixteen weeks to mastery (part-time)

| Weeks | Topic | Read first | You have mastered it when you can ... |
|---|---|---|---|
| 1 | Definitions and estimands | @crausbay2017; @hodgson2015; @holland1986 | write your estimand in one equation and name what would disprove it |
| 2 | Causal diagrams | @cinelli2022; @rosenbaum1984 | draw your diagram and list forbidden controls |
| 3 | Plant water use | @seneviratne2010; @fan2017; @evaristo2017 | explain three ways access changes an ET–moisture curve |
| 4 | Groundwater and ET | @shah2007; @loheide2005; @orellana2012 | compute groundwater ET from a logger record with uncertainty |
| 5 | ET from space | @anderson2007; @volk2024; @hain2015 | show where two product families disagree in a drought and why |
| 6 | Soil-moisture dynamics | @mccoll2017; @akbar2018; @fu2024 | fit dry-downs and estimate a stress threshold |
| 7–8 | Gravity | @wahr1998; @vishwakarma2018; @zhao2025 | build a basin drought ledger with errors |
| 9 | Deficits and rooting storage | @wangerlandsson2016; @mccormick2021; @stocker2023 | separate soil, rock and groundwater explanations |
| 10 | Dependent ecosystems | @eamus2015; @rohde2024a; @rohde2024b | criticise a dependent-ecosystem map |
| 11 | Panel and matching methods | @dell2014; @stuart2010; @lipsitch2010 | run a placebo and read it correctly |
| 12 | Survival analysis | @kaplanmeier1958; @cox1972; @royston2013 | estimate delay with censored dry spells |
| 13 | Thresholds and recovery | @muggeo2003; @smith2023; @peterson2021 | test a break against a smooth curve |
| 14 | Spatial validation | @roberts2017; @ploton2020; @meyer2021 | show how random validation misleads |
| 15 | Process models | @maxwell2016; @mu2021 | run a groundwater on/off experiment |
| 16 | Frontier | Part 13 | defend one idea against its closest prior work |

**Skills:** Python geospatial stack, Google Earth Engine, mixed and survival models, Bayesian modelling, a simple soil–aquifer simulator, reproducible workflows.

## 17.2 Researchers to follow

Names come from the works cited here or are established in the area. **Affiliations are from general knowledge and may be out of date; check them.**

| Theme | Researchers (usual affiliation) |
|---|---|
| Dependent ecosystems and thresholds | Melissa Rohde; Michael Singer (Cardiff); John Stella (SUNY ESF); Tanya Doody (CSIRO); Derek Eamus (Australia) |
| Groundwater in land and Earth systems | Ying Fan (Rutgers); Gonzalo Miguez-Macho (Santiago de Compostela); Laura Condon (Arizona); Reed Maxwell (Princeton); Sujan Koirala (Max Planck Jena) |
| Rooting zone and deep water | Daniella Rempe (UT Austin); David Dralle (US Forest Service); Erica McCormick; Benjamin Stocker (Bern); Lan Wang-Erlandsson (Stockholm) |
| Plants from microwave and fluorescence | Alexandra Konings (Stanford); Andrew Feldman (NASA GSFC); Pierre Gentine (Columbia); William Anderegg (Utah) |
| Evapotranspiration | Martha Anderson (USDA); Christopher Hain (NASA); Diego Miralles (Ghent); Forrest Melton (NASA Ames) |
| Tropical forests and water tables | Flávia Costa (INPA); Scott Stark (Michigan State) |
| Source water | Jeffrey McDonnell (Saskatchewan); Jaivime Evaristo (Utrecht) |
| Drought science | Anne Van Loon (VU Amsterdam); Sonia Seneviratne (ETH Zurich) |
| Groundwater, irrigation and agriculture | Nicholas Brozović (Nebraska); Timothy Foster (Manchester); Samuel Zipper (Kansas Geological Survey); Jillian Deines; David Lobell (Stanford); Meha Jain (Michigan) |
| Gravimetry | Matthew Rodell (NASA GSFC); James Famiglietti (Arizona State); Vincent Humphrey; Andreas Güntner (GFZ) |
| Resilience from space | Niklas Boers and Taylor Smith (Potsdam); Giovanni Forzieri (Florence) |
| Riparian fluxes | Russell Scott (USDA ARS Tucson) |

## 17.3 Journals

*Water Resources Research*, *Hydrology and Earth System Sciences*, *Global Change Biology*, *Remote Sensing of Environment*, *Agricultural and Forest Meteorology*, *Geophysical Research Letters*; for results that change conclusions broadly, *Nature Water*, *Nature Geoscience*, *Nature Ecology and Evolution* or *Science*.

# Part 18. Key papers and the idea to take from each

"Idea" is a pointer, not a summary. Read a paper before citing it.

| Paper | Idea to take |
|---|---|
| @eamus2006 | classify dependence before measuring it |
| @orellana2012 | how vegetation and groundwater interactions are monitored and modelled |
| @lloret2011 | resistance, recovery and resilience can be computed |
| @cinelli2022 | adding a control variable can create bias |
| @fan2017 | hydrology shapes rooting depth |
| @evaristo2017 | groundwater use by plants is measurable and widespread |
| @miguezmacho2021 | plant water has an origin in time as well as depth |
| @mccormick2021 | extra water is not always groundwater |
| @wangerlandsson2016 | satellite ET reveals how much storage vegetation uses |
| @zhao2025 | gravity implies larger rooting stores |
| @hain2015 | model-minus-thermal ET exposes missing water sources |
| @koirala2017 | the sign of the groundwater–productivity link varies with climate |
| @rohde2024a | where dryland dependent ecosystems probably are |
| @rohde2024b | thresholds can be standardised across sites |
| @mu2021 | the buffer may fade as drought lengthens |
| @oconnor2019 | a careful null result and why it might arise |
| @hornbeck2014 | access changes behaviour and can erode its own protection |
| @mieno2023 | depletion raises drought losses non-linearly |
| @peterson2021 | systems may not recover when weather does |
| @smith2023 | sensor merging can fake resilience trends |
| @ploton2020 | maps can look skilful and fail spatially |
| @getirana2025 | what is wrong with simple groundwater subtraction |
| @zhao2025et | test ET products' year-to-year signal before trusting it |
| @fu2024 | critical soil moisture can be mapped from dry-downs |
| @zhang2026 | the same ET response can hide different water sources and fallowing |
| @cuthbert2023 | renewability describes the use, not the aquifer |
| @lenthall2026 | groundwater lengthens and weakens drought |
| @carroll2025 | a stronger buffer can mean a slower recovery |
| @jasechko2026 | managed recoveries are natural experiments |

## Concepts to master before writing

- **Water:** four pathways; depth against thickness; capture; root-zone storage; rock water; capillary rise; memory and renewability.
- **Plants:** energy against water limitation; critical moisture; rooting strategy; isohydry; legacy effects.
- **Observations:** footprint against grid; retrieval against model; input dependence between products; clear-sky bias.
- **Gravity:** mascons; leakage; baselines; gaps; what subtraction assumes.
- **Statistics:** counterfactuals; confounders against mediators; placebos; censoring; errors in exposure; spatial autocorrelation; minimum detectable effect.
- **Practice:** a falsifiable question; a baseline to beat; preregistration; reporting what failed.
