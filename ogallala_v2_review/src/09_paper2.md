# Part 10. Implementing Paper 2: the effect of access, and its sustainability

## 10.0 The causal skills to master first

| Skill | Core idea | Reading |
|---|---|---|
| potential outcomes | only one of "with access" and "without" is seen | @holland1986 |
| confounder, mediator, collider | control causes of both; do not control consequences | @rosenbaum1984; @pearl2009; @cinelli2022 |
| overlap | compare only where both kinds of land exist | @crump2009 |
| matching and propensity | rebuild comparable groups | @rosenbaum1983; @stuart2010 |
| doubly robust and double machine learning | correct if either model is right; cross-fit | @kennedy2017; @chernozhukov2018 |
| effects that differ by place | causal forests | @wager2018; @athey2019 |
| spatial dependence | neighbours are not independent evidence | @conley1999; @cameron2015 |
| spatial confounding | an unmeasured smooth cause mimics an effect | @paciorek2010; @dupont2022 |

Quasi-experimental thinking in ecology is introduced by @butsic2017, and panel models of weather impacts by @dell2014 and @blanc2017.

**Step numbers.** Version 3 renumbers the end of Paper 2: its P2.6 is a new study of irrigated land, P2.7 the robustness battery and P2.8 the water balance. Headings below follow revision 2.

**v3 rule worth adopting everywhere:** compute the smallest detectable effect before a design touches outcomes, and report a design as uninformative if it cannot see a plausible effect.

## 10.1 P2.1 Exposure at event onset

**Master.** Rooting depth and its link to the water table [@fan2017; @stocker2023]; error in a continuous exposure [@fuller1987]; misclassification of a yes/no exposure, which usually pulls effects toward zero when unrelated to the outcome and can push either way otherwise.

**Change.**

- **v3:** depth comes from wells (a measured block lies within 5 km of a well measured within two years), onset depth is the last spring value, effects are averaged over 50 simulated depth fields, and access is defined by fixed depth classes. Rooting-depth maps are **not** used, because the global product was derived using water-table depth [@fan2017].
- **Checked:** the map alone has errors of several metres even where water is shallow (Part 1.4), against revision 2's 2 m access margin.

## 10.2 P2.2 Design A: matching inside climate strata

**Failure modes.** Shallow and deep clusters barely overlap in climate (revision 2's own Table 4); terrain differs wherever depth differs; matching variables that access has changed.

**Change.** **v3:** pre-event function is not a matching variable, and vegetation type is handled with two estimands (total effect, and effect among the same type), because access shapes both.

## 10.3 P2.3 Design B: terrain and boundaries

**Master.** Regression discontinuity [@imbens2008] and its geographic form [@keele2015].

**The core threat.** A geological or terrain boundary changes several things at once (soil, land use, surface water), so a jump in function cannot be assigned to depth alone.

**Change.** **v3** replaces the alluvial-edge discontinuity with a terrain-by-depth design: the valley-minus-upland difference, compared between valleys that reach groundwater and dry valleys. It is the strongest idea in either plan: terrain effects common to all valleys cancel.

## 10.4 P2.4 Design C: difference-in-differences across droughts

$$F_{it} = \alpha_i + \lambda_{st} + \gamma\,(A_i \times D_{t}) + \delta' C_{it} + \varepsilon_{it}$$

$\gamma$ is the difference in drought response between exposed and unexposed land. It needs **parallel drought responses**: without access, both groups would have changed alike. Persistent exposure is never switched on, so this cannot be shown directly.

**Master.**

- Pitfalls of two-way fixed effects when effects differ between groups and periods [@goodmanbacon2021; @dechaisemartin2020; @sun2021], and estimators for multiple periods [@callaway2021].
- Pre-trend tests often have low power, and screening on them distorts estimates [@roth2022]. Report how large a violation would overturn the result [@rambachan2023].
- Synthetic control [@abadie2010], its generalised form [@xu2017] and synthetic difference-in-differences [@arkhangelsky2021].

**Change.** **v3:** reports the estimate under violations of parallel trends as large as the pre-onset periods allow [@rambachan2023; @roth2022], and adds a within-block comparison of the 2011 to 2013 and 2020 to 2023 droughts against change in spring depth, noting that few shallow wells changed much.

## 10.5 P2.5 Design D: the Sheridan-6 management experiment

**Prior estimates.** Irrigators adapted to the restriction mainly through how much water they applied [@drysdale2018; @deines2019]. A 2024 perspective reports that the irrigator-led effort cut groundwater use by 25% and slowed depletion by 65% while maintaining incomes [@ordunaalegria2024] (search summary). Your measured ET excess adds a physical check of *consumption*, which can fall by less than pumping.

**Master.** Inference with one or very few treated areas [@conley2011]; synthetic control with placebo areas [@abadie2010]; spillovers and anticipation.

**Failure modes.** Standard errors that treat thousands of pixels as independent evidence about **one** policy; a self-selected district; neighbouring land that changes behaviour too.

**Change.**

- **v3:** keeps the comparison with a matched ring and applies the parallel-trend sensitivity analysis to 2008 to 2012, noting that this leaves five years before the policy and that Kansas well records after 2016 are thin in the current file.
- **Open (as far as found):** state the inference by placebo districts: how unusual is the Sheridan-6 change among many pretend districts drawn nearby?

## 10.6 P2.6 Robustness

**Master.** Negative controls [@lipsitch2010]; how strong an unmeasured confounder must be [@vanderweele2017]; false discovery rate [@benjamini1995]; preregistration [@nosek2018].

**Change.** **v3** specifies a pre-registered battery that includes a negative-control exposure and **shifted-exposure randomisation**: the depth field is moved by 20 to 100 km, 500 times, and the real estimate must lie beyond the 97.5th percentile. A depth field that no longer matches the ground should show no effect; if it does, spatial structure is posing as causation.

## 10.6b Irrigated land and its limit (new in v3)

v3 adds a step asking how the drought increment of irrigation excess depends on **saturated thickness**, across and within fields, with pumping in drought as the first-stage check and wet years as a placebo. Saturated thickness is to irrigated land what depth to water is to natural vegetation, and well capacity limits drought pumping [@foster2015]. **Your aquifer-thickness pilot is directly relevant to this step** (Part 15.4).

## 10.7 P2.7, replaced by v3's P2.8: sustainability

For a unit of area *A* in year *y*:

$$S_y\,A\,\Delta h_y = N_y - U_y$$

with water-level change $\Delta h$, consumptive groundwater use *U* and net inflow *N*. Regressing $\Delta h$ on *U* estimates specific yield and net inflow, as shown with reported pumping [@butler2016]; the drivers of Kansas declines are analysed by @whittemore2016.

**Change.** **v3** adopts this balance with gates on specific yield, lateral flow and surface water, and class probabilities.

**Master.** Specific yield grids [@cederstrand1998]; renewability as a property of use [@cuthbert2023]; sustainability from storage [@thomas2017]; depletion reviews [@bierkens2019]; High Plains recharge and its delays [@scanlon2012; @gurdak2010; @mcmahon2006].

**Open.** Net inflow measured today can include water that left the surface long ago: chemical tracers show long transit times through thick unsaturated zones under High Plains land [@mcmahon2006]. A unit called sustainable on a short record may be living on past drainage, and the intercept may not stay constant. Report it as *current* net inflow and do not project it without that caveat.
