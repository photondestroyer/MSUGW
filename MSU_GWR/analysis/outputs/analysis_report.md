# Storm Size, Storm Spacing, and Soil Moisture Controls on Aquifer Recharge

## Execution Summary
- Peak process RSS observed: **957.2 MiB**
- Stage timings (s): `{"stage1_s": 47.5, "stage2_s": 931.4, "stage3_s": 49.8, "stage4_s": 646.7}`

## Stage 1: Signal Check, Lag Window, Noise Floor & QC Flags (485 Wells)
- Total wells audited (no silent drops): **485** (clear artifacts: 0, any confounder: 372, clean wells: 113)
- Median usable record: **12.0 yr**; SMAP L3E overlap wells (>=30 d): **432**
- Baseline-subtracted excess lag P75: **3.0 d**; recommended Stage 2 response window: **3 d**
- Rain-free RpSy invariance: Spearman `rho = -0.0459` (p = 1.69e-90); P95 noise = **6.718** x mean daily RpSy (empirical span-scaling exponent `alpha = 0.801`)

## Stage 2: Storm-Scale Response (Model 2A Total Dry-Interval & Model 2B +SMAP)
- Matched complete-case storms (W=3 d): **42,166** (in-support dry interval P10–P90: 4–11 d)
- SMAP value added (Model 2B vs 2A): ΔLogLik = **148.53** (beyond 14-day rain proxy: **+102.62**), AUC 0.8839 -> **0.8862**, pos within-R2 0.7799 -> **0.7805**
- SMAP mediation of Expectation 2 dry-interval effect: **63.2%** overall (**nan%** at high PET)
- Stage 2 -> Stage 3 Gate: **PASSED**

### Model 2A (Total Dry-Interval Effect — Primary Test of Expectation 2)
| Contrast | Estimate | 95% HUC-2 CI | Status |
|---|---|---|---|
| `storm_p75_vs_p25_dprob` | +0.5082 | [+0.4617, +0.5325] | precise (excludes 0) |
| `storm_p75_vs_p25_dlogmag` | +0.3762 | [+0.2828, +0.4395] | precise (excludes 0) |
| `storm_p75_vs_p25_dey` | +11.7329 | [+10.8221, +12.3034] | precise (excludes 0) |
| `storm_p75_vs_p25_pct_ey` | +1881.6061 | [+1100.5511, +2843.0655] | precise (excludes 0) |
| `dry_p90_vs_p10_dprob` | -0.0161 | [-0.0264, -0.0007] | precise (excludes 0) |
| `dry_p90_vs_p10_dlogmag` | -0.0047 | [-0.0238, +0.0187] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_dey` | -0.4759 | [-0.6962, -0.0163] | precise (excludes 0) |
| `dry_p90_vs_p10_pct_ey` | -5.0533 | [-7.3597, -0.1685] | precise (excludes 0) |
| `dry_p90_vs_p10_high_pet_dprob` | +0.0029 | [-0.0075, +0.0151] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dlogmag` | +0.0203 | [-0.0074, +0.0547] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dey` | +0.2288 | [-0.0987, +0.7814] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_pct_ey` | +3.6385 | [-1.6459, +11.9069] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_low_pet_dprob` | -0.0366 | [-0.0534, -0.0146] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dlogmag` | -0.0314 | [-0.0537, +0.0014] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_low_pet_dey` | -1.3467 | [-1.7868, -0.6640] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_pct_ey` | -10.1913 | [-13.2773, -5.1942] | precise (excludes 0) |

### Model 2B (+SMAP Mediation — Primary Test of Expectation 1)
| Contrast | Estimate | 95% HUC-2 CI | Status |
|---|---|---|---|
| `storm_p75_vs_p25_dprob` | +0.5101 | [+0.4630, +0.5348] | precise (excludes 0) |
| `storm_p75_vs_p25_dlogmag` | +0.3772 | [+0.2818, +0.4425] | precise (excludes 0) |
| `storm_p75_vs_p25_dey` | +11.7773 | [+10.8311, +12.3386] | precise (excludes 0) |
| `storm_p75_vs_p25_pct_ey` | +1901.0761 | [+1104.1261, +2866.0424] | precise (excludes 0) |
| `dry_p90_vs_p10_dprob` | -0.0061 | [-0.0159, +0.0104] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_dlogmag` | -0.0030 | [-0.0203, +0.0196] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_dey` | -0.1751 | [-0.4368, +0.3738] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_pct_ey` | -1.8804 | [-4.7074, +3.9487] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dprob` | +0.0125 | [-0.0013, +0.0284] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dlogmag` | +0.0201 | [-0.0105, +0.0548] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_high_pet_dey` | +0.5218 | [+0.1377, +1.2204] | precise (excludes 0) |
| `dry_p90_vs_p10_high_pet_pct_ey` | +7.7883 | [+1.9193, +16.8608] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dprob` | -0.0258 | [-0.0417, -0.0064] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_dlogmag` | -0.0278 | [-0.0480, +0.0032] | inconclusive (crosses 0) |
| `dry_p90_vs_p10_low_pet_dey` | -1.0066 | [-1.3816, -0.3902] | precise (excludes 0) |
| `dry_p90_vs_p10_low_pet_pct_ey` | -8.1544 | [-11.1560, -3.2641] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dprob` | +0.0758 | [+0.0397, +0.1371] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dlogmag` | +0.0302 | [+0.0109, +0.0539] | precise (excludes 0) |
| `sm_wet80_vs_dry20_dey` | +2.4034 | [+1.4167, +4.2885] | precise (excludes 0) |
| `sm_wet80_vs_dry20_pct_ey` | +28.8016 | [+15.9818, +55.0513] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_dey` | +2.4410 | [+1.5129, +4.3642] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_dprob` | +0.0771 | [+0.0437, +0.1413] | precise (excludes 0) |
| `sm_wet_vs_dry_humid_pct_ey` | +29.2691 | [+17.4344, +57.4266] | precise (excludes 0) |
| `sm_wet_vs_dry_nonhumid_dey` | +1.2059 | [-2.9124, +7.3234] | inconclusive (crosses 0) |
| `sm_wet_vs_dry_nonhumid_dprob` | +0.0355 | [-0.0887, +0.2091] | inconclusive (crosses 0) |
| `sm_wet_vs_dry_nonhumid_pct_ey` | +14.1927 | [-29.2391, +145.0339] | inconclusive (crosses 0) |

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
- Leave-one-HUC2-out CV (14 folds): median OOS AUC 0.861 -> **0.866** (+SMAP)
