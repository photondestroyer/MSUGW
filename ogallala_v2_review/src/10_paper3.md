# Part 11. Implementing Paper 3: thresholds, recovery and mechanism

Version 3 details Papers 1 and 2 only. **The points in this part are Open unless marked otherwise**, and they are the compiler's reasoning supported by the cited methods.

## 11.1 P3.1 Response curves and threshold tests

**Master.** Ecological thresholds and how to identify them [@andersen2009; @groffman2006]; regime shifts [@scheffer2001]; segmented regression with an unknown break [@muggeo2003; @toms2003]; shape-constrained smooths [@pya2015]; leave-one-out comparison [@vehtari2017]. A California study derived groundwater-depth targets for dependent vegetation from long Landsat and well records [@rohde2024b].

**Failure 1: error in depth turns a step into a slope.** If the true response is $g(z)$ but depth is observed as $z^* = z + u$, the fitted curve estimates

$$E[F \mid z^*] = \int g(z)\,p(z \mid z^*)\,dz$$

a **smoothed** version of *g* (when the depth error tells nothing more about function once true depth is known). A sharp threshold will then lose to a smooth model for reasons that have nothing to do with ecology. Segmented regression with errors in the predictor has methods of its own [@kuchenhoff1997], as do Bayesian change points with covariate error [@gossl2001]. Revision 2 asks the synthetic harness to recover a break within ±1 m; with a map error of 5.2 m even in the shallowest well class (Part 1.4), run that test **with realistic depth error**, then set the tolerance from what it achieves.

**v3** already states that exposure error flattens a response curve and moves a threshold. For Paper 2 it takes depth from wells, aims for a leave-one-well-out error of at most 3 m for shallow wells (still above ±1 m) and averages over 50 simulated depth fields. What remains **Open** is carrying this into Paper 3's break-recovery test and model comparison.

**Failure 2: the model comparison is optimistic.** Leaving out one point of spatially dependent data leaves its neighbours in. Use leave-landscape-out [@roberts2017; @ploton2020]. The standard error of a leave-one-out difference can itself be unreliable when models predict similarly or samples are small [@sivula2020], which is exactly the case where the "two standard errors" rule decides.

**Failure 3: mixtures.** Many plants with different thresholds average to a smooth curve. A smooth pixel-level result does not show that no species has a threshold. State the level of the claim.

**Gate to add.** Before fitting real data, simulate a step and a smooth curve with your sample size, depth errors and spatial correlation, and report how often each is chosen when it is true.

## 11.2 P3.2 Distance to failure

**Master.** Propagation of threshold and depth uncertainty; extrapolating water-level trends [@butler2016; @haacker2016]; validation by hindcast.

**Failure modes.** "Years to threshold" assumes today's pumping and recharge continue. Present it as a scenario with an interval that can include "never".

## 11.3 P3.3 Rebound selection

**Failure modes.** Choosing clusters because water rose selects wet years and measurement noise. A rise caused by wet weather confounds "water returned" with "weather improved".

**Better.** Prefer recoveries with a non-weather cause; a recent compilation lists recoveries after interventions [@jasechko2026]. v3 notes mapped uplands where water levels rose by 10 feet or more; check the cause of each before using it. Rapid declines and some recoveries are documented globally [@jasechko2024].

## 11.4 P3.4 Function against water level: hysteresis or delay?

A loop in a plot of function against water level appears whenever function responds late, even if there is only one equilibrium. For

$$F(t) = a + b \int_0^{\infty} k(\tau)\, W(t-\tau)\,d\tau + \varepsilon(t)$$

with any delay kernel *k* that is not instantaneous, the path of *F* against *W* is generally open during a fall and rise.

**Master.** Hysteresis indices built for hydrological events [@zuecco2016]; alternative stable states and the evidence needed for them [@beisner2003; @schroder2005].

**Test to add.** Fit the linear lag model above first. Claim hysteresis of the ecological kind only if the observed loop exceeds the range produced by the fitted lag model on the same water-level path. Revision 2 asks that the loop index differ from zero and that control land show no loop. Control land that does not depend on the water table can show none, so delay on dependent land could pass both checks.

## 11.5 P3.5 Recovery time and early-warning indicators

**Master.** Recovery times after drought [@schwalm2017]; drought legacies [@anderegg2015]; lag-one autocorrelation and variance [@scheffer2009; @dakos2012]; satellite applications [@verbesselt2016; @smith2022; @forzieri2022]; non-recovery of catchments [@peterson2021] and shifts in rain-runoff behaviour [@saft2015].

**Failure mode.** Changes in the number and type of sensors change noise and autocorrelation on their own [@smith2023]. Your Landsat record changes instruments between the 2012 drought and the later wet years (v3). Restrict indicators to one consistent regime, or model the change.

## 11.6 P3.6 Which signal declines first?

**Master.** Change-point detection [@zhao2019; @killick2012]; wavelet coherence [@grinsted2004]; directed information and causal discovery [@ruddell2009; @runge2019; @runge2019p]; the limits of space-for-time substitution [@blois2013; @damgaard2019]. Satellite work argues that plant physiology often responds before canopy structure [@li2023].

**Failure: a noisier signal looks later.** For a detector that accumulates evidence of a mean shift of size $\delta$ in noise of standard deviation $\sigma$, the typical delay before the alarm grows roughly as

$$E[\text{delay}] \approx \frac{2h\,\sigma^2}{\delta^2}$$

observations, where *h* is the alarm threshold on the log-likelihood-ratio scale (a textbook sequential-analysis approximation for large *h*, a known shift and independent Gaussian noise). **Halving the signal-to-noise ratio roughly quadruples the delay.** Solar-induced fluorescence soundings, thermal ET, microwave optical depth and optical indices differ in noise, revisit and gaps, so an apparent order of decline can be produced by the sensors alone. A monthly step also cannot resolve lags of a few weeks.

**Test to add.** Feed the harness signals that all decline **at the same moment**, each with its own noise, sampling and gaps. The lags it reports are the instrument's lags. Report real lags relative to them, or do not report an order.

## 11.7 P3.7 Plant hydraulic strategy from microwave canopy water

**Master.** Ecosystem isohydricity from vegetation optical depth [@koningsgentine2017; @konings2019]; optical depth responds to both water potential and biomass [@momen2017]; regulation of plant water transport [@martinezvilalta2014].

**Failure modes.** Isohydric or anisohydric behaviour depends on the environment as much as on the plant [@hochberg2018; @martinezvilalta2017]; a 9 km cell mixes crops, grass and trees; irrigation changes the soil water the method assumes.

**Consequence.** Treat H3.3 as a statement about **footprints and conditions**, not species traits.

## 11.8 P3.8 Decoupling against distance to failure

Both axes are estimates with errors, and the decoupling metric combines several noisy lags. Register one primary metric, propagate both uncertainties, and apply the same simulated-null approach as in 11.4 and 11.6.

## 11.9 What a reviewer will ask about Paper 3

| Question | Answer you need ready |
|---|---|
| could depth error alone produce your smooth or sharp result? | the simulation of 11.1 |
| could delay alone produce your loops? | the lag-model null of 11.4 |
| could sensor noise alone produce your order of decline? | the same-moment test of 11.6 |
| how many independent places support each claim? | counts of landscapes and events, not pixels |
