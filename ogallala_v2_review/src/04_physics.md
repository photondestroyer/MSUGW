# Part 4. How vegetation uses water

## 4.1 Demand, supply and two regimes

Evapotranspiration (ET) is soil evaporation, plant transpiration and evaporation of intercepted rain. It is limited either by **energy** (enough water; ET follows radiation and dryness of the air) or by **water** (ET follows soil moisture) [@seneviratne2010]. The switch happens near a **critical soil moisture** $\theta_c$:

$$ET = PET \cdot \beta(\theta), \qquad \beta(\theta) = \min\left(1,\ \max\left(0,\ \frac{\theta - \theta_w}{\theta_c - \theta_w}\right)\right)$$

where *PET* is potential ET and $\theta_w$ the content at which uptake stops [@allen1998]. The energy view uses the **evaporative fraction** $EF = \lambda E / (R_n - G)$.

**With groundwater access** supply has a second source that does not decline with surface moisture:

$$ET = \min\Big(PET,\ \ S_{soil}(\theta) + S_{gw}(z, \text{roots, soil})\Big)$$

This simple form (compiler's) gives three satellite-visible signatures of access: ET that falls later or less during a dry-down; a weaker slope of ET against surface moisture; and an apparent critical moisture shifted downwards.

## 4.2 Dry-downs: the natural experiment inside every dry spell

After rain, surface moisture decays, often close to exponentially:

$$\theta(t) = \theta_{min} + A\, e^{-t/\tau}$$

Satellite dry-downs have been analysed globally for loss timescales [@mccoll2017; @akbar2018], for plant uptake pulses [@feldman2018] and for critical thresholds of water stress. One global analysis of dry-downs reports an average critical surface soil moisture of 0.19 m³/m³, from 0.12 in arid to 0.26 in humid ecosystems, controlled mainly by aridity, leaf area and soil texture, with models overestimating it in dry places and underestimating it in wet ones [@fu2024]. Atmospheric dryness also suppresses photosynthesis across a wide range of soil water deficits [@fu2022], and prolonged extremes of evaporative demand are being studied as a hazard of their own [@kukal2025], so **demand must be separated from water supply**.

Surface satellites sense only about the top 5 cm. A dry surface with sustained ET is *evidence of deeper supply*, not of groundwater.

## 4.3 Roots

Maximum rooting depth differs greatly between vegetation types [@canadell1996; @schenk2002]. At large scales rooting depth follows hydrology: shallow where soils are waterlogged, deeper in well-drained uplands, reaching toward the water table where possible [@fan2017]. Rooting depth is therefore partly a *result* of water access (Part 7.4).

## 4.4 Where the water actually comes from

- Stable isotopes show that some streamside trees ignore the stream and use deeper water [@dawson1991].
- A global isotope meta-analysis quantified how common and how large groundwater use is [@evaristo2017], and another its share of transpiration [@barbeta2017].
- A global model analysis traced the water taken up by plants to the time and place it entered the ground, showing the roles of past rain and groundwater [@miguezmacho2021].
- Woody vegetation in many places uses water held in bedrock [@mccormick2021; @rempe2018].

## 4.5 Why species respond differently

Plants close stomata early (conserving water, risking carbon shortage) or late (keeping photosynthesis, risking hydraulic failure). Most forest species operate with narrow hydraulic safety margins [@choat2012]. Ecosystem-scale strategy can be estimated from satellite microwave data [@koningsgentine2017]. Two ecosystems with identical water access may therefore respond differently.

# Part 5. Groundwater physics you need

## 5.1 Capillary rise

Steady upward flow from a water table falls steeply as depth increases, faster in coarse soils [@gardner1958]. With roots, the **extinction depth** depends on both soil and land cover [@shah2007]. Roots add reach; capillary rise adds more in fine soils.

## 5.2 Measuring groundwater use on the ground

**White's method** uses the daily saw-tooth of a shallow water table [@white1932]:

$$ET_{gw} = S_y\,(24\,r + \Delta s)$$

where *r* is the night-time recovery rate per hour, $\Delta s$ the net **fall** of the water table over the day (negative if it rose) and $S_y$ the specific yield. Its assumptions have been tested with saturated-unsaturated flow models; the choice of specific yield dominates the error [@loheide2005]. It is the cheapest direct validation you can build from existing logger wells.

## 5.3 Depth, thickness, storage and flux

| Variable | Governs | Wrong use |
|---|---|---|
| Depth to water | root and capillary access (pathway A) | treating it as water supply to wells |
| Saturated thickness | well yield, pumping lifetime (pathway C) [@foster2014] | treating it as root access |
| Storage change | how long a supply lasts | reading local access from basin totals |
| Lateral flow and discharge | valley and wetland subsidy (pathway B) | ignoring where the water came from |

Aquifer decline in the High Plains has been reconstructed from before development [@haacker2016]; pumping and water-level records allow an aquifer's future to be assessed [@butler2016].

## 5.4 Memory, renewability and mining

Groundwater responds to climate with delays from months to millennia [@cuthbert2019a]. A useful definition: groundwater **use** is renewable when levels and quality can reach a new dynamic equilibrium on human time scales. Renewability is a property of the use, not of the aquifer, and is narrower than sustainability [@cuthbert2023]. Non-renewable use and depletion are reviewed by @bierkens2019. A buffer drawn from such water is real today and temporary. **Use this definition for your plan's sustainability classes.**

## 5.5 What integrated models teach

Models that solve surface and subsurface flow together show that lateral groundwater flow changes how ET splits between transpiration and evaporation [@maxwell2016; @kollet2008], and that warming-driven ET can draw down groundwater across the United States [@condon2020]. Land-surface models are increasingly coupled to groundwater models [@maina2025]. Models give the counterfactual that observations cannot, at the price of their assumptions.
