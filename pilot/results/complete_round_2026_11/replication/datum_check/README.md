# Vertical datum and land-surface check of the wells used for thickness

Vertical datum and land-surface check of every well used for thickness (Kansas, Texas, Nebraska).

Why it matters: the water table is built as DEM land surface (GLO30, EGM2008 heights) minus measured depth to water,
at wells and at cells alike (D22; rep_thickness.usable). A well's reported elevation, and so its vertical datum,
never enters A. What can go wrong is (a) a well placed at the wrong spot, so the DEM is sampled at the wrong height,
and (b) an offset between the DEM's datum and the base surfaces'. (a) shows as a large DEM - reported difference;
(b) as a systematic median offset by datum. Both are summarised here by source and stated datum.

Kansas: Task 1.5's well table (KGS winter levels + USGS; reported land surface with ALTITUDE_DATUM).
Texas:  wells used in texas_high_plains/thickness; reported LandSurfaceElevation from TWDB WellMain (by state well
        number, or by USGS site number for USGS wells). TWDB states no vertical datum (feet above sea level).
Nebraska: wells used in sw_nebraska/thickness (and thickness_necsd when present); reported Surf_Elev from UNL-CSD
        Well_Info (by CSD_ID; USGS wells match where the CSD_ID is the USGS site number). No datum stated.
Difference = DEM - reported (m). Flag: |difference| > 10 m (likely a location or elevation error).
Writes pilot/results/complete_round_2026_11/replication/datum_check/{by_source.csv,coverage.csv,flagged_wells.csv,
README.md}.  Run: python -m pilot.replication.datum_check

## Coverage (wells used for thickness; DEM - reported land surface, m)

                          region  wells_used  with_reported_elevation  share  median_m  robust_sd_m  flagged_gt_10m
 Kansas (pilot wells, Check 2.4)        3145                     3134  0.997    -0.238        0.823               8
               Texas High Plains        7258                     5994  0.826     0.067        0.864              37
  SW Nebraska (registered wells)        1605                     1299  0.809    -0.325        0.931              42
SW Nebraska (with UNL-CSD wells)        2724                     2418  0.888    -0.308        0.677              46

## By region, source and stated datum

                          region source                                 datum  wells  median_m  robust_sd_m  share_abs_gt_5m  share_abs_gt_10m
 Kansas (pilot wells, Check 2.4)    KGS                                NAVD29      1    -0.108        0.000            0.000             0.000
 Kansas (pilot wells, Check 2.4)    KGS                                NAVD88   1167    -0.451        0.723            0.014             0.006
 Kansas (pilot wells, Check 2.4)    KGS                                NGVD29   1693    -0.068        0.813            0.008             0.000
 Kansas (pilot wells, Check 2.4)    KGS                            not stated    273    -0.568        0.683            0.018             0.004
               Texas High Plains   TWDB not stated (TWDB, ft above sea level)   3703     0.007        0.880            0.024             0.007
               Texas High Plains   USGS not stated (TWDB, ft above sea level)   2291     0.142        0.823            0.020             0.005
  SW Nebraska (registered wells)   USGS                  not stated (UNL-CSD)   1299    -0.325        0.931            0.078             0.032
SW Nebraska (with UNL-CSD wells)  NECSD                  not stated (UNL-CSD)   1119    -0.294        0.549            0.026             0.004
SW Nebraska (with UNL-CSD wells)   USGS                  not stated (UNL-CSD)   1299    -0.325        0.931            0.078             0.032

## By elevation method (>= 20 wells)

                          region                        method  wells  median_m  robust_sd_m  share_abs_gt_5m  share_abs_gt_10m
               Texas High Plains  Digital Elevation Model -DEM    752    -0.748        0.995            0.025             0.015
               Texas High Plains Global Positioning System-GPS    103    -1.110        1.126            0.078             0.058
               Texas High Plains    Interpolated From Topo Map   5127     0.153        0.786            0.021             0.004
  SW Nebraska (registered wells)    Interpolated from 1m LiDAR   1279    -0.323        0.934            0.077             0.031
SW Nebraska (with UNL-CSD wells)    Interpolated from 1m LiDAR   2377    -0.305        0.677            0.053             0.019

Flagged wells (|DEM - reported| > 10 m): 133; listed in flagged_wells.csv.
