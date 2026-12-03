# Nebraska extension: pumping-limit draft for the analyst's confirmation (2026-11-30; filled 2026-12-01)

Plan section 10, 2026-11-30, decision (4): limits are coded from each district's published rules under R13 (a
mandatory volumetric cap of at most 24 in = 2 acre-feet per acre per year in force that year) and **listed for the
analyst's confirmation before any model runs**. Nebraska models a-d have NOT been run.

Multi-year allocations are read as their annual average, as already coded for the Republican NRDs (Middle Republican
60 in / 5 yr = 12 in). A cap that only starts when a water-level trigger is reached counts only from the year it was
actually imposed. Panel years: 2016-2024.

Sources (all in `merged_datasets/extension_downloads_2026-11-30/raw/ne/nrd_rules/`, see SOURCES.md there; page = PDF
page): rule documents are primary; the NRDnet yearly groundwater-management summaries (2020, 2023, 2024; one
two-page section per NRD with a dated timeline) are secondary and are the only dated record for districts whose rules
could not be fetched. Central Platte and Lower Loup rules: `pilot test/downloaded_2026-11-24/district_rules/`.

## Proposed coding per NRD (areas over the 36 screened counties, NRD boundaries of 2026-11-24)

| NRD | km2 | counties | proposed limit 2016-2024 | cap (in/yr) | where it applies | evidence (file, page) | grade |
|---|---|---|---|---|---|---|---|
| Upper Niobrara-White | 16,863 | Box Butte, Dawes, Sheridan, Sioux | **1, all years, inside sub-areas 4 and 6 only** | 13 (65 in / 5 yr 2015-2019 and 2020-2024; 13.5 in 2011-2014) | sub-areas 4 (Box Butte) and 6 (Mirage Flats) only (resolved 2026-12-01: NRDnet news item on the 2014 rule amendment, "in sub areas four and six, which are the currently allocated Box Butte and Mirage Flats ground water management sub areas") | NRDnet 2020 p61-62, 2023 p58-59, 2024 p60-61 (timeline 2007, 2010, 2014, 2019); https://www.nrdnet.org/node/138 | secondary; rules not fetched (site 403) |
| North Platte | 11,420 | Banner, Garden, Morrill, Sioux | **1, all years, inside the over-appropriated area and the Pumpkin Creek sub-basin only** | 14 (70 in / 5 yr from 2014); Pumpkin Creek 12 (60 in / 5 yr from 2014; 14 in pilot from the 2025-2029 period) | over-appropriated area (North Platte valley) and Pumpkin Creek sub-basin; the rest of the district (Niobrara/White drainage in northern Sioux County) none | NRDnet 2020 p45-46, 2023 p42-43, 2024 p44-45 (timeline 2005, 2007, 2014, 2024) | secondary; rules link 404 |
| Middle Niobrara | 10,251 | Cherry, Keya Paha | 0 | - | - | NRDnet 2020/2023/2024 sections: limits on new irrigated acres only (LB 483), no allocation | secondary; rules not fetched |
| Lower Elkhorn | 8,761 | 10 counties | 0 | - | - | NRDnet 2020/2023/2024 sections: limit on new irrigated acres (2,500 ac/yr) only, no allocation | secondary; rules not fetched |
| Upper Loup | 5,980 | Cherry | 0 | - | - | NRDnet 2020/2023/2024 sections: limit on expansion of irrigated acres only | secondary; site down |
| Upper Big Blue | 5,917 | 8 counties | 0 | - | - | Rule 5 (2020) p21 s05.01: "The groundwater use period and allocation will be set by amendments to Rule 5" (trigger-based, never set); NRDnet 2024 p54-55: "Even though the District is not currently in an allocation" | primary + secondary |
| South Platte | 5,563 | Cheyenne, Kimball | **1, all years, whole district** | 13-16 (3-yr totals: sub-areas A, B, C 42 in; D, E 48 in; F Tablelands 39 in) | sub-areas A-F cover the district | SPNRD rules 2024 p22 s6.6.1.1 (2022-2024 amounts); NRDnet 2020 p49-50 ("2019-2021 ... kept the same as ... 2016-2018"), allocations in all sub-areas from 2009 | primary + secondary |
| Little Blue | 4,829 | Adams, Clay, Fillmore, Jefferson, Thayer | 0 | (65 in / 5 yr once triggered) | - | GWMA rules 2024 p15 s3.2.1: allocation only after two consecutive springs below the 2016 baseline trigger; NRDnet 2024 p22-23: 2024 levels 0.13 ft below the 2016 trigger, no allocation in force; news report: allocations imposed May 2025 (outside the panel) | primary + secondary |
| Central Platte | 3,426 | 6 counties | 0 | - | - | cpnrd_rules_2024 ("allocation" only in the penalty clause); NRDnet 2020/2024 sections: no allocation (now covers 2016-2024) | primary + secondary |
| Lower Niobrara | 2,556 | Keya Paha, Knox | 0 | - | - | NRDnet 2020/2023/2024 sections: limits on new irrigated acres only | secondary; rules not fetched |
| Lower Platte North | 2,330 | Butler, Colfax, Dodge, Madison, Platte | **1 inside the two Special Quantity Subareas only**: Butler-Saunders SQS from 2015, Platte-Colfax SQS from 2016-01-01 | 9 (27 in rolling 3-yr) | SQS #1 (parts of Butler, Saunders), SQS #2 (parts of Platte, Colfax); rest of district none | NRDnet 2020 p33-34 (2014, 2015, 2016 entries); Phase 4 order 2024 (water quality, no allocation set) | secondary; rules site 403 |
| Upper Elkhorn | 2,218 | Antelope | 0 | (75 in / 5 yr once triggered) | - | GWMP rules 2021 p32 s16.6-16.8: allocation only when a sub-district falls 12 in below its lowest spring level; NRDnet 2020/2023/2024: none imposed | primary + secondary |
| Lower Big Blue | 1,983 | Jefferson, Saline | 0 | (10 in/yr in Sub-Area 0 once in Phase 2/3) | - | quantity rules 2025 p45 s14.1: allocations set only after a Phase 2 or 3 designation; NRDnet 2020/2023/2024: no allocation | primary (2025 text) + secondary |
| Lower Loup | 1,860 | 5 counties | 0 | - | - | llnrd_rules_2024 (penalty clause, lagoon rule only); NRDnet 2020/2024 sections: no allocation | primary + secondary |
| Lewis & Clark | 1,508 | Knox | 0 | - | - | quantity rules 2014 and 2021 p31 s15.1: allocation set only by later amendment if declines return; NRDnet: "LCNRD has not been declared Fully Appropriated", no allocation | primary + secondary |
| Lower Republican | 1,487 | Harlan | 1 (coded, rep_limits NEBRASKA) | 9 | whole district | as SW Nebraska | coded |
| Tri-Basin | 1,337 | Kearney | 0 in Kearney (coded) | Union Township only (Gosper County) | - | as SW Nebraska; NRDnet: the adjacent township was Phase 2 (no allocation) | coded |
| Lower Platte South | 469 | Butler, Seward | **1 inside the Dwight-Valparaiso-Brainard Special Management Area only, from 2017** | 7 (21 in / 3 yr, at most 9 in in any year; found 2026-12-01 on the district page) | DVB SMA (Butler/Saunders/Lancaster border area); part of the SMA "no longer subject to allocations as of 2017" (district map); rest of district none | NRDnet 2020 p35-36 (2016: "new 3-year allocation amount for the DVB SMA"; 2017: implemented); https://www.lpsnrd.org/special-management-areas | district web page + secondary; current rules PDF located (www.lpsnrd.org, not yet downloaded) |

