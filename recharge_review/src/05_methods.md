# Part 8. Satellite recharge methods

Seven families. Learn them in this order: each adds one idea to the one before.

| | Method | Primary data | Quantity obtained | Needs |
|---|---|---|---|---|
| M1 | Precipitation minus ET | P, ET | long-term net recharge | negligible or known runoff |
| M2 | Soil water balance model | P, ET, soil moisture, soils | potential recharge, daily | soil storage capacity |
| M3 | Soil-moisture inversion | soil moisture, K(θ) | downward flux | soil hydraulic parameters |
| M4 | Storage-rise (GRACE water-table fluctuation) | GRACE groundwater anomaly | seasonal lower bound on actual recharge | clear seasonal cycle |
| M5 | Aquifer budget inversion | storage change, pumping, discharge | actual recharge | independent outflows |
| M6 | Data assimilation | model plus satellite observations | consistent states and fluxes | error models |
| M7 | Machine learning and hybrids | many predictors plus recharge or storage data | maps, emulation, parameters | representative training data |

## M1. Precipitation minus evapotranspiration

$$\overline{R}_{net} = \overline{P} - \overline{ET} - \overline{Q_s} \quad (\overline{\Delta S} \approx 0 \text{ over many years})$$

- **Examples:** about 1 km net recharge for Nebraska from MODIS-based ET, with high values in the Sand Hills [@szilagyi2013]; satellite maps used to spread point chloride estimates across space [@brunner2004]; a field "ground-truthing" test of remotely sensed ET for recharge in South Australia [@crosbie2015].
- **Strengths:** simple; map resolution of the inputs; negative values reveal discharge areas or irrigation from groundwater.
- **Failure modes:** the small difference of large numbers (Part 1.4); ET bias; precipitation bias. In the Lake Chad basin, satellite-driven estimates exceeded ground-based ones, largely attributed to rainfall differences [@salehi2021].
- **Report:** multi-year mean, ensemble of P × ET pairs, share of area where the interval includes zero.

## M2. Satellite-forced soil water balance

Run a daily bucket or multi-layer model: satellite P and potential ET in, ET and soil moisture used to constrain, drainage out [@allen1998; @martens2017]. This resolves events and seasons, which M1 cannot. The key unknown is storage capacity; calibrate it against satellite soil moisture and ET rather than taking a soil map as fact. Recharge arrives later than drainage (equation 2), so compare timing with well hydrographs through a transfer function [@collenteur2021].

## M3. Soil-moisture inversion

Use the moisture record itself to infer the flux.

1. **Unit-gradient drainage:** $D = K(\theta)$ with van Genuchten–Mualem parameters [@vangenuchten1980].
2. **Analytical inversion of a linearised Richards equation** to obtain net water flux from near-surface moisture [@sadeghi2019], applied globally to SMOS and SMAP [@sadeghi2020].
3. **Calibrated drainage functions:** estimate the parameters by inverting the water balance. With 1 km Sentinel-1 moisture in Umbria, Italy, monthly recharge anomalies agreed well with piezometer-based estimates [@dari2025].
4. **Basin water budgets from SMAP** using relations between moisture and water-loss rates [@koster2018; @akbar2018].
5. **Recharge from satellite moisture, a numerical soil model and machine learning**, applied globally [@soylu2026].

**Hard problems:** surface-only sensing; steep *K(θ)*; product bias; vegetation; preferential flow (water bypassing the matrix) is invisible to this theory. A result is only credible if it states the sensitivity of recharge to a plausible moisture bias and to soil parameters.

## M4. Storage rise from gravity

Apply the water-table fluctuation idea to the GRACE groundwater anomaly. Since it is already in equivalent water depth, no specific yield is needed:

$$R_{season} \approx \Delta GWS_{peak} - \Delta GWS_{recession\ extrapolated}$$

- Introduced and tested against well hydrographs by @henry2011; applied in data-poor regions [@barbosa2022] and to downscaled anomalies in Australia [@kalu2024]. A related budget approach quantified modern recharge to the "fossil" Saharan aquifers [@goncalves2013].
- It is a **lower bound** when discharge and pumping continue during the rise, and it fails where there is no distinct seasonal rise.
- All the errors of Part 7.4 apply. It has been argued that using model soil moisture this way can be conceptually inconsistent, because deep model layers behave like shallow groundwater [@getirana2025].
- Screen results for physical plausibility [@arifin2025]. In a 23,000 km² Indonesian basin only part of the storage estimates passed such screening [@arifin2026].

