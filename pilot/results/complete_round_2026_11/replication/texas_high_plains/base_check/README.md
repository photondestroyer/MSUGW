# Texas base check against SDR driller logs (no ET read)

Texas aquifer-base check against driller logs (lever 2). NO ET IS READ.

Points: TWDB Submitted Driller Reports (SDR, downloaded 2026-11-24), wells in the 49 Texas study counties.
Base pick (primary): depth of the TOP of the first lithology interval described as "red bed(s)" / "redbed" - the
drillers' term for the Triassic / Permian beds under the Ogallala. Sensitivity: also a TERMINAL "red clay" /
"red shale" interval (drillers often stop there; red clay also occurs inside the Ogallala, so not primary).
Pick elevation = GLO30 land surface at the well - depth (as D22). Compared with the two Texas base surfaces (R08):
TWDB HPAS v2 (the base) and USGS 11HGHPLN (the second surface): error = surface - pick.
Pick noise: half the variance of differences between picks < 500 m apart (the surfaces are smooth at that scale),
removed from the error variance to give the surface's own error SD.
Independence: USGS (1998) predates SDR (2001-); TWDB HPAS v2 (2025) may have used SDR logs, so wells drilled from
2024 on are reported separately.
No personal fields are kept (owner names and addresses are never read).
Writes pilot/results/complete_round_2026_11/replication/texas_high_plains/base_check/.
Run:  PILOT_RUN_MODE=main python -m pilot.replication.base_check_tx


                                            rule                subset                surface     n  median_m  robust_sd_m  pairs_500m  pick_noise_sd_m  surface_sd_m
                               red bed (primary)             all picks    TWDB HPAS v2 (base) 27663      1.80         9.32      124828             3.25          8.74
                               red bed (primary)             all picks USGS 11HGHPLN (second) 26842      3.30        18.21      111229             3.27         17.92
                               red bed (primary) wells drilled 2024 on    TWDB HPAS v2 (base)  2619      3.10         8.99        3401             2.85          8.53
                               red bed (primary) wells drilled 2024 on USGS 11HGHPLN (second)  2530      9.43        18.27        3093             2.61         18.08
red bed or terminal red clay/shale (sensitivity)             all picks    TWDB HPAS v2 (base) 71425      3.37        12.03      400896             3.28         11.57
red bed or terminal red clay/shale (sensitivity)             all picks USGS 11HGHPLN (second) 70488      6.71        20.08      380158             3.01         19.85
red bed or terminal red clay/shale (sensitivity) wells drilled 2024 on    TWDB HPAS v2 (base)  9289      5.08        12.59       24712             3.04         12.22
red bed or terminal red clay/shale (sensitivity) wells drilled 2024 on USGS 11HGHPLN (second)  9164     11.79        20.67       24161             2.69         20.50

Base SE used now (R08, by county): median 9.6 m.

## By county (primary rule)

       County  picks  twdb_median_m  twdb_robust_sd_m  usgs_median_m  usgs_robust_sd_m county  base_se_m
      Andrews   1049            1.1               3.9           -1.1               9.4  48003        8.5
    Armstrong     25            2.8               7.6           -4.5               9.8  48011        8.6
       Bailey    669            2.1               5.8           10.5               8.1  48017       10.5
       Borden      8            9.4              14.2            9.4               3.5  48033        5.9
      Briscoe     53            4.0               9.3           -1.8               6.3  48045        7.9
       Carson     58            0.7              18.9           -3.6              16.2  48065       15.3
       Castro   1103            0.1               5.1            4.8              15.4  48069       10.4
      Cochran    119           16.0               9.1           12.3              13.3  48079        7.0
Collingsworth      1           23.2               0.0          -28.5               0.0  48087        NaN
       Crosby    202            1.3               4.8           -0.6               6.5  48107        6.8
       Dallam    119            8.0              31.3            6.6              30.1  48111       13.6
       Dawson    426            2.0              11.1            9.5              13.1  48115        8.1
   Deaf Smith    254            1.7               5.7           20.9              18.4  48117        8.5
      Dickens     13            1.3              24.0           -5.4              21.3  48125        8.0
       Donley     72            1.3               9.7           -4.7              16.6  48129       14.8
        Ector   1933            1.7               6.5           -3.7              12.2  48135        NaN
        Floyd    308           -0.1               5.8            6.7              12.6  48153        9.0
       Gaines   5316            8.7              12.3           19.7              11.3  48165        9.2
        Garza    142            8.2               8.5            7.8              12.7  48169       11.1
    Glasscock    213           -0.5              17.1          -24.2              14.3  48173       11.9
         Gray     47           -8.9              12.3          -10.8              23.9  48179       16.6
         Hale   1006            0.7               5.8            7.3              11.9  48189        9.0
     Hansford      8            3.4              11.7            2.1              21.8  48195       10.5
      Hartley    135           29.9              21.5           13.6              15.9  48205       11.2
     Hemphill     44           -2.3               6.8          -14.6              16.1  48211       16.4
      Hockley     45           25.2               8.4           25.2               6.4  48219        6.8
       Howard   1073            1.0               7.6           -8.5              20.9  48227        9.5
   Hutchinson      8          -10.7              35.3           -7.7              27.0  48233       11.8
         Lamb   1039            1.0               5.5            6.9              11.9  48279        7.2
     Lipscomb     51           -0.1              12.5            1.0              21.9  48295       10.1
      Lubbock    747            8.0               9.7           12.1               9.6  48303        8.7
         Lynn     98           31.9              17.6           13.7              19.2  48305        4.9
       Martin   2280            1.2               9.6           -2.8              21.0  48317       12.9
      Midland   6883           -2.6               9.4           -7.2              10.8  48329        4.7
        Moore     33            3.6              14.0          -10.7              15.3  48341       13.2
       Motley      5            0.9               4.5           -9.8               4.7  48345        NaN
    Ochiltree     24           -8.0              25.4           -8.3              22.8  48357       17.1
       Oldham      6           24.1              35.7           31.9              54.5  48359        9.8
       Parmer    714            0.5               5.6            4.5              12.4  48369        9.7
       Potter     70           -4.7              15.7           -7.9              18.2  48375       23.9
      Randall    188            2.3              10.4            0.8              19.1  48381        7.4
      Roberts      7            2.6              16.2           18.8              17.8  48393       16.8
      Sherman    202            2.8              12.2            1.6              18.4  48421       12.0
      Swisher    208            1.0               5.0           -0.3               9.2  48437        4.2
        Terry    151           45.5              18.7           41.8              22.7  48445        7.2
      Wheeler     61            5.8              10.6            7.8              26.0  48483       12.8
       Yoakum    447           30.5              15.2           30.2              13.6  48501        5.4
