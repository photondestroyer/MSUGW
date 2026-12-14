# Part 9. Implementing Paper 1: a dynamic map of water that rain did not supply

The steps below use up to four headings: **Master** (concepts and reading), **Beyond the plan** (work it does not use), **Failure modes**, and **Change** (**v3**, **Open** or **Checked**, as defined at the front).

## 9.0 The idea, and the published work closest to it

The residual for place *i* and month *t* is

$$r_{it} = Y_{it} - \hat Y^{rain}_{it}, \qquad \hat Y^{rain}_{it} = \hat f\big(X_{i,t-11:t},\ S_i\big)$$

where *Y* is ET or a vegetation signal, *X* a year of weather history, *S* static site properties, and $\hat f$ is learned **only** where rain is the only water source. The residual estimates a subsidy only if $\hat f$ would have been correct at that place without the extra water. That assumption cannot be tested where the extra water exists.

**Prior work you must cite and compare with.** A California study trained a gradient-boosted model on 30 m OpenET over **fallow land**, with location, soil, terrain and potential ET as predictors, to predict naturally occurring ET, and took the excess on cropland as consumption of applied water [@boser2024]. This is the same logic as Paper 1 for irrigation. Revision 2's reference list does not include it, and a text search of the version 3 build files for the author name found nothing. **Open.**

What can still be new in Paper 1: a monthly state for every pixel; joint ET, greenness and canopy-water targets; calibrated intervals with a stated area of applicability; natural groundwater as well as irrigation; and an aquifer-wide record from 2008. Add a model of the published kind as a fourth benchmark beside M0, M1 and M2, so a reviewer sees what your extra machinery buys.

**Older roots of the idea.** Production follows rainfall pulses in drylands [@noymeir1973]; rain-use efficiency converges across biomes [@huxman2004; @knapp2001]; residual-trend methods separate climate from other causes [@evans2004; @burrell2017]; excess water use by vegetation has been named a groundwater subsidy and quantified [@lowry2010].

## 9.1 P1.1 Reference population

**Master.** Selection bias; why a rule that uses the outcome is circular; height above nearest drainage [@nobre2011]; the Cropland Data Layer [@boryan2011]; annual irrigation maps [@deines2017; @deines2019p; @xie2021; @ketchum2020].

**Beyond the plan.** Satellite irrigation mapping still disagrees between products, and sub-seasonal detection from soil moisture and thermal ET is being developed [@lawston2017; @crow2025].

**Failure modes.** Too little rain-only land where water is shallow; excluding every pixel that looks green, which trims the top of the rain-only distribution and creates false excess.

**Change.**

- **v3:** LANID and the dependent-ecosystem map [@rohde2024a] are built from vegetation signals, so revision 2's statement that the selection is not circular does not hold for those exclusions. v3 also found almost no reference land under the 30 m rule in the wettest fifth of the aquifer and replaces it with a tested depth ladder per vegetation class.
- **v3:** adds a table of how well the reference land represents the land the model is applied to (its check V4), and sends strata that fail it outside the model's domain.

## 9.2 P1.2 Rain-only expectation model

**Master.**

- Sequence models for hydrology; train one regional model on many sites, not one per site [@kratzert2019; @kratzert2024].
- Physical constraints in learning [@reichstein2019; @raissi2019; @shen2023]. The plan's penalty (ET not above rain plus storage change) is a soft water balance.
- Quantile regression made calibrated by conformal prediction [@romano2019]: fit lower and upper quantiles, then widen them by the error quantile measured on held-out reference blocks.
- Cross-validation that respects space and time [@roberts2017; @ploton2020].

**Failure modes.**

| Failure | Test |
|---|---|
| inputs carry the subsidy (recent greenness of a pixel that always has water) | drop the pre-season inputs and compare |
| extreme droughts regress to the average | bias inside drought months on droughts left out of training |
| the mass penalty is violated by ET product bias, not by the model | report failures by product and by tower |
| random folds flatter the model | leave out blocks of space and years |

**Change.**

