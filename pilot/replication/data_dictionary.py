"""Data dictionary of the Round 2 replication tables (Next stpes.docx: 'a data dictionary' in the repository).
Reads table schemas only (parquet footers, CSV headers); no values. Every column gets units and a description from
the rules below; a column no rule covers is listed under 'Undescribed' so the gap is visible.
Writes pilot/replication/DATA_DICTIONARY.md and pilot/results/complete_round_2026_11/replication/data_dictionary.csv.
Run:  python -m pilot.replication.data_dictionary"""
import glob
import os
import re

import pandas as pd

HERE = os.path.dirname(__file__)
RES = os.path.join(HERE, "..", "results", "complete_round_2026_11", "replication")
BIG = "H:/MSU_GWB/pilot_out/_main/replication"
MODELS = "disalexi|eemetric|geesebal|ptjpl|sims|ssebop"

TABLES = {  # table -> what one row is and which module writes it
    "cells.parquet": ("one cell (quarter section or 805 m grid square) of the region", "rep_cells.py / ks_2011_2015.py"),
    "thickness_cell_year.parquet": ("one cohort or rainfed cell and year", "rep_thickness.py (Kansas: Check 2.4)"),
    "thickness_cell_year_necsd.parquet": ("as thickness_cell_year, Nebraska rebuilt with UNL-CSD wells (after the "
                                          "results)", "rep_thickness.py, REP_NECSD=1"),
    "weather_county_year.parquet": ("one county and year", "support_sheet.py / rep_monthly.py (gridMET, D01)"),
    "limits_cell_year.parquet": ("one cell and year", "rep_limits.py (R13; Kansas D36)"),
    "et_cell_year.parquet": ("one cell and year (wide: months and July+August)", "rep_et.py"),
    "et_cell_month.parquet": ("one cell, year and month (long)", "rep_et.py"),
    "peak_month.parquet": ("one county and year", "secondary_b.py (peak month, weather only)"),
}