## M5. Aquifer budget inversion

$$R = \frac{\Delta S_{gw}}{\Delta t} + Q_{pump} + Q_{base} + ET_{gw} - Q_{lat,net}$$

In irrigated regions pumping is the dominant term. It can come from meters or reports, or be estimated from satellite ET (ET above rain-fed ET, divided by irrigation efficiency). Field-scale tests show useful but imperfect accuracy, better for multi-year and aggregated values [@zipper2024; @brookfield2024; @foster2020]. Remember **return flow**: part of pumped water drains back and counts again as recharge.

$$ET_{irr} \approx \eta \, Q_{applied}, \qquad R_{return} \approx f_r (1-\eta) Q_{applied}$$

Here η is the consumed fraction and f~r~ the share of the remainder that drains. Both are uncertain; carry them as distributions.

## M6. Data assimilation

A model forecast **x** with uncertainty **P** is corrected by observations **y**:

$$\mathbf{x}^a = \mathbf{x}^f + \mathbf{K}(\mathbf{y} - \mathbf{H}\mathbf{x}^f), \qquad \mathbf{K} = \mathbf{P}\mathbf{H}^T(\mathbf{H}\mathbf{P}\mathbf{H}^T + \mathbf{R}_{obs})^{-1}$$

- Foundations: the ensemble Kalman filter [@evensen1994] and its use in earth science [@reichle2008].
- GRACE assimilation vertically and horizontally disaggregates storage in land-surface models [@zaitchik2008; @girotto2016] and has been run globally with well evaluation [@li2019].
- Joint assimilation with soil moisture [@tangdamrongsub2020; @mehrnegar2023] uses gravity for deep storage and microwave data for the surface: this pairing matches your research topic closely.
- **Caution for recharge:** filters add or remove water to match observations, so budgets may not close, and recharge is a *model flux* that no observation constrains directly. Report the size of the increments.
- A simulation study explores what the future MAGIC constellation could add [@gerdener2026].

## M7. Machine learning, hybrid and differentiable models

- **Empirical upscaling** of ground recharge data using climate, land cover and soils [@mohan2018; @macdonald2021].
- **Process-guided learning** [@reichstein2019; @shen2018] and physics-informed networks [@raissi2019].
- **Differentiable models** place neural networks inside mass-conserving hydrological equations and train end to end [@shen2023]. A natural but still young route to recharge constrained jointly by ET, soil moisture, GRACE and wells.
- Recurrent networks are the strong baseline for catchment time series [@kratzert2019].
- A 2026 preprint reconstructs global groundwater storage with a physics-constrained network (storage, **not** recharge) [@sarkar2026].

**Trap:** recharge is almost never observed densely, so a network "validated" against another model's recharge only learns that model.

## 8.8 A combined estimator (compiler's proposal)

Treat each family as an observation of the same long-term recharge field and reconcile them with their error estimates, as water-budget closure studies do for P, ET, runoff and storage [@pan2012; @aires2014]:

$$\hat{R} = \frac{\sum_k R_k/\sigma_k^2}{\sum_k 1/\sigma_k^2}, \qquad \sigma_{\hat R}^2 = \left(\sum_k 1/\sigma_k^2\right)^{-1}$$

This is valid only for independent, unbiased estimates of the same quantity. Satellite methods share forcing data, so errors are correlated and the formula overstates confidence; a full covariance matrix is required in a paper.

## 8.9 Settings the seven families handle badly

Most methods above assume diffuse, vertical recharge under flat ground. Each setting below breaks that assumption and is a possible niche.

| Setting | Why standard methods struggle | Starting reading |
|---|---|---|
| Ephemeral rivers | water enters along narrow channels, smaller than most pixels | Sentinel-1 and Sentinel-2 monitoring of a Namibian river and its aquifer response [@normandin2022] |
| Playas and closed depressions | recharge concentrates under small, intermittently wet basins | review of rates beneath High Plains playas [@gurdak2010] |
| Mountain front and mountain block | water arrives laterally from uplands; terrain degrades satellite retrievals | the concepts [@wilsonguan2004]; projected change in the western United States [@meixner2016] |
| Snow-dominated catchments | melt timing controls recharge; snow water equivalent from space remains difficult in mountains | status of mountain snow remote sensing [@gascoin2024] |
| Deep unsaturated zones with river infiltration | long delays and two sources of water | North China Plain case study [@ncp2026] |

For playas in particular, a High Plains pilot should state whether its diffuse estimate excludes focused recharge, which may be a large share where playas are dense.