Summary: of the 16 NRDs not already coded, 11 have no cap in 2016-2024; 1 has a district-wide cap (South Platte);
4 have caps whose area is a sub-area or unclear (North Platte, Lower Platte North, Lower Platte South, Upper
Niobrara-White).

## Decisions left for the analyst

1. **Confirm the table**, including the reading of trigger-based rules (Little Blue, Upper Big Blue, Upper Elkhorn,
   Lower Big Blue, Lewis & Clark) as no limit until a cap was actually imposed.
2. **Sub-area caps**: no sub-area boundary layer is on disk (North Platte over-appropriated area and Pumpkin Creek,
   Lower Platte North SQS #1/#2, Lower Platte South DVB SMA, Upper Niobrara-White sub-areas). Options:
   (i) fetch the sub-area maps (each listed with file, source and size before download) and code the cap only
   inside them, as Union Township was coded for Tri-Basin; (ii) code the whole district; (iii) code 0 outside
   what can be mapped and record it as a stated assumption.
3. **Secondary-only districts** (Upper Niobrara-White, North Platte, Lower Platte North, Lower Platte South):
   accept the NRDnet summaries as the source, or obtain the rules some other way (the analyst downloading them in a
   browser, since the sites refuse this machine).
4. **Lower Platte South DVB SMA**: the cap amount is unknown. Code it as a limit (it is a mandatory volumetric
   allocation, and all other Nebraska caps found are 9-16 in) or leave it out until the amount is found.
