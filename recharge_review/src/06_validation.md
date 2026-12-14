# Part 9. Validation: what a top journal will expect

## 9.1 Four layers

| Layer | Question | Reference data | Typical tools |
|---|---|---|---|
| 1. Inputs | Are P, ET, soil moisture, storage right here? | gauges; flux towers [@pastorello2020]; soil-moisture network [@dorigo2021]; wells | bias, error, triple collocation |
| 2. Consistency | Does the water budget close? | independent products and streamflow | closure residual [@sheffield2009; @sahoo2011; @pan2012] |
| 3. Output | Is the recharge right? | water-table fluctuation, chloride, lysimeters, tracers, compiled databases [@moeck2020] | paired comparison at matched support |
| 4. Skill | Is it better than something trivial? | aridity-only function [@berghuijs2022]; climatology; a global model | skill score against baseline |

Layer 4 is often missing and is the fastest way to impress or to sink a reviewer.

## 9.2 Match the support before comparing

A well, a soil probe, a 30 m ET pixel, a 36 km radiometer footprint and a 300 km gravity footprint are different quantities. Aggregate ground data (with their sampling uncertainty) to the satellite support, or state the representativeness error. Compare the same recharge type (Part 1.2) over the same period. A chloride value that integrates centuries cannot validate a 2015–2025 anomaly.

## 9.3 Statistics

- **Report** bias, root-mean-square error, unbiased RMSE, correlation of anomalies after removing the seasonal cycle, and the Kling–Gupta efficiency, which separates correlation, bias and variability [@gupta2009]. A high correlation from a shared seasonal cycle proves little.
- **Triple collocation** estimates the random error of three products without a perfect truth [@stoffelen1998; @mccoll2014; @gruber2016]. It assumes independent errors and a linear relation to truth; it cannot see shared bias.
- **Good practice for soil-moisture validation** is set out by @gruber2020.
- **Three-cornered hat** is a close relative used for storage and flux products.

## 9.4 Experimental design

- **Split-sample testing:** calibrate in one period, test in another with different climate [@klemes1986].
- **Spatial and temporal block cross-validation:** random splits leak information through autocorrelation [@roberts2017].
- **Leave-region-out** tests for any global claim.
- **Write thresholds down before looking** at validation results, and keep a dated record of later changes.
- **Never tune on the validation data.**

## 9.5 Uncertainty

Combine input ensembles (several P, ET, soil moisture and GRACE products), parameter uncertainty (soil, storage capacity, specific yield) and structural uncertainty (several method families). Propagate by Monte Carlo **with correlated errors**. Report intervals, and report where the method cannot distinguish recharge from zero. Global models disagree strongly with one another and with observations [@reinecke2021; @gnann2023], so a model is not a validation truth.

## 9.6 Minimum checklist before submission

1. Recharge type, area and period stated for every number.
2. At least two independent ground methods.
3. Inputs evaluated locally.
4. A baseline model beaten, with the margin and its uncertainty.
5. Spatially independent test data.
6. Full error budget showing which input dominates.
7. Negative and failed results reported.
8. Code and data availability.

# Part 10. Global scope

## 10.1 Ground truth at global scale

| Resource | Content | Note |
|---|---|---|
| Global field-estimate dataset [@moeck2020] | 5,000+ sites of direct natural recharge | mixed methods and periods; sparse in many regions |
| Africa compilation and map [@macdonald2021] | ground-based long-term recharge | sub-continental benchmark |
| Dryland synthesis [@scanlon2006] | semi-arid and arid studies | includes land-use effects |
| Seasonal recharge from isotopes [@jasechko2014] | share of rain that recharges by season | constrains timing |
| Well-level trend compilation [@jasechko2024] | groundwater level changes | for storage, not recharge |

An analysis of the global dataset concluded that recharge follows aridity to first order and is, on average, about twice the earlier global model estimates [@berghuijs2022], and that it is most sensitive to aridity change where potential evapotranspiration is somewhat above precipitation [@berghuijs2024].

## 10.2 Global models (comparators and priors)

- Early global recharge modelling [@dollfiedler2008] and the WaterGAP model line [@mullerschmied2021].
- High-resolution global groundwater: water-table depth [@fan2013], environmental limits to pumping [@degraaf2019] and the GLOBGM model [@verkaik2024].
- Karst recharge is higher and more climate-sensitive than models without subsurface heterogeneity suggest [@hartmann2017].
- Sensitivity of simulated recharge to warming is highly uncertain [@reinecke2021].

## 10.3 A strategy for global claims

Stratify by aridity, water-table depth, irrigation, snow, karst and permafrost. State the **valid domain** of the method and map where it is invalid (dense forest for microwave moisture; frozen ground; mountains; regions smaller than the gravity footprint; areas dominated by focused recharge). A global map with an honest mask is stronger than a complete map.
