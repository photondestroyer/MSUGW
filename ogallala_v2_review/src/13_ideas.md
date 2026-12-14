# Part 14. New ideas that fit the plan

All are **proposals by the compiler**. "Searched" notes one targeted web search and is not proof of novelty. Each idea respects the plan's rules: function is the outcome, exposure stays out of the expectation model, tests are registered first.

## 14.1 Idea 1: the hidden-supply signature (soil moisture against ET)

**Question.** Where does ET stay high while the surface around it dries? **Method.** The within-footprint slope $b_p$ and level $a_p$ of Part 6.3, estimated per dry-down, then contrasted between pixels with and without access in the same footprint. **Why it adds.** A fourth estimator with no rain-only model and no vegetation class; it fails differently from the other three. **Falsify.** The signature appears equally on land with deep water tables and no irrigation, or in wet periods. **Searched:** no study joining satellite drying behaviour to detection of groundwater supply to roots was found.

## 14.2 Idea 2: gravity as a gate on volumes

**Question.** Can the aquifer's mass loss accommodate the consumption Paper 1 reports? **Method.** Use G1 of Part 6.4 as a pass test in P1.7 and P2.8: regional totals with intervals on both sides, north, centre and south, 2008 onwards. **Why it adds.** An independent physical check on a model-based volume; v3 uses gravity only to check order of magnitude. A quantitative gate makes it falsifiable. **Falsify.** Intervals so wide that any volume passes: then say gravity cannot test it. **Related:** closure methods [@pan2012]; gravity-derived root-zone storage [@zhao2025].

## 14.3 Idea 3: days of delay

**Question.** By how many days does access postpone water stress? **Method.** For each dry spell, time from the last effective rain to the first day an ET or surface-temperature stress measure crosses a threshold; spells ending in rain are censored. Survival curves and hazards [@kaplanmeier1958; @cox1972]; difference in restricted mean time [@royston2013]. **Data.** ECOSTRESS and Landsat thermal overpasses (interval-censored), SMAP and the bucket for spell dates. **Falsify.** Same delay in wet-season spells or with a shifted depth field. **Hazard.** Sparse overpasses; Part 11.6 applies. **Searched** (for the earlier report): no survival analysis of satellite-observed stress onset found.

## 14.4 Idea 4: an instrument-lag calibration for decline sequences

**Question.** How much of the reported order of decline is made by the sensors? **Method.** Part 11.6: identical simultaneous declines passed through each sensor's noise, revisit and gaps; publish the artefact lags and the corrected sequence. **Why publishable.** Useful far beyond this aquifer, and true whatever the corrected order turns out to be. **Searched:** studies of response order were found [@li2023]; none quantifying detection-lag bias from noise and sampling.

## 14.5 Idea 5: a delay-only null for hysteresis

**Question.** Which loops exceed what lagged response alone produces? **Method.** Part 11.4. **Payoff.** Turns the weakest inference in Paper 3 into a defensible one.

## 14.6 Idea 6: the fade of the buffer across multi-year drought

**Question.** Does the access contrast shrink as drought lengthens, as a coupled model predicts [@mu2021]? **Method.** Event study on months since onset, with months before onset as placebos, over 2011 to 2013 and 2022 to 2023 and the long period. Compare with the multi-region analysis of @ruijsch2025. **Falsify.** Flat or rising contrast.

## 14.7 Idea 7: does a bigger buffer mean slower recovery?

**Question.** Do places better protected during drought take longer to refill? Related results link deeper stores to buffering and slower recovery [@carroll2025; @bruno2022; @knighton2023]. **Method.** Recovery time of storage and of function against estimated buffer size, with drought severity and rain after drought. **The obvious objection.** A bigger deficit takes longer to refill: use deficit divided by net input after drought as the baseline to beat, and test whether function follows storage.

## 14.8 Idea 8: a rain-only expectation benchmark

**Question.** Which way of building "ET without extra water" works, and where? **Method.** One protocol and the same held-out land for: climatology, residual trend [@burrell2017], a fallow-trained model in the manner of @boser2024, your sequence model, the water-balance bound and local contrast. Score against known-zero land, metered pumping and towers. **Why publishable.** It answers the first reviewer question about Paper 1 and is a method contribution on its own.

## 14.9 Idea 9: an independence score for every claim

**Question.** How much of each result rests on shared inputs? **Method.** Part 6.2 as a table in each paper: for every headline, which independent families confirm it, which contradict it, which cannot see it. Cheap, and unusual.

## 14.10 Which to take up

| Idea | Fits | Extra data needed | Effort | Main risk |
|---|---|---|---|---|
| 8 benchmark | Paper 1 | none | low to medium | reference land thin where wet |
| 4 instrument lags | Paper 3 | none | low | seen as technical |
| 5 delay-only null | Paper 3 | none | low | lag model misspecified |
| 1 hidden supply | Paper 1 | SMAP surface moisture | medium | footprint mixing |
| 2 gravity gate | Papers 1, 2 | extended GRACE, soil models | medium | weak power |
| 6 fade | Paper 2 or 3 | none | medium | severity confounds duration |
| 3 days of delay | new | thermal time series | medium to high | sparse sampling |
| 7 recovery trade-off | Paper 3 | none | medium to high | few complete recoveries |
| 9 independence score | all | none | very low | none to speak of |

**Compiler's suggestion (your decision):** adopt 9 and 8 inside Paper 1; adopt 4 and 5 as the guard rails of Paper 3 before any mechanism is claimed; then choose **one** of 1 or 6 as the new scientific result.
