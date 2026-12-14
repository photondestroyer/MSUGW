# Part 2. Making "buffering" measurable

## 2.1 The counterfactual

Let *F* be a function of the ecosystem (ET, transpiration, photosynthesis, canopy water) at place *i* and time *t*, under weather *X*. The buffer is

$$B_{it} = F_{it}(\text{with groundwater access}) - F_{it}(\text{access removed}\mid \text{same } X_{it})$$

Only one of the two terms is ever observed. This is the basic problem of causal inference [@holland1986]. **Every method in Part 6 is a different way of guessing the missing term**, and its assumption is the weakest link of the paper.

## 2.2 Five estimands

An *estimand* is the exact quantity a study estimates. Choose it before choosing data.

| | Estimand | Definition | Unit | Natural data |
|---|---|---|---|---|
| **E1** | Subsidy | $\int_{drought} B_{it}\,dt$ for ET | mm | ET, rain, soil moisture |
| **E2** | Damping of drought sensitivity | $\gamma = \beta_{access} - \beta_{none}$, with $\beta = \partial F / \partial D$ and *D* a drought deficit | function per mm | ET or SIF panels |
| **E3** | Delay of stress | $\Delta T = T_{stress}^{access} - T_{stress}^{none}$ after the last effective rain | days | soil moisture, ET, temperature |
| **E4** | Resistance and recovery | ratios of function before, during and after drought, compared between access classes [@lloret2011] | dimensionless | long records |
| **E5** | Failure depth | depth or storage $z^*$ at which E1 to E3 fall below a stated smallest effect | m | wells plus any of the above |

A sustainability quantity builds on these: **buffer lifetime**, the usable storage above $z^*$ divided by the drought-time rate of loss.

**E2 as a regression** (the form your pilot used, there with saturated thickness):

$$F_{it} = \alpha_i + \lambda_{rt} + \beta D_{it} + \gamma\,(D_{it} \times A_i) + \delta' C_{it} + \varepsilon_{it}$$

with place effects $\alpha_i$, region-by-year effects $\lambda_{rt}$, access measure $A_i$ and controls $C_{it}$. $\gamma$ is causal only if nothing else that varies with $A_i$ also changes the drought response.

## 2.3 The water-ledger bound: what mass balance alone can prove

Over a dry window from $t_0$ to $t_1$,

$$\int ET\,dt = \int (P + I)\,dt - \int (Q + D)\,dt + \underbrace{\Delta W_{soil}}_{\text{soil water used}} + G$$

where $G$ is water supplied from below the soil (deep unsaturated zone, rock, groundwater) or from the side. Since runoff $Q$ and drainage $D$ cannot be negative, and soil can release at most its available capacity $S_{max}$:

$$G + \int I\,dt \;\ge\; L = \int (ET - P)\,dt - S_{max}$$

If $L > 0$, rain and the soil store cannot explain the ET. This is the logic behind satellite estimates of root-zone storage capacity [@gao2014; @wangerlandsson2016] and of plant use of bedrock water [@mccormick2021].

**Worked error budget (compiler's illustration).** A 90-day dry window with ET of 400 mm known to 10% (40 mm) and a soil capacity of 150 mm known to 50% (75 mm), errors independent and rain error neglected:

$$\sigma_L \approx \sqrt{40^2 + 75^2} = 85 \text{ mm}$$

So only subsidies well above roughly 170 mm (two standard errors) are detectable at a single pixel, and **soil capacity, not ET, dominates.** Satellite soil-moisture drawdown can shrink that term for the surface layer; it cannot see the whole root zone.

$L > 0$ shows *extra storage*, not groundwater. Attribution needs depth to water within reach, a water-table response, or isotopes.

## 2.4 The causal diagram, and the controls that destroy the answer

```
C = climate, terrain, geology
Z = depth to water
M = root-zone moisture, vegetation type, leaf area
F = function (ET, photosynthesis, canopy water)

     C ───────► Z ───────► M ───────► F
     │          │                     ▲
     │          └──── direct uptake ──┤
     └────────────────────────────────┘
```

- Climate, terrain and geology are **confounders**: control them.
- Root-zone moisture, vegetation type, leaf area and greenness are **mediators**: groundwater changes them, and through them changes function. Adjusting for them removes part of the effect and can create bias [@rosenbaum1984; @pearl2009; @cinelli2022].

> **A warning for the residual method.** Your research plan defines the signal as observed function minus a prediction from precipitation, *root-zone soil moisture*, temperature, vapour pressure deficit, radiation and *plant functional type*. If groundwater raises root-zone moisture or decides vegetation type, that prediction already contains part of the buffer, and the residual **understates** it. Two defensible options: (1) predict from weather only, training on places with no access (the direction of your version 3 plan); or (2) estimate and report separately the *direct* effect (holding mediators) and the *total* effect, with the stronger assumptions the direct effect needs.
