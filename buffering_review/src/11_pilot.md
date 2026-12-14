# Part 16. Regional pilot implementation

## 16.1 What a good pilot region needs

A range of depth to water over short distances; little irrigation (to isolate natural pathways); repeated droughts; ground ET with and without access; wells; clear skies; and, for storage tests, an area large enough for gravity. **No single region has all of these**, so use a nested design.

## 16.2 Options

| | A. Upper San Pedro, Arizona | B. Nebraska Sand Hills | C. South-east Australia | D. California |
|---|---|---|---|---|
| Access gradient | riparian to upland | wet interdune meadows to dry dunes | basin-wide depth range | many settings |
| Ground ET | riparian flux towers (for example US-CMW, US-LS1; check availability) [@scott2004] | tower records exist for the region [@billesbach2012] | flux network and model studies [@mu2021] | towers, many studies |
| Irrigation and management | low in the riparian reach | low | substantial in places | heavy |
| Gravity usable | no | marginal | yes | partly |
| Prior evidence | groundwater use and decline effects [@scott2004; @stromberg1996] | your High Plains data; recharge and water balance studies | long drought and rebound [@peterson2021; @mu2021] | thresholds and maps [@howard2010; @rohde2024b]; competing preprint [@zhang2026] |
| Best tests | validating ideas 1 and the subsidy estimate | within-footprint pairs with existing data | ideas 5, 8 and 2 | comparison with published thresholds |
| Main weakness | small; strip narrower than a soil-moisture footprint | shallow-water meadows may be few and wet from surface ponding | access to well and tower data | crowded field; management confounding |

**Compiler's suggestion:** develop methods in **B** (data in hand, within-footprint contrasts), validate stress timing and subsidy against towers in **A**, and test fade and recovery in **C**. **The choice is yours.** Check before committing: tower years, well coverage under natural vegetation, and whether your ET exports cover all twelve months and include daily or thermal data.

**For reversibility (ideas 8 and 10)**, also draw candidate sites from a compilation of groundwater recovery cases [@jasechko2026], preferring recoveries caused by management over those caused by wet years.

## 16.3 Work packages

| WP | Task | Output | Gate to continue |
|---|---|---|---|
| 0 | State estimand, pathway, region, baseline, minimum effect and falsification tests; date the plan | registered plan | fixed before outcomes are seen |
| 1 | Data inventory and input graph of every product | circularity matrix | independent exposure and outcome exist |
| 2 | Synthetic benchmark | detectability table | at least one estimator recovers a known buffer within a pre-set bias at realistic noise |
| 3 | Evaluate ET, rain and soil moisture at ground sites | error table | errors small enough for the minimum effect |
| 4 | Estimate subsidy and stress delay with placebos and negative controls | pilot results | placebos null |
| 5 | Gravity closure at regional scale | constrained subsidy | budget closes within stated error |
| 6 | Fade curve across droughts | duration dependence | pre-trends flat |
| 7 | Transfer to a second climate | validity statement | only then discuss global mapping |

**Kill criteria.** Stop or redesign if: the benchmark fails (WP2); placebos show effects as large as the main result (as in two pilot samples); or fewer ground sites with access exist than the power calculation needs.

**Decisions for you at WP0:** the primary estimand; the pathway; the smallest effect worth detecting (your version 3 plan proposes 10 mm per month of ET); which sites are withheld.

## 16.4 Practical traps

- A riparian strip is far smaller than a soil-moisture or gravity footprint.
- Open water and surface ponding look like groundwater access.
- Shallow water tables also cause waterlogging, which lowers function.
- Cloud-gap filling in monthly ET can erase the short stress signal.
- An ET product that damps year-to-year variation can hide the buffer or invent one [@zhao2025et].
- A model product that already lets plants use groundwater [@miralles2025] cannot be the independent evidence that they do.
- Vegetation type, soil and salinity change with depth.
- A wet-year placebo can fail for good reasons (waterlogging); decide its interpretation beforehand.
