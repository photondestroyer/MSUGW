# Part 13. Pilot implementation in a region of interest

**The region is your decision.** The options below use the High Plains, where your group already works with OpenET, SMAP, gridded weather and well data; check their spatial extent, years and **month coverage** first, since recharge needs all twelve months.

## 13.1 Options

| | A. Nebraska Sand Hills | B. Northern High Plains | C. Kansas High Plains |
|---|---|---|---|
| Recharge signal | relatively large and diffuse | mixed | small |
| Human influence | little irrigation, little runoff | heavy irrigation in parts | heavy pumping with reported records |
| GRACE usable alone | doubtful (area near or below footprint) | yes, as one region | marginal |
| Independent evidence | ET-based maps [@szilagyi2011; @szilagyi2013]; tower water balance [@billesbach2012]; soil-water modelling of grassland-to-forest effects [@adane2018]; lag times [@rossman2014] | wells; pumping partly known | water-right pumping reports [@zipper2024] |
| Best for | testing M1 to M4 cleanly | adding storage constraint | testing M5 |

**Recommendation (compiler's):** a **nested design**: develop and validate the fine-scale methods in the Sand Hills, apply the GRACE constraint over the northern High Plains, and keep a Kansas area as an untouched test of the pumping term. Published Sand Hills estimates differ greatly with method, period and land cover, which makes the region a demanding test.

## 13.2 Work packages

| Step | Task | Output | Gate to continue |
|---|---|---|---|
| 0 | Write the question, recharge type, baseline, validation sites and pass thresholds; date it | analysis plan | plan fixed before looking at validation data |
| 1 | Assemble monthly P (2 or more), ET (2 or more), SMAP, soils, GRACE (3 mascons), wells | data inventory with gaps | coverage complete |
| 2 | Evaluate inputs locally (towers, soil-moisture stations, gauges) | bias and error table | errors quantified |
| 3 | M1: multi-year P − ET ensemble | recharge map with intervals | share of area distinguishable from zero reported |
| 4 | M2 and M3: daily soil water balance and drainage inversion | monthly potential recharge | beats climatology and M1 at test sites |
| 5 | WTF at wells with a range of specific yield | independent actual recharge | enough usable wells |
| 6 | M4 and M5 at coarse scale; reconcile | constrained regional recharge | budget closes within stated uncertainty |
| 7 | Spatial and temporal holdout; sensitivity; negative results | validation report | thresholds from step 0 judged as written |
| 8 | Transfer test to a second climate | evidence for wider claims | only then discuss global scaling |

**Decisions to settle in step 0 (yours):** the primary method; which recharge type is the target; the error that counts as success; which sites are withheld.

## 13.3 Practical traps

- GRACE over a small box returns mostly its neighbours' signal.
- SMAP's surface layer is not the drainage depth.
- Growing-season ET misses winter and spring, when much recharge may occur.
- Specific yield alone can move well-based recharge severalfold.
- Irrigated pixels break the rain-only water balance.

# Part 14. Study roadmap to mastery

About 16 weeks part-time. Do the exercise before moving on.

| Weeks | Topic | Read first | Exercise: you have mastered it when ... |
|---|---|---|---|
| 1 | Definitions and balances | @devries2002; @bredehoeft2002 | you can explain why GRACE alone cannot give recharge |
| 2–3 | Ground methods | @scanlon2002; @healy2010; @healycook2002; @wood1999 | you compute WTF and chloride recharge for a real site with intervals |
| 4 | Unsaturated flow | @richards1931; @vangenuchten1980 | you simulate drainage for two soils and explain the difference |
| 5–6 | Satellite ET | @allen1998; @bastiaanssen1998; @fisher2017; @volk2024 | you report bias of two ET products at a tower |
| 7 | Satellite soil moisture | @entekhabi2010; @gruber2020; @mccoll2017 | you run a triple collocation and state its assumptions |
| 8–9 | GRACE | @wahr1998; @landerer2012; @vishwakarma2018; @alley2015 | you derive a groundwater anomaly from three solutions with an error budget |
| 10–11 | Recharge methods | @sadeghi2019; @dari2025; @henry2011; @szilagyi2013 | you apply two method families to one region and explain disagreement |
| 12 | Assimilation | @reichle2008; @li2019 | you code a one-variable Kalman update and check budget closure |
| 13 | Machine learning | @shen2023; @roberts2017 | you show how random and spatial-block validation differ |
| 14 | Validation | @klemes1986; @gupta2009; @pan2012 | you write a preregistered validation plan |
| 15 | Global context | @moeck2020; @berghuijs2022; @gnann2023 | you state where your method is invalid worldwide |
| 16 | Frontier | Part 11 papers | you can defend one research idea against its closest prior work |

**Skills to build alongside:** Python geospatial stack (xarray, rasterio, geopandas), Google Earth Engine, HYDRUS or a simple Richards solver, Pastas [@collenteur2019], uncertainty and spatial statistics, reproducible workflows.

## 14.1 Researchers and groups to follow

Names are taken from the papers cited here or are long-established figures in the area. **Affiliations are from general knowledge and may be out of date; check them.**

| Theme | Researchers (usual affiliation) |
|---|---|
| Recharge science | Bridget Scanlon (UT Austin); Richard Healy (USGS); Russell Crosbie (CSIRO) |
| Global recharge and groundwater | Wouter Berghuijs (VU Amsterdam); Christian Moeck (Eawag); Mark Cuthbert (Cardiff); Scott Jasechko (UC Santa Barbara); Tom Gleeson (Victoria); Richard Taylor (UCL); Alan MacDonald (BGS) |
| Gravimetry | Matthew Rodell (NASA GSFC); James Famiglietti (Arizona State); Felix Landerer and David Wiese (JPL); Himanshu Save (UT Austin CSR); Di Long (Tsinghua) |
| Soil moisture | Dara Entekhabi (MIT); Wouter Dorigo (TU Wien); Luca Brocca and Jacopo Dari (Italy); Rolf Reichle (NASA GSFC); Morteza Sadeghi |
| Evapotranspiration | Martha Anderson (USDA); Forrest Melton (NASA Ames / CSUMB); Joshua Fisher (Chapman); Diego Miralles (Ghent) |
| Irrigation and pumping | Samuel Zipper (Kansas Geological Survey); Sayantan Majumdar and Justin Huntington (Desert Research Institute); Timothy Foster (Manchester) |
| Modelling and ML | Petra Döll (Frankfurt); Robert Reinecke (Mainz); Marc Bierkens and Inge de Graaf (Netherlands); Chaopeng Shen (Penn State) |
| High Plains recharge | Jozsef Szilagyi; Vitaly Zlotnik (Nebraska) |

## 14.2 Journals to target

*Water Resources Research*, *Hydrology and Earth System Sciences*, *Remote Sensing of Environment*, *Journal of Hydrology*, *Geophysical Research Letters*; for broad, conclusion-changing results, *Nature Water*, *Nature Geoscience* or *Nature Climate Change*.