RULES = [  # (regex on the column name, units, description)
    (r"cell_id", "", "cell identifier, unique within the sample"),
    (r"county", "", "county FIPS code (string)"),
    (r"year", "", "calendar year"),
    (r"month", "", "calendar month (5-9)"),
    (r"role", "", "cohort (historically irrigated), rainfed, or excluded"),
    (r"reason", "", "why a cell is excluded (empty for cohort and rainfed)"),
    (r"section_id", "", "survey or PLSS section the cell was cut from (empty for grid cells)"),
    (r"quarter", "", "quarter of the section (NE, NW, SE, SW; empty for grid cells)"),
    (r"source", "", "cell geometry source: section (quartered section) or grid (805 m EPSG:5070 grid); in well "
                    "tables, the well database"),
    (r"area_ha", "ha", "cell area"),
    (r"regular", "", "cell area within D03's 55-75 ha range"),
    (r"x5070|y5070", "m", "cell centre, EPSG:5070 (CONUS Albers)"),
    (r"lon|lat", "degrees", "cell centre, NAD83"),
    (r"r9|c9|r36|c36", "", "row / column of the EASE-Grid 2.0 9 km and 36 km SMAP grids holding the cell centre"),
    (r"fp", "", "SMAP 36 km footprint identifier of the cell (from r36, c36)"),
    (r"in_aquifer", "", "cell centre inside the High Plains aquifer boundary (hp_bound2010)"),
    (r"rzws_mm", "mm", "root-zone available water storage, gSSURGO, mean over the cell"),
    (r"rzws_px", "count", "gSSURGO pixels behind rzws_mm"),
    (r"sw_km", "km", "distance to the nearest surface-water irrigation point or tract (R05; Kansas WIMAS)"),
    (r"surface_water", "", "cell served by surface water (sw_km within D09's 1.6 km, or overlapping an Active/Pending "
                           "right tract in Nebraska): excluded from cohort and rainfed"),
    (r"surface_water_any_status", "", "as surface_water with Nebraska tracts of any status (sensitivity)"),
    (r"land_m", "m", "land-surface elevation, GLO30 DEM (EGM2008 heights), at the cell centre or well"),
    (r"haacker_base_m", "m", "aquifer base, Haacker et al. (2016) AqBase grid"),
    (r"usgs_bottom_ft", "ft", "aquifer base, USGS 11HGHPLN bottom surface"),
    (r"gmd", "", "Kansas Groundwater Management District (Kansas only)"),
    (r"lanid_\d{4}", "share 0-1", "share of the cell irrigated in LANID that year"),
    (r"lanid_cov_\d{4}", "share 0-1", "share of the cell covered by LANID that year"),
    (r"aim_\d{4}", "share 0-1", "share of the cell irrigated in AIM-HPA that year"),
    (r"aim_cov_\d{4}", "share 0-1", "share of the cell covered by AIM-HPA that year"),
    (r"cdl_(corn|soybean|sorghum|wheat|alfalfa_hay|cotton|other_crop|fallow|noncrop|cropland)_\d{4}", "share 0-1",
     "share of the cell in that Cropland Data Layer class that year (cropland = all crop classes)"),
    (r"cdl_cov_\d{4}", "share 0-1", "share of the cell covered by valid CDL pixels that year"),
    (r"dominant_\d{4}", "", "the cell's largest CDL crop class that year"),
    (r"primary_map", "", "irrigation map used for the labels (D06: LANID)"),
    (r"check_map", "", "irrigation map used to check them (D06: AIM-HPA)"),
    (r"irr_years", "count", "baseline years irrigated in the primary map (cohort: >= 4 of 5)"),
    (r"irr_years_check", "count", "baseline years irrigated in the check map"),
    (r"maps_agree_years", "count", "baseline years in which the two irrigation maps agree (D06)"),
    (r"irrigated_later", "", "irrigated in a later year in either map (reported for rainfed cells)"),
    (r"corn_years", "count", "baseline corn years (last three baseline years)"),
    (r"corn_rule", "", "whether the cohort corn test (>= 2 of 3) applies in this sample (R04: not in Texas)"),
    (r"crop_class", "", "dominant crop history class of the baseline years (corn, cotton, wheat, rotation, none)"),
    (r"rainfed_matched", "", "rainfed cell matched to a cohort cell on crop class and root-zone storage (D07)"),
    (r"cohort_n_rainfed_matches", "count", "rainfed cells matched to this cohort cell"),
    (r"wte_m", "m", "pre-season water-table elevation (DEM land surface minus depth to water, kriged)"),
    (r"wte_se_m", "m", "standard error of wte_m, calibrated to 95% coverage (D23 / R12)"),
    (r"base_m", "m", "aquifer base elevation used (R08: TWDB HPAS v2 Texas, USGS Nebraska, KGS Kansas)"),
    (r"base_se_m", "m", "standard error of base_m: 1.4826 x MAD(base - second surface) by county x sqrt(share)"),
    (r"A_m", "m", "saturated thickness A = wte_m - base_m"),
    (r"A_se_m", "m", "standard error of A, sqrt(wte_se_m^2 + base_se_m^2)"),
    (r"well_km", "km", "distance from the cell to the nearest measured well that year"),
    (r"A_poor", "", "poor thickness (D25 / R09: SE > 15 m or > 8 km from a well): cell-year left out"),
    (r"A_third", "", "thin / middle / thick third of the cohort's mean A (display only, D26)"),
    (r"deficit_season_mm", "mm", "May-September gridMET grass reference ET minus precipitation, county-area weighted "
                                 "(D01)"),
    (r"dry_season", "", "deficit above the sample's 70th percentile (D20)"),
    (r"peak_month", "", "June-August month with the largest monthly deficit in the county-year (weather only)"),
    (r"limit", "", "mandatory volumetric pumping cap <= 2 acre-feet per acre in force at the cell that year (R13)"),
    (r"cap_in_per_yr", "in/yr", "the cap in force (annual equivalent)"),
    (r"district", "", "groundwater district or NRD holding the cap"),
    (rf"et_({MODELS})_(all|irr)_m\d+", "mm", "monthly ET of the OpenET model over the cell's valid pixels "
                                            "(all = whole cell; irr = baseline-irrigated pixels); missing below the "
                                            "D21 80% valid-pixel share"),
    (rf"et_({MODELS})_(all|irr)_julaug", "mm", "July + August ET of the OpenET model (missing unless both months)"),
    (r"et_ensemble_mad_(all|irr)_m\d+", "mm", "monthly OpenET ensemble ET (MAD-filtered mean of the six models)"),
    (r"et_ensemble_mad_(all|irr)_julaug", "mm", "July + August OpenET ensemble ET: outcome W (all) and outcome A (irr)"),
    (rf"et_({MODELS}|ensemble_mad)_(all|irr)", "mm", "monthly ET (long table), as above"),
    (r"models_ok_(all|irr)(_m\d+)?", "count", "OpenET models with a valid value (D21 support: >= 4)"),
    (r"npx_(all|irr)(_m\d+)?", "count", "30 m pixels in the cell (all) or baseline-irrigated pixels (irr) read"),
    # result tables
    (r"sample", "", "kansas_2011_2015, sw_nebraska, texas_high_plains (or kansas_2016_2024, exploratory)"),
    (r"version", "", "uncorrected (the test) or corrected for thickness error (base-error share)"),
    (r"se_type", "", "current small-sample factor, or fixest-style (absorbed fixed effects left out)"),
    (r"contrast_mm", "mm", "contrast: beta x (20 - 70 m) x 200 mm of seasonal deficit (negative = thin-aquifer fields "
                           "lose more July-August ET)"),
    (r"value_mm", "mm", "monthly-model contrast, thin minus thick third (D31)"),
    (r"se_mm", "mm", "standard error of the contrast, county-clustered"),
    (r"lo_mm|hi_mm", "mm", "95% interval of the contrast (t with G-1 df below 50 counties; pools use normal)"),
    (r"min_eig_S_minus_G", "", "smallest eigenvalue of S - G; correction reported only when positive"),
    (r"diagG_over_S", "", "thickness-error share of the target column's variance, diag(G)/diag(S)"),
    (r"base_share", "", "share of the base-surface spread treated as error (D24)"),
    (r"n", "count", "cell-years (or rows) in the fit"),
    (r"cells", "count", "cells in the fit"),
    (r"counties|clusters", "count", "counties = clusters"),
    (r"test|spec|model|contrast|pool|left_out|item|value|samples|columns|dropped|note|years|role_.*", "",
     "label column of the result table (see the table's README.md)"),
    (r"Q|Q_df|Q_p|I2|tau2", "", "heterogeneity of the pool: Cochran's Q, its df and p, I2, DerSimonian-Laird tau2"),
    (r"t|p", "", "bootstrap t statistic and wild-cluster p-value (Webb weights, 999 draws)"),
    (r"rainfed_mm|irrigated_mm", "mm", "thickness contrast of rainfed cells (Abar x D) and of irrigated cells (sum)"),
    (r"cohort_cells|rainfed_cells", "count", "cohort / rainfed cells in the fit"),
    (r"median_m|robust_sd_m|share_abs_gt_5m|share_abs_gt_10m|wells|with_reported_elevation|share|wells_used|"
     r"flagged_gt_10m|reported_land_m|diff_m|datum|method|region|well_id", "",
     "datum_check: DEM - reported land surface by source and datum (see datum_check/README.md)"),
]


