# Part 7. From "buffering" to a testable quantity

## 7.1 The counterfactual

For a function *F* (ET, photosynthesis, canopy water) at place *i* and month *t* under weather *X*:

$$B_{it} = F_{it}(\text{with the extra water}) - F_{it}(\text{without it} \mid \text{same } X_{it})$$

Only one term is observed [@holland1986]. Paper 1 predicts the missing term with a model; Paper 2 borrows it from other land or other times. **Each method is only as good as its assumption about that missing term.**

## 7.2 Five quantities and where the plan estimates them

| | Quantity | Definition | Unit | In the plan |
|---|---|---|---|---|
| E1 | subsidy | ET excess summed over a drought | mm | P1.4 and P1.7 |
| E2 | weaker drought response | difference in drought sensitivity between exposed and unexposed land | function per unit deficit | P2.2 to P2.4 |
| E3 | delay | later onset of stress after the last effective rain | days | **absent** (Part 14, idea 3) |
| E4 | resistance and recovery | function during and after relative to before [@lloret2011] | ratio or time | P2 outcomes, P3.3 to P3.5 |
| E5 | failure depth | depth at which E1 or E2 falls below a stated smallest effect | m | P3.1 and P3.2 |

Revision 2's main outcome is a unitless **subsidy index** combining several signals. It is good for detection and weak for reporting: a reader cannot say how much water or how many days it means. Report E1 in millimetres beside it (compiler's advice).

## 7.3 What mass balance alone can show

Over a dry window,

$$G + I \;\ge\; L = \int (ET - P)\,dt - S_{max}$$

where *G* is water from below the soil or from the side, *I* irrigation and $S_{max}$ the root-zone capacity [@gao2014; @wangerlandsson2016; @stocker2023]. If $L>0$, rain and the soil store cannot explain the ET. This is v3's estimator A.

**Illustration (compiler's).** ET of 400 mm known to 10% and a capacity of 150 mm known to 50%, errors independent and rain error neglected:

$$\sigma_L \approx \sqrt{40^2 + 75^2} = 85\ \text{mm}$$

so only excess well above about 170 mm is detectable at one pixel, and **soil capacity, not ET, dominates the error**. $L>0$ still does not say whether the water is groundwater, rock water [@mccormick2021] or irrigation.

## 7.4 The causal diagram

```
C = climate, terrain, geology      M = root-zone water, vegetation type,
Z = depth to water                     recent greenness
F = function (ET, photosynthesis)

     C ───────► Z ───────► M ───────► F
     │          │                     ▲
     │          └──── direct uptake ──┤
     └────────────────────────────────┘
```

- **Confounders** (climate, terrain, geology) cause both depth and function: control them.
- **Mediators** (root-zone water, vegetation type, greenness that persists) are changed by access: controlling them removes part of the effect and can add bias [@rosenbaum1984; @pearl2009; @cinelli2022].

v3 applies this to vegetation type (two estimands), to pre-drought function (not matched on) and to recent greenness (tested by ablation). Apply the same question to every new input: **could groundwater have changed it?**

## 7.5 One sentence per paper

Write these before any code, and change them only with a dated note.

> Paper 1 estimates, for each month from 2008, the amount by which ET exceeds what rain-only vegetation of the same class would do, where the model is supported.
>
> Paper 2 estimates the difference in drought response between land whose water table is within reach and land where it is not, among land comparable in climate and terrain.
>
> Paper 3 estimates the depth range over which that difference disappears, with the probability that the data can distinguish a sharp from a gradual loss.
