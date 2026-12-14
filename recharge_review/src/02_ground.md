# Part 2. Ground-based methods (your future validation data)

Learn these before the satellite methods: reviewers will ask what you validated against. The standard guides are @scanlon2002 and @healy2010. Use more than one method, because each has different assumptions [@scanlon2002; @devries2002].

| Method | Estimates | Space and time scale | Main assumption or weakness |
|---|---|---|---|
| **Water-table fluctuation (WTF)** [@healycook2002; @crosbie2005] | actual recharge from water-level rises, $R = S_y \, \Delta h / \Delta t$ | around the well; events to years | S~y~ is poorly known and the error passes straight into R; pumping and pressure effects mimic rises; shallow unconfined aquifers only |
| **Chloride mass balance (CMB)** [@wood1999] | long-term mean, $R = P \, Cl_P / Cl_{gw}$ | catchment of the sample; centuries to millennia | rain is the only chloride source; steady state; runoff negligible or measured |
| **Environmental tracers** (tritium, CFCs, carbon-14, stable isotopes) [@scanlon2002; @jasechko2014] | water age, rate or season of recharge | point to aquifer; years to millennia | needs a flow model to turn ages into rates |
| **Lysimeters** | drainage measured directly | a few square metres | tiny footprint; expensive; few sites |
| **Unsaturated-zone methods** (zero-flux plane, Darcy flux, profile tracers) [@scanlon2002] | drainage at depth | point | needs soil hydraulic properties; spatially variable |
| **Baseflow separation** [@arnold1999] | recharge discharged to streams | catchment; years | misses pumping, deep flow and groundwater ET |
| **Time-series (transfer-function) models** [@collenteur2019; @collenteur2021] | recharge inferred from head response to weather | well; daily to decades | model structure and noise assumptions |
| **Groundwater flow model calibration** [@freeze1979] | spatial recharge consistent with heads and flows | aquifer | recharge trades off against transmissivity unless flux data constrain it |

Key idea for validation: **WTF** is the natural partner of satellite storage data (both see storage change), while **CMB** is the natural partner of long-term mean P minus ET (both are long averages).

# Part 3. Water below the surface: the physics you need

## 3.1 State variables

- **Volumetric water content θ** (m³/m³): what soil-moisture sensors report.
- **Porosity θ~s~**, **residual content θ~r~**; **field capacity**: content after rapid drainage ends (a useful but loosely defined threshold); **wilting point**: below it plants cannot extract water [@allen1998].
- **Matric head ψ** (negative in unsaturated soil) and **hydraulic conductivity K(θ)**, which falls by orders of magnitude as soil dries.

## 3.2 Richards equation

Combining Darcy's law with mass conservation gives [@richards1931], for vertical flow with depth *z* positive downward:

$$\frac{\partial \theta}{\partial t} = \frac{\partial}{\partial z}\left[ K(\theta)\left(\frac{\partial \psi}{\partial z} - 1\right)\right] - S_{root}(z,t)$$

The van Genuchten function [@vangenuchten1980] (with Mualem's conductivity model) is the usual closure:

$$S_e = \frac{\theta - \theta_r}{\theta_s - \theta_r}, \qquad K(S_e) = K_s \, S_e^{1/2}\left[1 - \left(1 - S_e^{1/m}\right)^m\right]^2$$

## 3.3 The shortcut behind most satellite drainage estimates

Deep in the profile, where the matric gradient is small, flow is driven by gravity alone (**unit-gradient assumption**):

$$D \approx K(\theta)$$

So a soil-moisture series plus *K(θ)* gives a drainage series. It is simple and fragile: *K* is so steep in θ that a small moisture bias or a wrong soil parameter changes *D* by a large factor. Satellites also see only the top few centimetres, not the depth where this assumption holds.

## 3.4 Bucket models and the root zone

The practical alternative is a daily "tipping bucket": add rain and irrigation, remove runoff and ET, and drain what exceeds storage capacity. FAO-56 gives the standard soil-water-balance accounting for crops [@allen1998]. Its main uncertain parameter, storage capacity (rooting depth times available water), strongly controls modelled drainage.

## 3.5 Controls on recharge

Climate (especially aridity and seasonality), vegetation and rooting depth, soil texture, topography, water-table depth and geology. A global analysis separates the roles of vegetation, climate and soils [@kimjackson2012]. In deserts with native deep-rooted vegetation, diffuse recharge may be nearly zero while focused recharge dominates; clearing land for crops can switch diffuse recharge on [@scanlon2006].

## 3.6 Travel time to the water table

Drainage leaving the root zone arrives later, after a lag set by the thickness of the unsaturated zone, the drainage rate and soil properties. For the semi-arid but sandy Nebraska Sand Hills, a kinematic-wave approximation of Richards' equation gave a mean lag of about five years [@rossman2014]; in finer soils and deeper profiles it can be far longer. Compare satellite drainage with water-table data only after estimating this lag.
