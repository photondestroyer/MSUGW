# Storm Size, Storm Spacing, and Soil Moisture Controls on Aquifer Recharge

## Execution Summary
- Peak process RSS observed: **442.1 MiB**
- Stage timings (s): `{"stage3_s": 58.01}`

## Stage 1: Signal Check, Lag Window, Noise Floor & QC Flags (485 Wells)
- Total wells audited (no silent drops): **485** (clear artifacts: 0, any confounder: 372, clean wells: 113)
- Median usable record: **12.0 yr**; SMAP L3E overlap wells (>=30 d): **432**
- Baseline-subtracted excess lag P75: **3.0 d**; recommended Stage 2 response window: **3 d**
- Rain-free RpSy invariance: Spearman `rho = -0.0459` (p = 1.69e-90); P95 noise = **6.718** x mean daily RpSy (empirical span-scaling exponent `alpha = 0.801`)

## Stage 2: Storm-Scale Response (Model 2A Total Dry-Interval & Model 2B +SMAP)
- Matched complete-case storms (W=3 d): **59,137** (in-support dry interval P10–P90: 3–10 d)
- SMAP value added (Model 2B vs 2A): ΔLogLik = **238.62** (beyond 14-day rain proxy: **+160.76**), AUC 0.8872 -> **0.8900**, pos within-R2 0.7229 -> **0.7238**
- SMAP mediation of Expectation 2 dry-interval effect: **64.6%** overall (**586.3%** at high PET)
- Stage 2 -> Stage 3 Gate: **PASSED**

### Model 2A (Total Dry-Interval Effect — Primary Test of Expectation 2)
| Contrast | Estimate | 95% HUC-2 CI | Status |
|---|---|---|---|
| `storm_p75_vs_p25_dprob` | +0.4465 | [+0.4003, +0.4730] | precise (excludes 0) |
| `storm_p75_vs_p25_dlogmag` | +0.3151 | [+0.2593, +0.3558] | precise (excludes 0) |
| `storm_p75_vs_p25_dey` | +7.6476 | [+7.0747, +8.0864] | precise (excludes 0) |
| `storm_p75_vs_p25_pct_ey` | +1963.8609 | [+1076.7168, +3170.5570] | precise (excludes 0) |
| `dry_p90_vs_p10_dprob` | -0.0186 | [-0.0299, -0.0061] | precise (excludes 0) |
| `dry_p90_vs_p10_dlogmag` | -0.0242 | [-0.0367, -0.0044] | precise (excludes 0) |
| `dry_p90_vs_p10_dey` | -0.5161 | [-0.7445, -0.2640] | precise (excludes 0) |
| `dry_p90_vs_p10_pct_ey` | -7.9816 | [-11.4271, -3.9282] | precise (excludes 0) |
| `dry_p90_vs_p10_high_pet_dprob` | +0.0002 | [-0.0136, +0.0181] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dlogmag` | -0.0103 | [-0.0298, +0.0145] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dey` | -0.0440 | [-0.3210, +0.3029] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_pct_ey` | -0.9753 | [-6.5602, +6.0818] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_low_pet_dprob` | -0.0390 | [-0.0602, -0.0214] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dlogmag` | -0.0391 | [-0.0566, -0.0158] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dey` | -1.0898 | [-1.4698, -0.7110] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_pct_ey` | -12.3181 | [-16.4391, -8.3594] | precise (excludes 0) |

### Model 2B (+SMAP Mediation — Primary Test of Expectation 1)
| Contrast | Estimate | 95% HUC-2 CI | Status |
|---|---|---|---|
| `storm_p75_vs_p25_dprob` | +0.4462 | [+0.3999, +0.4729] | precise (excludes 0) |
| `storm_p75_vs_p25_dlogmag` | +0.3163 | [+0.2614, +0.3567] | precise (excludes 0) |
| `storm_p75_vs_p25_dey` | +7.6323 | [+7.0354, +8.0668] | precise (excludes 0) |
| `storm_p75_vs_p25_pct_ey` | +1964.4862 | [+1072.4855, +3177.2455] | precise (excludes 0) |
| `dry_p90_vs_p10_dprob` | -0.0037 | [-0.0159, +0.0087] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_dlogmag` | -0.0202 | [-0.0337, +0.0016] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_dey` | -0.1826 | [-0.4182, +0.1209] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_pct_ey` | -2.9051 | [-6.6603, +1.8229] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dprob` | +0.0123 | [-0.0025, +0.0358] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dlogmag` | -0.0102 | [-0.0357, +0.0159] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dey` | +0.2140 | [-0.0715, +0.6431] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_pct_ey` | +4.4809 | [-1.4467, +12.6366] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_low_pet_dprob` | -0.0204 | [-0.0318, -0.0084] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dlogmag` | -0.0309 | [-0.0504, -0.0079] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dey` | -0.6441 | [-0.9233, -0.3327] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_pct_ey` | -8.0372 | [-11.7797, -4.2414] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dprob` | +0.0794 | [+0.0499, +0.1302] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dlogmag` | +0.0390 | [+0.0265, +0.0597] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dey` | +1.8781 | [+1.2133, +3.0197] | precise (excludes 0) |
| `sm_wet80_vs_dry20_pct_ey` | +35.0836 | [+21.3039, +56.8481] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_dey` | +1.8617 | [+1.2225, +2.9776] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_dprob` | +0.0791 | [+0.0506, +0.1291] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_pct_ey` | +34.8305 | [+21.5992, +57.0146] | precise (excludes 0) |
| `sm_wet_vs_dry_nonhumid_dey` | +2.4833 | [-0.4119, +6.2922] | inconclusive (crosses 0) |
| `sm_wet_vs_dry_nonhumid_dprob` | +0.0909 | [-0.0176, +0.2304] | inconclusive (crosses 0) |
| `sm_wet_vs_dry_nonhumid_pct_ey` | +43.8835 | [-6.5881, +181.2263] | inconclusive (crosses 0) |

