# Part 4. Evapotranspiration from satellites

ET is usually the largest loss term after precipitation, so recharge from a water balance lives or dies with it. **No satellite measures ET.** Every product is a model driven by satellite and weather data.

## 4.1 The energy balance

$$R_n - G = H + \lambda E$$

Net radiation *R~n~* minus ground heat flux *G* is split into sensible heat *H* and latent heat *λE* (ET in energy units). Roughly 28 W m⁻² sustained for a day equals 1 mm of evaporation per day.

Classical physical basis: the Penman combination equation [@penman1948], later extended by Monteith with surface resistance (Penman–Monteith; used in the FAO-56 reference ET [@allen1998]), and the simpler Priestley–Taylor form [@priestley1972].

## 4.2 Families of algorithms

| Family | How it works | Examples | Typical weakness |
|---|---|---|---|
| Thermal surface energy balance (residual) | surface temperature gives *H*; ET is the remainder | SEBAL [@bastiaanssen1998], SEBS [@su2002], METRIC [@allen2007] | needs clear skies; calibration choices; all errors land in ET |
| Two-source thermal, time-change | separates soil and canopy using morning temperature rise | ALEXI/DisALEXI [@anderson2007] | needs geostationary data and sharpening |
| Penman–Monteith with vegetation indices | canopy resistance from leaf area and humidity | MOD16 [@mu2011], PML [@zhang2019] | weak response to soil-water stress |
| Priestley–Taylor with constraints | potential rate scaled down by stress factors | PT-JPL [@fisher2008], GLEAM [@martens2017; @miralles2025] | stress functions are empirical |
| Flux-tower upscaling | machine learning from eddy-covariance towers | FLUXCOM [@jung2019] | limited where towers are scarce; weak on irrigation |
| Ensemble of field-scale models | several models on Landsat, 30 m | OpenET [@melton2022; @volk2024] | western United States focus; monthly gaps filled by interpolation |

Thermal methods see **actual water stress and irrigation** because the surface warms when water is short. Methods driven mainly by weather and greenness can miss irrigation and groundwater-fed evaporation, which matters a great deal for recharge.

## 4.3 Accuracy and validation of ET

The reference is eddy covariance, for example FLUXNET2015 [@pastorello2020]. Towers have their own problem: measured energy often does not close, so "truth" carries error. The OpenET intercomparison against ground stations [@volk2024] is a model for how to report ET accuracy: by land cover, by time step, with bias and error together.

**What matters for recharge is bias, not correlation.** A 10% bias in annual ET can exceed the whole recharge signal in a dryland (Part 1.4). Always report the long-term bias of *P − ET* against streamflow or recharge data. Community needs for better ET are set out by @fisher2017, and the high-resolution thermal mission ECOSTRESS is described by @fisher2020.

# Part 5. Soil moisture from satellites

## 5.1 What the sensor sees

Passive microwave radiometers measure natural emission from the soil, which depends strongly on water content. At L-band (about 1.4 GHz) the signal comes from roughly the top **5 cm** and passes through moderate vegetation. Dense forest, frozen ground, snow, open water, steep terrain and radio interference degrade it.

| Product | Notes |
|---|---|
| SMOS (ESA, 2009–) | first dedicated L-band mission [@kerr2010] |
| SMAP (NASA, 2015–) | L-band radiometer, about 36 km native footprint (finer posted grids are interpolations or enhancements) [@entekhabi2010; @chan2016]; its radar stopped working in 2015 |
| ASCAT and scatterometers | active C-band; relative saturation; root-zone proxy by exponential filter [@wagner1999] |
| Sentinel-1 | about 1 km radar retrievals; noisy over vegetation |
| ESA CCI (1978–) | merged long record [@dorigo2017] |
| SMAP Level-4 | model assimilating SMAP; gives root-zone moisture [@reichle2019] |
| In situ | International Soil Moisture Network [@dorigo2021] |

## 5.2 From surface to root zone

Recharge depends on water *below* the roots; satellites see the skin. Three bridges exist: an exponential filter that smooths surface moisture over a time scale T [@wagner1999]; a land-surface model with data assimilation [@reichle2019]; and statistical or machine-learning transfer. All add error and assumptions.

## 5.3 Soil moisture as a flux sensor

Soil moisture is a state, but its **changes** carry flux information:

- **Drydown analysis:** the rate of drying after rain constrains losses by drainage and ET [@mccoll2017; @akbar2018].
- **Inverting the water balance:** rising moisture reveals rainfall (SM2RAIN) [@brocca2014] and irrigation [@brocca2018].
- **Drainage inversion:** with a conductivity function, the series yields downward flux (Part 3.3 and Part 8).

Typical retrieval goals are around 0.04 m³/m³ error [@chan2016]. Because drainage depends so steeply on moisture, that error is large for flux purposes. Systematic differences between products and sites mean most studies work with anomalies or rescaled values, which removes exactly the absolute level that *K(θ)* needs.

# Part 6. Precipitation and other inputs

| Variable | Common sources | Watch for |
|---|---|---|
| Precipitation | CHIRPS [@funk2015], MSWEP [@beck2019], GPM IMERG, ERA5-Land [@munoz2021], gridMET (USA) [@abatzoglou2013] | datasets differ greatly; evaluate locally [@beck2017]; undercatch in snow and mountains |
| Runoff | gauges, gridded runoff, land-surface models | routing and human regulation |
| Irrigation | maps, pumping records, ET-based estimates | source (surface or groundwater) changes the sign of the effect on aquifers |
| Soil properties | global soil grids and pedotransfer functions | they set *K(θ)*; usually the weakest input |
| Water-table depth | well data, global models | sets the travel-time lag |

**Rule:** use at least two or three independent products for *P* and *ET* and carry their spread into the recharge uncertainty.
