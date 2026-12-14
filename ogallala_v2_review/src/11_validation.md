# Part 12. Validation: a ladder across all three papers

## 12.1 The rules

1. Validate with data that did not build the result (Part 6.2).
2. State the pass mark before looking.
3. Report every check, including failures, as the plan's P2.6 requires.
4. Count independent places and events, not pixels.

## 12.2 The ladder

| Level | Question | Evidence | Independent of the result? |
|---|---|---|---|
| L0 code | does the pipeline recover planted effects, and find none where none was planted? | synthetic cubes (S0.7) | yes, by construction |
| L1 inputs | how wrong are depth, ET and rain here? | wells [@haacker2016]; towers [@pastorello2020]; OpenET assessment [@volk2024] | yes |
| L2 reference model | right and well calibrated where there is no extra water? | held-out blocks; v3's known-zero sets; spatial folds [@roberts2017] | partly: same products |
| L3 detection | are irrigated months and fields found? | metered or reported pumping; annual maps [@deines2019p; @xie2021]; footprint soil moisture [@lawston2017] | pumping yes; maps no (vegetation-based) |
| L4 effects | do designs agree, and do placebos stay at zero? | wet-period placebo; negative controls [@lipsitch2010]; shifted depth field; confounding strength [@vanderweele2017] | design-based |
| L5 volumes | do volumes close? | water balance [@butler2016]; GRACE gate [@rateb2020; @scanlon2021] | yes at regional scale |
| L6 other sensors | does persistence show in unrelated signals? | fluorescence [@sun2017]; optical depth [@konings2019]; ECOSTRESS [@fisher2020] | yes, at coarse scale |
| L7 field | is it groundwater? | isotopes [@evaristo2017]; sap flow [@poyatos2021]; daily water-table cycles [@white1932; @loheide2005] | yes |

## 12.3 Flux towers: the weak rung

In your reduced site list only three towers lie on the aquifer (Part 1.4), and none spans 2022. Options, in order of cost:

1. Check the AmeriFlux and NEON portals for longer or additional records.
2. Use nearby towers outside the boundary **for product accuracy only** when climate and land cover match, and say so (v3 takes sites within 100 km and extracts imagery around each). Your list places US-AR1 less than 1 km outside, US-xCP about 13 km and US-KLS about 28 km; the Mead pair is 8 to 11 km outside (v3).
3. Test between-year ET variation against a water balance (G2 of Part 6.4) where towers cannot [@zhao2025et].
4. A field campaign in two focus landscapes, as revision 2 lists for future work.

## 12.4 Metrics

| Kind | Report | Reading |
|---|---|---|
| continuous | bias, error spread, and skill on anomalies, not only on levels | @gupta2009 |
| intervals | coverage by season, class and drought state | @romano2019; @barber2023 |
| classes | confusion table, balanced accuracy, with spatial folds | @ploton2020 |
| three-way error | triple collocation where three roughly independent estimates exist | @stoffelen1998; @mccoll2014; @gruber2016 |
| effects | interval from a block bootstrap; smallest detectable effect | @cameron2015; @conley1999 |

Soil-moisture validation practice is summarised by @gruber2020, and in-situ networks are collected by @dorigo2021.

## 12.5 What would sink each paper

| Paper | A result that should stop publication of the claim |
|---|---|
| 1 | excess on known-zero land above the stated false-positive rate; volumes that gravity and pumping cannot accommodate |
| 2 | designs disagreeing in sign; the same effect in wet periods or with a shifted depth field |
| 3 | thresholds, loops or lags that the simulated null also produces |
