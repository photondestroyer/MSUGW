# Part 1. Basics: definitions and water balances

## 1.1 Why recharge matters

Groundwater supplies drinking and irrigation water and sustains rivers and ecosystems. It is under stress in many regions [@famiglietti2014; @wada2010]. A global compilation of well records found widespread rapid water-level declines, and also cases of recovery [@jasechko2024]. Many wells are shallow enough to be at risk of running dry if levels keep falling [@jasechko2021]. Only a small part of all groundwater is "modern" (recharged within about the last 50 years) [@gleeson2016]. Climate change alters recharge directly through rain and evaporation and indirectly through irrigation and land use [@taylor2013; @cuthbert2019a].

## 1.2 Core definitions

| Term | Meaning |
|---|---|
| **Aquifer** | Saturated rock or sediment that yields useful amounts of water [@freeze1979]. |
| **Unconfined aquifer** | Its upper surface is the water table; recharge can arrive from directly above. |
| **Confined aquifer** | Capped by a low-permeability layer; recharged mainly where it crops out or by leakage. |
| **Unsaturated (vadose) zone** | The ground between the surface and the water table; pores hold water and air. |
| **Infiltration** | Water entering the soil surface. **It is not recharge.** |
| **Deep drainage (percolation)** | Water leaving the bottom of the root zone downwards. It becomes recharge only if it reaches the water table. |
| **Recharge, R** | Water that reaches the saturated zone and adds to groundwater storage [@devries2002; @healy2010]. Units: depth per time (mm/yr). |
| **Potential recharge** | Water that could become recharge, usually estimated from surface or root-zone data. Satellite water balances give this. |
| **Actual recharge** | Water that did cross the water table, usually estimated from groundwater data. |
| **Net recharge** | Gross recharge minus water lost from the water table (evapotranspiration from shallow groundwater, seepage). Satellite P minus ET gives a *net* quantity. |
| **Diffuse recharge** | Spread over the landscape, from rain or irrigation through the soil. |
| **Focused recharge** | Concentrated below rivers, lakes, depressions or karst openings [@scanlon2006; @cuthbert2019b]. |
| **Mountain-front recharge** | Water from mountains entering adjacent basin aquifers. |
| **Return flow** | Part of applied irrigation water that drains back down. |
| **Specific yield, S~y~** | Water released per unit area per unit fall of the water table (dimensionless). |
| **Storage change, ΔS** | Change in water held in a store over a period. |
| **Anomaly** | A value minus its long-term mean. GRACE reports anomalies, not totals. |
| **Capture** | The extra inflow plus reduced outflow that pumping induces [@bredehoeft2002]. |

Three habits of thought separate strong papers from weak ones:

1. **Name the quantity.** Say whether you estimate potential, actual, net or gross recharge. Comparing different quantities is the most common hidden error.
2. **State the scales.** A recharge value belongs to an area and a period. A well gives a few hundred square metres to a few square kilometres; GRACE gives about a hundred thousand square kilometres or more [@scanlon2002].
3. **Recharge is not sustainable yield.** Pumping is balanced by capture and storage loss, not simply by natural recharge [@bredehoeft2002].

## 1.3 The water balances

All satellite methods are rearrangements of conservation of mass. Terms are depths per period (for example mm per month).

**(1) Land surface and root zone**

$$P + I = ET + Q_s + D + \Delta S_{rz}$$

*P* precipitation, *I* irrigation, *ET* evapotranspiration, *Q~s~* surface runoff, *D* deep drainage, *ΔS~rz~* root-zone storage change. Rearranged, $D = P + I - ET - Q_s - \Delta S_{rz}$. This is the route where ET and soil moisture are the primary variables.

**(2) Unsaturated zone below the roots**

$$R(t) = D(t - \tau) - \Delta S_{deep}$$

Water takes a travel time τ (days to centuries) to reach the water table. Over long periods and with stable land use, the average of *R* approaches the average of *D*. After land-use change in drylands this can fail for decades [@scanlon2006].

**(3) Aquifer**

$$\Delta S_{gw} = R - Q_{base} - ET_{gw} - Q_{pump} + Q_{lat,in} - Q_{lat,out}$$

**(4) Everything GRACE sees**

$$\Delta TWS = \Delta S_{snow} + \Delta S_{ice} + \Delta S_{canopy} + \Delta S_{surface} + \Delta S_{soil} + \Delta S_{gw}$$

> **The central identifiability problem.** Gravity gives the *net* change in storage. From equation (3), $R = \Delta S_{gw} + \text{(all outflows)} - \text{(lateral inflow)}$. A flat storage record can mean zero recharge, or large recharge matched by large discharge. GRACE alone cannot determine recharge; an independent estimate or assumption about discharge and pumping is always needed.

## 1.4 Orders of magnitude and a first error budget

In drylands recharge is often a few millimetres to a few tens of millimetres per year [@scanlon2006], while precipitation and ET are hundreds. Illustrative numbers (compiler's calculation): *P* = 500 mm/yr, *ET* = 450 mm/yr, so *P − ET* = 50 mm/yr. If *P* has a 5% error (25 mm) and *ET* a 10% error (45 mm), and the errors are independent,

$$\sigma_{P-ET} = \sqrt{25^2 + 45^2} \approx 51 \text{ mm/yr}.$$

The uncertainty is as large as the answer. **Every idea in this report should be judged by how it beats this problem:** longer averaging, stronger constraints, error cancellation, or working where recharge is large relative to errors.
