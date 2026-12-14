# Part 5. Satellite observables and what they silently assume

Algorithms for ET and soil moisture are explained in Parts 4 and 5 of the companion recharge report. Here the question is different: **does the product already assume an answer about water access?**

## 5.1 The circularity audit

| Observable | Examples | What is really observed | Hidden assumption | Risk for buffering studies |
|---|---|---|---|---|
| Thermal ET | ALEXI, SSEBop, METRIC [@anderson2007; @allen2007] | surface temperature | calibration and weather | **lowest**: stress shows without knowing the source |
| Vegetation-index ET | MOD16, PT-JPL, PML [@mu2011; @fisher2008; @zhang2019] | greenness plus weather | stress inferred from humidity, greenness or modelled water | buffer enters only through greenness |
| Water-balance ET model | GLEAM [@miralles2025] | model with satellite forcing | the stores it can draw on | **version 4 includes a groundwater store that plants may draw on**, building on @hulsman2023; its groundwater-sourced flux is modelled, so testing buffering against it assumes the answer. Earlier versions omit it |
| Tower upscaling | FLUXCOM [@jung2019] | machine-learned relation | predictors carry the signal | access poorly represented where towers are few |
| Model ensembles | OpenET [@melton2022; @volk2024] | mixture of the above | mixture | members can disagree under stress; year-to-year variation may be too weak (see below) |
| Surface soil moisture | SMAP, SMOS, CCI [@entekhabi2010; @kerr2010; @dorigo2017] | microwave emission or backscatter | retrieval model | independent of access, but shallow and coarse |
| Root-zone soil moisture | SMAP Level 4 [@reichle2019] | assimilating model | model soil and water-table physics | **not an observation**; assimilating only anomalies, it excludes irrigation signals that Level 3 observes [@huang2025] |
| Total water storage | GRACE [@tapley2019; @landerer2020] | gravity | processing choices | coarse, but independent of all vegetation data |
| Groundwater storage | GRACE minus models | residual | subtracted model stores [@getirana2025] | inherits model errors |
| Fluorescence | GOSAT, OCO, TROPOMI [@frankenberg2011; @guanter2014; @kohler2018] | emission linked to photosynthesis | retrieval | independent, but noisy and short |
| Reconstructed fluorescence | GOSIF [@li2019sif] | greenness plus weather | the reconstruction | **not independent** of greenness |
| Vegetation optical depth | SMAP, VODCA [@konings2017; @moesinger2020] | microwave attenuation | retrieval; biomass mixes with water | useful for canopy water [@konings2021] |
| Greenness | NDVI, EVI, kNDVI [@campsvalls2021] | reflectance | none about water | saturates, lags stress |
| Water-table depth maps | global and continental [@fan2013; @verkaik2024; @ma2026] | model or machine learning | climate and terrain predict depth | exposure may be a restatement of climate |
| Dependent-ecosystem maps | global drylands [@rohde2024a] | classifier | greenness, leaf water, open water, **ET relative to rain and land-surface temperature** [@rohde2024brief] | **testing greenness, canopy water, ET or temperature persistence against this map is circular** |

> **Check year-to-year variation before using it.** Tested against basin water balances built from rain, streamflow and gravity in nine western United States basins, with in situ observations, two widely used products (OpenET and GLEAM) were reported to capture interannual ET variability insufficiently [@zhao2025et]. Buffering studies live on exactly that variability: a product that damps dry-year losses can create or hide a buffer.

> **Which variable carries the water signal?** For mapping irrigated area at 36 km across the United States, the signal in thermal-infrared ET was stronger and easier to interpret than in microwave surface soil moisture, although the two had similar spatial precision [@crow2025]. For an ET-and-soil-moisture design, expect ET to carry most of the access signal and soil moisture to supply timing and forcing. The compiler's caution: differencing observed and modelled soil moisture can reflect model structure as well as unmodelled water, so it is not a groundwater sensor on its own.

## 5.2 Rules that follow

0. Test each ET product's year-to-year signal against a water balance or towers in your region.
1. Build the *exposure* (access) from data that do not include the *outcome*.
2. Count two sensors as independent only if they share no inputs. ET, reconstructed fluorescence and root-zone moisture often share weather and leaf area.
3. Report every result for at least one thermal ET product and one product of a different family.
4. Prefer observations (surface moisture, temperature, gravity, wells) over model outputs when testing a claim about subsurface water.

## 5.3 Resolution and support

| Data | Support | Revisit |
|---|---|---|
| Landsat-based ET | 30 m to 100 m | 8 to 16 days, clouds permitting |
| ECOSTRESS [@fisher2020] | about 70 m | irregular, varying hour |
| MODIS-class ET | 500 m to 1 km | 8-day composites |
| SMAP | tens of km | 2 to 3 days |
| GRACE | about 300 km [@vishwakarma2018] | monthly |
| Wells | point | hourly to yearly |

**The central mismatch:** access varies over tens of metres (valley floors, riparian strips); soil moisture over tens of kilometres; gravity over hundreds. A design must say which signal is resolved at which scale.

## 5.4 Drought indices

Use indices to *define events*, not as explanatory proof: precipitation-evapotranspiration index [@vicente2010], thermal evaporative stress index [@anderson2011], storage-based deficits [@thomas2014; @houborg2012], standardised groundwater index [@bloomfield2013]. Rapid-onset droughts need short windows [@otkin2018]. Vegetation responds at different time scales in different biomes [@vicente2013].