## Stage 3: Annual Concentration (Gini) & Storm Spacing/Clustering
- Complete/near-complete water-years analyzed: **6,128**
- Gini vs. dry-interval collinearity (within-well): r = **0.549**, R2 = 0.302, VIF = **1.43**

| Annual Specification (Clustered − Isolated Diff) | WY (Wells) | Estimate | 95% CI | Status |
|---|---|---|---|---|
| `primary_gini_dry05` | 6,128 (485) | -0.0071 | [-0.0284, +0.0040] | inconclusive (crosses 0) |
| `no_quads_gini_dry05` | 6,128 (485) | -0.0056 | [-0.0253, +0.0043] | inconclusive (crosses 0) |
| `linear_logP_elasticity` | 6,128 (485) | -0.0091 | [-0.0293, +0.0011] | inconclusive (crosses 0) |
| `gini_x_burst05_wrapped` | 6,128 (485) | -0.0094 | [-0.0152, +0.0030] | inconclusive (crosses 0) |
| `gini_wet_x_clust7d` | 6,128 (485) | +0.0058 | [-0.0014, +0.0158] | inconclusive (crosses 0) |
| `sdii_x_clust7d` | 6,128 (485) | +0.0027 | [-0.0056, +0.0206] | inconclusive (crosses 0) |
| `gini_wet_x_dry5mm` | 6,128 (485) | -0.0018 | [-0.0278, +0.0126] | inconclusive (crosses 0) |
| `log_rel_rpsy` | 6,128 (485) | -0.0055 | [-0.0344, +0.0073] | inconclusive (crosses 0) |
| `rpsyu_05mm` | 6,128 (485) | -0.0009 | [-0.0224, +0.0088] | inconclusive (crosses 0) |
| `spacing_10mm` | 6,128 (485) | -0.0106 | [-0.0338, +0.0027] | inconclusive (crosses 0) |
| `year_fe_gini_dry05` | 6,128 (485) | -0.0068 | [-0.0275, +0.0053] | inconclusive (crosses 0) |
| `long_T8_lag_rpsy` | 4,848 (300) | -0.0104 | [-0.0296, -0.0027] | precise (excludes 0) |
| `clean_wells_only` | 1,357 (113) | -0.0165 | [-0.0677, +0.0094] | inconclusive (crosses 0) |

## Stage 4: Spatial Transfer & 6,427-Well CONUS Extension
- Python Malakar MRC/WTF validation (485 wells): median daily r = **0.9966**, median 4-day r = **0.9954**
- Leave-one-HUC2-out CV (14 folds): median OOS AUC 0.854 -> **0.860** (+SMAP)
