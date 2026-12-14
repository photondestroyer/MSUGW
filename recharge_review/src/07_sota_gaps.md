# Part 11. State of the art (as found, November 2026)

This is the picture from the searches run for this report. It is not exhaustive.

| Theme | Current position | Representative work | Not yet solved |
|---|---|---|---|
| Overview of remote sensing for groundwater | multi-sensor fusion is the stated direction | @adams2022; @lubczynski2024; @ferreira2026 | standard fusion and validation protocols |
| Observation-based global recharge | first-order control by aridity; large gap with global models | @moeck2020; @berghuijs2022; @berghuijs2024 | sparse data regions; focused and irrigated recharge |
| Global recharge from satellites plus models and ML | satellite inputs, soil physics model and ML ensemble | @soylu2026 | independent spatial validation; error budget |
| Hybrid physics and ML | constrained by discharge, storage anomalies and tower ET (conference abstract) | @xie2026 | peer-reviewed, openly validated product |
| High-resolution soil-moisture recharge | calibrated drainage inversion at about 1 km, one dense-well region | @dari2025 | transfer to other climates, soils, deep water tables |
| GRACE storage separation | criticised and screened more strictly | @getirana2025; @arifin2025; @arifin2026 | separating deep soil water from groundwater |
| GRACE reconstruction and downscaling | very active; physics constraints appearing (preprint) | @sarkar2026 | proof that fine detail is real |
| Resolution of gravity trends | refined processing reported to sharpen regional trends (check the published version) | [manuscript on NASA NTRS](https://ntrs.nasa.gov/citations/20260008519) | independent confirmation |
| Data assimilation | joint gravity and microwave assimilation | @li2019; @tangdamrongsub2020; @mehrnegar2023 | recharge itself unconstrained; non-closing budgets |
| Irrigation pumping from ET | field-scale tests against flow meters and reports | @ott2024; @zipper2024; @brookfield2024 | return flow and recharge under irrigation |
| Next missions | gravity continuity (2028) and a two-pair constellation concept | @gerdener2026 | observations do not exist yet |

**One-line summary:** inputs and storage products are improving quickly; **independent validation and honest identifiability of recharge itself** remain the bottleneck. Direct, large-scale measurement of diffuse recharge is still not possible [@soylu2026].

# Part 12. Gaps and candidate research ideas

These are **proposals by the compiler**. Their novelty has not been established; run a dedicated search for each before adopting it.

| # | Question | Why it could matter | Minimum test | Main risk |
|---|---|---|---|---|
| 1 | **Where on Earth can satellites constrain recharge at all?** Map signal-to-noise of P − ET against recharge, with correlated errors from product ensembles and triple collocation. | turns the Part 1.4 problem into a result; useful to every later study | predicted "resolvable" areas validate better than "unresolvable" ones at ground sites | error estimates themselves are uncertain |
| 2 | **Multi-scale constraint:** fine soil-moisture drainage and ET, forced to agree with GRACE storage at coarse scale and wells at points, with discharge and pumping explicit. | uses each sensor at its own resolution | withheld wells and regions; beat M1 and aridity baseline | discharge priors dominate the answer |
| 3 | **Differentiable water-balance model** trained on ET, soil moisture, storage and heads, never on modelled recharge. | learns parameters with mass conservation | chloride and lysimeter sites held out | non-uniqueness; compare with @xie2026 closely |
| 4 | **Satellite-informed lag:** link drainage pulses to well responses through transfer functions across water-table depths. | closes the gap between potential and actual recharge | predict timing at unseen wells | pumping signals contaminate hydrographs |
| 5 | **Irrigation return flow** from ET-based pumping, soil moisture and metered data. | recharge in the most stressed aquifers | metered subregions as truth for pumping, wells for storage | efficiency and return fraction unidentifiable together |
| 6 | **Which soil-moisture product bias matters?** Propagate product differences through *K(θ)* to recharge, and find rescaling that preserves flux. | a basic weakness of method M3 | compare in-situ network sites | may show the method fails (still publishable) |
| 7 | **Preregistered benchmark** of method families M1 to M5 on shared sites with public code. | the field lacks fair comparison | fixed thresholds before evaluation | large effort |

**Early novelty check.** For idea 1, one targeted web search found triple collocation applied to ET and precipitation products separately, but no study using those errors to map where the *P − ET* recharge signal exceeds noise. For idea 6, one search found studies of soil-parameter sensitivity, but none following the whole chain from satellite moisture bias to recharge. One search each is weak evidence; search citation databases properly before claiming a gap.

**How to choose.** A top-journal paper usually needs a *question that changes what others conclude*, not only a better map. Ideas 1 and 7 deliver general knowledge even if accuracy is poor. Idea 3 is the most crowded and fastest moving.

**Before investing, test each idea against:** What would falsify it? What is the trivial baseline? Which independent data decide it? What do we publish if the answer is negative?