def describe(col):
    for rx, units, d in RULES:
        if re.fullmatch(rx, col):
            return units, d
    return None, None


def main():
    import pyarrow.parquet as pq
    rows = []
    for name, (row, writer) in TABLES.items():
        files = sorted(glob.glob(f"{BIG}/*/{name}"))
        if not files:
            continue
        sch = {}
        for f in files:
            for fld in pq.read_schema(f):
                sch.setdefault(fld.name, str(fld.type))
        for c, t in sch.items():
            u, d = describe(c)
            rows.append(dict(table=f"pilot_out/_main/replication/<sample>/{name}", row=row, writer=writer, column=c,
                             dtype=t, units=u if u is not None else "", description=d or "UNDESCRIBED"))
    for pat in ["primary_B*/results.csv", "primary_B*/pool.csv", "primary_B*/loo.csv", "primary_B*/samples.csv",
                "primary_B/spec_check/dxirr_check.csv", "secondary_B*/results.csv", "secondary_B*/sensitivity.csv",
                "option_A_pool*/pool.csv", "option_A_pool*/samples.csv", "datum_check/*.csv"]:
        seen = {}
        for f in sorted(glob.glob(f"{RES}/{pat}")):
            for c, t in pd.read_csv(f, nrows=50).dtypes.astype(str).items():
                seen.setdefault(c, t)
        for c, t in seen.items():
            u, d = describe(c)
            rows.append(dict(table=f"results/complete_round_2026_11/replication/{pat}", row="see README.md",
                             writer="", column=c, dtype=t, units=u or "", description=d or "UNDESCRIBED"))
    df = pd.DataFrame(rows)
    df.to_csv(f"{RES}/data_dictionary.csv", index=False)
    out = ["# Data dictionary: Round 2 replication", "",
           "Generated by `pilot/replication/data_dictionary.py` from the table schemas (no values read). Large tables "
           "live outside git under `H:/MSU_GWB/pilot_out/_main/replication/<sample>/` (sample = kansas_2011_2015, "
           "sw_nebraska, texas_high_plains); result tables are in `pilot/results/complete_round_2026_11/replication/`. "
           "Patterned columns (years, months, models) are listed once per pattern.", ""]
    for t, g in df.groupby("table", sort=False):
        out += [f"## `{t}`", "", f"One row = {g.row.iloc[0]}." + (f" Written by `{g.writer.iloc[0]}`." if g.writer.iloc[0]
                                                                     else ""), "",
                "| column | type | units | description |", "| --- | --- | --- | --- |"]
        shown = set()
        for _, r in g.iterrows():               # r["dtype"]: r.dtype would be the row Series' own dtype
            c = r["column"]
            key = re.sub(r"\d{4}", "YYYY", re.sub(r"_m(\d+)$", "_mK", c)) if c not in ("x5070", "y5070") else c
            if key in shown:
                continue
            shown.add(key)
            out.append(f"| `{key}` | {r['dtype']} | {r['units']} | {r['description']} |")
        out.append("")
    und = df[df.description == "UNDESCRIBED"]
    out += ["## Undescribed columns", "", "none" if und.empty else ", ".join(sorted(set(und.column)))]
    with open(os.path.join(HERE, "DATA_DICTIONARY.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"{len(df)} columns in {df.table.nunique()} tables; undescribed: {sorted(set(und.column))}")


if __name__ == "__main__":
    main()
