# Part 7. GRACE and GRACE Follow-On

## 7.1 The measurement

Two satellites follow each other and measure the changing distance between them. Mass below pulls first one and then the other, so the range changes reveal changes in the gravity field. Month-to-month changes over land are mostly water [@wahr1998; @tapley2004]. GRACE flew from 2002 to 2017; GRACE-FO began in 2018 [@tapley2019; @landerer2020]. There is a **gap of about a year** between them, filled by reconstructions such as climate-driven statistical models [@humphrey2019]; filled values are model output, not observations. The successor, GRACE-C, is scheduled for launch in December 2028 ([NASA mission page](https://grace.jpl.nasa.gov/mission/grace-c)).

## 7.2 From gravity to water: processing choices

| Step | What it does | Consequence |
|---|---|---|
| Spherical harmonic solution | global coefficients of the gravity field | noisy north–south "stripes" |
| De-striping and smoothing [@swenson2006] | removes correlated noise | also removes and smears real signal |
| Scale factors [@landerer2012] | restore damped amplitude using a model | result inherits the model |
| Mascon solutions [@watkins2015; @save2016; @loomis2019] | solve directly for mass blocks with constraints | less post-processing; the current default |
| Coastal and leakage correction [@wiese2016] | separates land and ocean or neighbouring signals | matters for small and coastal regions |
| Glacial isostatic adjustment, low-degree terms | removes solid-Earth signal and replaces poorly observed terms | trends depend on it |

Use at least the JPL, CSR and GSFC mascons and report their spread.

## 7.3 Resolution: the most misunderstood property

Native resolution is of order **300 km**; averages over regions smaller than roughly 100,000 km² carry large errors, and products posted on 0.25° or 0.5° grids **do not contain information at that scale** [@vishwakarma2018]. Monthly time step, with processing delay.

## 7.4 Groundwater storage anomaly

$$\Delta GWS = \Delta TWS - \Delta SM - \Delta SWE - \Delta SW - \Delta CAN \; (- \Delta ICE)$$

All anomalies must use the **same baseline period**. The subtracted terms usually come from land-surface models such as those in GLDAS [@rodell2004]. Uncertainty, if errors are independent:

$$\sigma^2_{GWS} = \sigma^2_{TWS} + \sigma^2_{SM} + \sigma^2_{SWE} + \sigma^2_{SW}$$

Common failures: surface reservoirs and lakes omitted; model soil moisture too shallow, so deep soil water is counted as groundwater; irrigation absent from the model; independence assumed when errors are correlated.

## 7.5 What GRACE has shown, and the disputes

- Large groundwater depletion in northern India [@rodell2009], California's Central Valley [@famiglietti2011] and the High Plains [@scanlon2012].
- A global stress assessment of major aquifers [@richey2015] and global freshwater trends with attributed causes [@rodell2018].
- A recent analysis reports accelerating and spreading continental drying [@chandanpurkar2025].
- Global hydrological models underestimate large GRACE storage trends [@scanlon2018].
- **Criticisms every author must know:** results can be over-interpreted at local scales and must be tied to ground data [@alley2015]; depletion in northwest India may have been overestimated in earlier work because of processing choices [@long2016].

## 7.6 A complementary measurement: ground deformation (InSAR)

Radar interferometry measures the land surface rising and falling as aquifer pressure changes. In compressible confined systems it helps predict head changes and estimate storage properties [@chaussard2014], and it has been combined with GRACE to separate storage changes in California's Tulare Basin [@vasco2022]. It says little about recharge in stiff or unconfined sandy aquifers, where deformation is small.

## 7.7 Downscaling

Statistical and machine-learning models relate GRACE to fine-scale predictors to produce maps of a few kilometres [@miro2018; @seyoum2019]. Treat these with care: the fine detail comes from the predictors, not from gravity. A credible downscaling study must (1) conserve the coarse GRACE signal, (2) test against **wells withheld in space**, and (3) beat a trivial baseline such as uniform allocation.
