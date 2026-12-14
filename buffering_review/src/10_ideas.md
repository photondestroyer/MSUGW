# Part 15. New ideas and approaches

All are **proposals by the compiler**. "Novelty" states what a limited search showed; it is not proof. Search citation databases thoroughly before adopting any.

## Design principle: compare inside the footprint

Coarse drivers (rain, radiation, SMAP, gravity) are shared by all fine pixels inside one footprint. Contrast fine-resolution function between access and no-access pixels **within the same footprint and time**:

$$\Delta_{f}(t) = \bar F_{access,f}(t) - \bar F_{none,f}(t)$$

Shared weather and shared moisture error cancel; terrain, soil and vegetation differences remain and must be handled (your version 3 terrain-by-depth design is the natural companion).

## Idea 1. The stress-onset clock

**Question.** By how many days does groundwater access postpone water stress?

**Method.** Treat each dry spell *k* at place *i* as a time-to-event record. The clock starts at the last effective rain. The event is the first day that an ET stress measure falls below a fixed fraction of its wet value. If rain arrives first, the record is **censored**, not discarded. Estimate survival curves [@kaplanmeier1958] and a proportional-hazard model [@cox1972]

$$h_{ik}(t) = h_0(t)\,\exp(\gamma A_i + \beta' X_{ik}(t) + u_i)$$

and report the difference in restricted mean survival time up to a horizon τ [@royston2013], in days:

$$\Delta RMST(\tau) = \int_0^{\tau} \big[S_{access}(t) - S_{none}(t)\big]\,dt$$

**Why it matters.** Most dry spells end before stress appears. Averages over dry-downs discard or bias exactly those. Days of delay is a quantity ecologists and managers understand.

**Data.** Satellite soil moisture to define spells; daily or near-daily thermal ET or surface temperature for onset (monthly ET is too coarse); interval censoring for revisit gaps.

**Falsify.** No effect in wet-season spells, on bare or sealed land, or with a spatially shifted depth field.

**Novelty.** One targeted search found no survival analysis of satellite-observed drought stress onset.

## Idea 2. A gravity-closed water ledger

**Question.** How many millimetres did storage below the surface supply, where, with what uncertainty?

**Method.** For each pixel *p* in a gravity region *b* and dry window *w*, a latent subsidy $G_{pw} \ge 0$ with $\int(ET - P) \le S_{max,p} + G_{pw}$, constrained jointly by

$$\sum_p a_p \int (ET_p - P_p)\,dt + Q_{bw} = -\Delta TWS_{bw} + \varepsilon_{bw}$$

Estimate in a hierarchical Bayesian model with several ET and rain products, depth class as a prior, and error terms learned from product disagreement; closure methods exist for water budgets [@pan2012].

**Closest work.** Gravity-derived rooting storage [@zhao2025] and flux-based deficits [@stocker2023; @mccormick2021] estimate capacity or deficits; gravity has been used to *test* ET products [@zhao2025et]; gravity and soil moisture have been assimilated into a land model [@ghaneei2026]. One search found no joint, depth-attributed drought subsidy estimate. A side product here, a drought-time correction of ET products, may be publishable on its own.

**Honest test.** Report how much each pixel's posterior differs from its prior. **If gravity cannot move the allocation, say that fine-scale attribution is not identified.**

**Falsify.** Subsidy near zero in wet windows and where the water table is far below rooting depth (rock water excepted); withheld tower sites.

## Idea 3. The circularity audit

**Question.** How much of the "buffering" seen in satellite studies is built into the products?

**Method.** Write the input graph of every product; run one identical analysis across ET families; measure the structural part with the same model run with groundwater on and off [@hulsman2023]. Comparing GLEAM4, which includes groundwater access [@miralles2025], with an older version is a rough substitute only, because other things changed between versions. Report agreement only among products with disjoint inputs, and test year-to-year variation as in @zhao2025et.

**Why publishable.** It changes how others should read existing results, at low cost, whatever the outcome.

## Idea 4. A synthetic-truth benchmark

**Question.** Can any satellite method recover a known groundwater buffer at realistic noise?

**Method.** (1) Simulate a landscape with and without groundwater in an integrated land and groundwater model [@kollet2008; @mu2021; @maina2025], or first in a transparent bucket-plus-aquifer model you write. (2) Observe it as the satellites would: footprints, revisit, clouds, biases and random errors estimated by triple collocation [@mccoll2014]. (3) Run methods B2 to B5. (4) Score bias, false positives where there is no access, and the smallest detectable subsidy.

**Falsify.** If no method beats noise at realistic errors, that is the finding.

**Novelty.** One targeted search found no such benchmark for buffering metrics. Observing-system simulation is routine for new missions [@gerdener2026].

## Idea 5. The buffer fade curve

**Question.** Does groundwater buffering weaken as drought lengthens, as a model predicts [@mu2021]?

**Method.** Event study over many multi-year droughts since 2000:

$$F_{it} = \alpha_i + \lambda_{rt} + \sum_{m=-L}^{M} \gamma_m\,\big(\mathbb 1[\text{month } m \text{ of drought}] \times A_i\big) + \delta' C_{it} + \varepsilon_{it}$$

The path of $\gamma_m$ is the fade curve; months before onset ($m<0$) are placebos. Interact with depth, rooting strategy and storage decline.

**Why strong.** A clear hypothesis from the literature, tested on observations, with an informative result either way.

**Closest work.** Vegetation impacts of multi-year droughts have been compared across regions, with water-table depth proposed as an explanation [@ruijsch2025]. What would be new is the access contrast as a function of time since onset, with placebo months before onset. Read that paper closely first.

## Idea 6. Same place, falling water table

Track the drought response of one location as its water table drops, using long well records [@jasechko2024] and your depth data. Removes fixed site differences. **Overlaps your version 3 within-site design**; the addition would be global scope.

## Idea 7. Area versus water per field

For pumped buffering, total drought-period water use is area *A* times use per area *e*:

$$\Delta(Ae) = e_0\,\Delta A + A_0\,\Delta e + \Delta A\,\Delta e$$

Estimate the effect of thickness or depletion on each term. Motivated by your pilot.

**Novelty is limited.** Adaptation on both margins has been studied [@hornbeck2014; @deines2019], both margins have been estimated from Kansas field data [@hendricks2012], depletion effects on yields and planted area too [@mieno2023], and long-record irrigated ET variability [@zeng2023]. The possible addition is a satellite measurement of both margins by saturated thickness. Treat it as a follow-up to the pilot, not a flagship.

## Idea 8. Does function return when water returns?

In regions where gravity and wells show a large rebound, compare vegetation function with never-stressed controls using synthetic control [@abadie2010]. Extends evidence of non-recovery in runoff [@peterson2021] to ecosystems. Apply the five conditions of Part 9.4.

**Better source of sites.** Prefer recoveries caused by management (a new water source, pumping limits, artificial recharge), compiled by @jasechko2026, over recoveries caused by wet weather. A water table raised for non-weather reasons separates "water returned" from "weather improved", which is also what identification needs.

## Idea 9. Learning access depth

A differentiable ecohydrological model [@shen2023] that learns effective accessible storage from ET, soil moisture, storage and heads. **Run it on the synthetic benchmark first**; if it cannot recover a known depth, do not apply it to the world.

## Idea 10. The buffer and recovery trade-off

**Question.** Do ecosystems that are better protected *during* drought recover *more slowly* afterwards?

**Reasoning.** A larger buffer is a larger store drawn down, and a larger store takes longer to refill. A model found deeper groundwater circulation buffered low flows but prolonged recovery [@carroll2025]; ET recovery outlasted storage recovery in Italian catchments [@bruno2022]; deeper layers recover later than surface layers [@blank2025]; related trade-offs have been derived from water ages [@knighton2023]; groundwater droughts run longer where tables are deeper [@lenthall2026].

**Method.** For many drought events, estimate for each location the buffer (E1 or E2) and the recovery times of storage (gravity, wells) and of function (ET, canopy water). Model recovery time as a survival outcome (as in idea 1) on buffer size, controlling drought severity and post-drought rain:

$$h^{rec}_{ie}(t) = h_0(t)\,\exp(\phi\,\hat B_{ie} + \beta' Z_{ie}(t))$$

A trade-off predicts $\phi < 0$ for storage and tests whether it carries over to function.

**The obvious objection.** Part of this is arithmetic: a bigger deficit takes longer to refill at the same recharge rate. The scientific content is (1) whether the delay carries over to **ecosystem function**, and (2) whether recovery is slower or faster than refill arithmetic predicts. Build that arithmetic prediction, the deficit divided by the post-drought net input, as the baseline to beat.

**Falsify.** $\phi \ge 0$ after controlling severity and post-drought rain; or the relation appears equally where there is no access.

**Why strong.** It joins two quantities usually studied apart, can overturn the assumption that buffered means resilient, and uses ET, soil moisture and gravity together. **Hazards:** $\hat B$ is estimated, so propagate its error; both measures react to drought severity.

**Novelty.** One targeted search found indirect support and no direct test across ecosystems with satellite data. Read the five works above first.

## Comparison

| Idea | Estimand | Data readiness | Effort | Main risk | Payoff |
|---|---|---|---|---|---|
| 1 Stress clock | E3 | medium (daily thermal data) | medium | footprint and revisit | new, intuitive measure |
| 2 Gravity ledger | E1 | high | high | allocation not identified | global, uses GRACE centrally |
| 3 Circularity audit | all | high | low | seen as technical | corrects the literature |
| 4 Synthetic benchmark | all | none needed | medium | model realism | general method knowledge |
| 5 Fade curve | E1, E2 by duration | high | medium | confounding by drought severity | tests a mechanism |
| 6 Falling table | E5 | low to medium | medium | few usable sites | strong identification |
| 7 Margins | E2 | high (pilot data) | low | agriculture, not ecosystems | fast paper from existing work |
| 8 Rebound | E4 | medium | medium | composition change | answers reversibility |
| 9 Learned access | E1, E5 | medium | very high | non-uniqueness | ambitious |
| 10 Buffer and recovery | E1, E4 | medium to high | medium | severity confounds both | conceptual, could change conclusions |

**Suggested sequence (yours to decide):** first paper from **4 with 3** (can satellites see the buffer at all?); second, the scientific headline, from **5 and 10 together** (how long the buffer lasts and what it costs afterwards), using whichever estimator survives the benchmark, with **1** as the delay measure; **2** as the global synthesis. Idea 7 can be written quickly from pilot data. A cheap first check before any of these is the pilot-county test of ET year-to-year variation (Part 14.1).

## Hypotheses written to be disproved

| | Hypothesis | Rejected if |
|---|---|---|
| H1 | the subsidy rises as water-table depth falls below rooting depth plus capillary reach | no gradient, or the same gradient in wet periods |
| H2 | access delays stress onset | restricted mean difference includes zero, or appears in negative controls |
| H3 | the subsidy declines with drought duration | flat or rising fade curve |
| H4 | water-table decline reduces the subsidy at the same place | no within-place relation |
| H5 | function returns after storage rebounds | persistent gap meeting the Part 9.4 conditions |
| H6 | larger buffers go with slower recovery of storage and function | recovery hazard unrelated to, or rising with, buffer size after controls |