- **v3:** keeps pre-season inputs only with an ablation. Its local synthetic run recovered a season-only planted subsidy within 1% but misestimated an every-month subsidy by 12 to 31%; if the loss exceeds 10%, persistent blocks use the model without those inputs. It also gates on bias in unseen droughts.
- **Open:** the same logic applies to *any* input that a persistent water source can change. List every input and mark which could be altered by groundwater or irrigation.

## 9.3 P1.3 Transfer: where the expectation is supported

**Master.** Area of applicability [@meyer2021]; covariate shift; why ordinary conformal coverage needs calibration and target data to be exchangeable; weighted conformal prediction [@tibshirani2019; @barber2023].

**The limit to understand.** Weighting repairs differences in the **inputs** between reference and target land, assuming the input-to-outcome relation is the same. On exposed land that relation differs by design (it is the signal), and may also differ because of unmeasured soil or position effects. No weighting separates those two. Only known-zero land that resembles the target can.

**Change.**

- **v3:** weighted conformal calibration with clipped weights, a minimum effective sample size, and three known-zero sets, including Kansas fields with no water right.
- **Open:** report, per focus landscape, which known-zero set resembles it, or say that none does.

## 9.4 P1.4 Subsidy index and excess volume

**Master.** Standardised departures; Mahalanobis distance for several signals; why summing only positive residuals turns noise into volume; ensemble spread of ET models [@melton2022; @volk2024].

**Beyond the plan.** Leading satellite ET products have been reported to capture too little year-to-year variation when tested against gravity and station data [@zhao2025et] (known here from a search summary). Paper 1's excess is a difference of year-to-year behaviour, so test this on your OpenET holdings before trusting drought-year volumes. A study using Kansas records found that disagreement between ET-based and reported irrigation depended strongly on annual rainfall, and that spread across ET models exceeded the effect of conservation measures [@zipper2024] (search summary).

**Change.**

- **v3:** probability-weighted signed excess; removal of the residual shared with nearby rain-only blocks (rain error); and three estimators with different weaknesses: a water-balance bound, the model residual and a local contrast.
- **Open:** a fourth estimator that uses no expectation model at all, from soil moisture against ET (Part 14, idea 1).

## 9.5 P1.5 Monthly states

**Master.** Hidden Markov models [@rabiner1989]; Bayesian and classical change-point methods [@zhao2019; @verbesselt2010; @zhu2014; @killick2012].

**Failure modes.** State labels that drift in meaning between classes or sensor periods; winter and harvest months; two methods agreeing because they read the same series.

**Change.**

- **v3:** keeps the onset comparison and adds outside checks of how often months are labelled as subsidised: Kansas fields with high and with zero reported water use, dryland fields in wet against dry years, and held-out reference land.
- **Open:** comparing onset months from two methods on the same data tests consistency, not truth. Add an outside source for onset **dates** within a season: metered or logged pumping where obtainable, or footprint soil-moisture jumps without rain [@lawston2017].

## 9.6 P1.6 Source attribution

**Master.** Supervised classification with spatial folds; positive-and-unlabelled learning; field-edge and timing signatures.

**Change.**

- **v3:** attributes irrigation first, then separates the remainder; takes natural-groundwater labels from wells measuring 3 m or less within 500 m and from wetland-inventory classes; keeps the dependent-ecosystem map as a weak label only, since it comes from satellite signals; and never uses the source label as an outcome in Papers 2 and 3.
- **Compiler's addition:** wells are sparse in rangeland and valleys. Where logger wells, springs, gaining reaches, lake levels or isotope sites exist [@evaristo2017], add them as a second independent label set.

## 9.7 P1.7 Volumes against pumping

**Master.** Consumptive use against withdrawal; application efficiency, return flow and conveyance. Work on pumping and irrigation volumes from satellites: [@filippelli2022; @majumdar2020; @foster2020; @zipper2024; @brookfield2024; @ott2024].

**Failure modes.** A good correlation across fields driven by field size; an efficiency "result" that is really ET bias; records that are estimated rather than metered.

**Change.** **v3:** tests proportionality over years **within** a field (median correlation at least 0.5), expects a ratio of excess to pumping between 0.5 and 1.0, repeats the test for each OpenET model, and checks towers within 100 km using image extracts. This is the right test: the buffering papers use changes, not levels.
