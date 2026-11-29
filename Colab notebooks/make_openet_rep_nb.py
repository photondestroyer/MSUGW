"""Build OpenET_v2_1_Texas_HP_rep.ipynb and OpenET_v2_1_SW_Nebraska_rep.ipynb from OpenET_Monthly_30m_Ogallala.ipynb
(the original is only read). Same edits as make_openet_kansas_pilot_nb.py; what differs comes from
pilot/replication/regions.py: the region's tiles (those already in the Kansas export are not fetched again),
May-September only, and the region's own Drive folder.
Regenerate after any change:   python "Colab notebooks/make_openet_rep_nb.py"
Each edit must match the original exactly once, so the script stops if the original notebook changes under it.
"""
import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pilot.replication import regions as RG  # noqa: E402

SRC = HERE / "OpenET_Monthly_30m_Ogallala.ipynb"
MASTER = json.load(open(SRC, encoding="utf-8"))


def build(key, dst_name, r=None):
    """r: a region given directly (same keys as regions.REGIONS, plus optional tile_why / tile_note texts)."""
    r = r or RG.REGIONS[key]
    nb = copy.deepcopy(MASTER)
    cells = nb["cells"]

    def sub(i, old, new):
        s = "".join(cells[i]["source"])
        n = s.count(old)
        if n != 1:
            sys.exit(f"cell {i}: expected 1 match, found {n}: {old[:70]!r}")
        cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)

    tag = f"REP-{r['short']}"
    # ---- cell 2: settings ----
    sub(2, 'TEST_YEAR     = 2022       # year of the rehearsal',
        f'TEST_YEAR     = 2023       # {tag}: rehearsal year (a low-deficit year in Kansas). Rehearsal files go to _test/\n'
        '                           # and are only checked by the notebook: never open, plot or tabulate their ET')
    sub(2, 'START_MONTH = "1999-10"    # first month, written "YYYY-MM" (OpenET\'s monthly record starts in October 1999)',
        f'START_MONTH = "{RG.YEARS[0]}-01"    # {tag}: the panel years {RG.YEARS[0]}-{RG.YEARS[-1]}, as in Kansas')
    sub(2, 'STOP_MONTH  = None         # last month, written "YYYY-MM" (it is included); None -> the latest month OpenET has.',
        f'STOP_MONTH  = "{RG.YEARS[-1]}-12"    # {tag}: last month, written "YYYY-MM" (it is included); None -> the latest month OpenET has.')
    sub(2, '                           # to the yearly files that are already on Drive and never fetches a month twice\n',
        '                           # to the yearly files that are already on Drive and never fetches a month twice\n'
        f'ONLY_CALENDAR_MONTHS = {RG.MONTHS}   # {tag}: May-September, the months every planned test uses (~5/12\n'
        '                           # of whole years). None -> whole years; the missing months can be added later\n')
    sub(2, 'ONLY_TILES = None          # None -> every tile; or e.g. ["z14e02n29", "z14e02n28"] (to split the work over sessions)',
        'ONLY_TILES = ' + json.dumps(r["new_tiles"]) + '\n' + r.get("tile_note",
        f'                           # {tag}: tiles overlapping the {r["counties"]} {r["label"]} counties by > 1 km2\n'
        f'                           # (pilot/replication/regions.py). Also overlapping, already in the Kansas export\n'
        f'                           # (2016-2024, every aquifer pixel), so not fetched: {", ".join(r["shared_tiles"])}.\n'
        '                           # Zone 13 and 14 both appear: the region straddles -102 deg, where each zone\'s images stop'))
    sub(2, 'OPENET_VERSION = "v2_1"    # which release to fetch.',
        f'OPENET_VERSION = "v2_1"    # {tag}: keep v2_1 (the Kansas release). Which release to fetch.')
    # ---- cell 3: own output folder ----
    sub(3, 'DRIVE_OUT   = f"{DRIVE_ROOT}/{PRODUCT_TAG}" + ("/_test" if TEST_MODE else "")   # the rehearsal never touches real outputs',
        f'DRIVE_OUT   = f"{{DRIVE_ROOT}}/{{PRODUCT_TAG}}_{r["short"]}_rep" + ("/_test" if TEST_MODE else "")   # {tag}: own folder;\n'
        '                                                    # the rehearsal never touches real outputs')
    # ---- cell 5: calendar-month filter (as in the Kansas copy) ----
    sub(5, '''def range_months():
    """Every (year, month) from START_MONTH to STOP_MONTH for which OpenET has data, in order."""
    return sorted(k for k in AVAILABLE if k >= FIRST_MONTH and (LAST_MONTH is None or k <= LAST_MONTH))''',
        '''if ONLY_CALENDAR_MONTHS is not None and (not ONLY_CALENDAR_MONTHS
                                         or any(m not in range(1, 13) for m in ONLY_CALENDAR_MONTHS)):
    raise ValueError(f"ONLY_CALENDAR_MONTHS = {ONLY_CALENDAR_MONTHS!r}: give months 1-12, or None.")


def range_months():
    """Every (year, month) from START_MONTH to STOP_MONTH for which OpenET has data, in order,
    kept to ONLY_CALENDAR_MONTHS when that is set."""
    return sorted(k for k in AVAILABLE if k >= FIRST_MONTH and (LAST_MONTH is None or k <= LAST_MONTH)
                  and (ONLY_CALENDAR_MONTHS is None or k[1] in ONLY_CALENDAR_MONTHS))''')
    # ---- cell 9: projection only over the chosen tiles ----
    sub(9, '''            n_all = sum(len(v) for P in ALL_TILES for k, v in P["months"].items() if k in wanted)''',
        '''            proj_tiles = [P for P in ALL_TILES if not ONLY_TILES or P["key"] in ONLY_TILES]   # chosen tiles only
            n_all = sum(len(v) for P in proj_tiles for k, v in P["months"].items() if k in wanted)''')
    sub(9, '''                all_px = sum(v["n_roi"] for v in json.load(f)["frames"].values() if v)''',
        '''                all_px = sum(v["n_roi"] for k, v in json.load(f)["frames"].items()
                             if v and (not ONLY_TILES or k in ONLY_TILES))''')
    sub(9, '''            log.info("     %d image pieces on %d tiles", n_all, len(ALL_TILES))''',
        '''            log.info("     %d image pieces on %d tiles", n_all, len(proj_tiles))''')
    # ---- cell 10: audit counts the run months as complete ----
    sub(10, """{'with all 12 months':>18s}""", """{'with all run months':>19s}""")
    sub(10, '''            whole += months == list(range(1, 13))''',
        '''            whole += months == (sorted(ONLY_CALENDAR_MONTHS) if ONLY_CALENDAR_MONTHS else list(range(1, 13)))''')
    sub(10, '''{whole:18d}''', '''{whole:19d}''')
    sub(10, '''#   root  = "/content/drive/MyDrive/MSUGWB/OPENET_v2_1_monthly_30m_tiles"''',
        f'''#   root  = "/content/drive/MyDrive/MSUGWB/{r["openet_folder"]}"''')

    head = f"""# REPLICATION copy: OpenET v2.1, {r['label']}, May-September {RG.YEARS[0]}-{RG.YEARS[-1]}

Built by `make_openet_rep_nb.py` from `OpenET_Monthly_30m_Ogallala.ipynb`; do not edit by hand. The pipeline is the
one that made the Kansas export; only these differ (each marked `{tag}` in the code):

| Setting | Value | Why |
|---|---|---|
| `OPENET_VERSION` | `v2_1` | the Kansas release |
| `START_MONTH`, `STOP_MONTH` | `{RG.YEARS[0]}-01` to `{RG.YEARS[-1]}-12` | the panel years |
| `ONLY_CALENDAR_MONTHS` | `{RG.MONTHS}` | every planned test uses May-September (about 5/12 of whole years) |
| `ONLY_TILES` | {len(r['new_tiles'])} tiles | {r.get('tile_why') or f"overlap the {r['counties']} {r['label']} counties; {', '.join(r['shared_tiles'])} also overlap but are already in the Kansas export"} |
| output folder | `MyDrive/MSUGWB/{r['openet_folder']}/` | never mixed with another export |

**Rule before running (round 2 plan):** commit `analysis_plan.md` first. The plan's commit must be older than every
file that holds ET of this region. The rehearsal (`TEST_MODE = True`) downloads ET into `_test/` for the notebook's
own checks only: do not open, plot or tabulate it.

**Run order.**
1. *Run all* with `TEST_MODE = True` (2 tiles, June-July 2023, into `_test/`); read the runtime and size projection
   at the end of Cell 9.
2. Set `TEST_MODE = False`, *Run all*; rerun after any stop. `ONLY_TILES` can be split over Colab sessions
   (never two sessions on one tile).
3. Copy the folder to `H:/MSU_GWB/drive_local/MSUGWB/` and run `python -m pilot.replication.check_inputs`
   (reads observation counts only, no ET value).
"""
    cells.insert(0, {"cell_type": "markdown", "metadata": {}, "source": head.splitlines(keepends=True)})
    for c in cells:
        if c["cell_type"] == "code":
            c["outputs"], c["execution_count"] = [], None
    dst = HERE / dst_name
    json.dump(nb, open(dst, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print("written", dst, len(cells), "cells")


build("texas_high_plains", "OpenET_v2_1_Texas_HP_rep.ipynb")
build("sw_nebraska", "OpenET_v2_1_SW_Nebraska_rep.ipynb")

# Whole-High-Plains extension (Nov27 plan, Task 1; pilot/extension_downloads.md item 1): the tiles with no 2016-2024
# export whose aquifer area is not already covered by the Kansas, Nebraska or Texas exports (measured 2026-11-29;
# z13e05n27, z13e05n28 and z13e04n27 left out: they add no aquifer ground). 19 tiles, about 117,600 km2.
HP_EXT_TILES = ["z13e02n30", "z13e03n23", "z13e03n24", "z13e03n25", "z13e03n26", "z13e03n28", "z13e03n29",
                "z13e03n30", "z13e03n31", "z13e04n30", "z13e04n31", "z14e01n30", "z14e01n31", "z14e02n31",
                "z14e03n25", "z14e03n31", "z14e04n28", "z14e04n29", "z14e04n30"]
build("hp_extension", "OpenET_v2_1_HP_extension.ipynb", dict(
    short="EXT", label="High Plains extension", counties=0, new_tiles=HP_EXT_TILES, shared_tiles=[],
    openet_folder="OPENET_v2_1_monthly_30m_tiles_EXT_rep",
    tile_why="tiles with aquifer area not covered by the Kansas, Nebraska or Texas exports (measured 2026-11-29); "
             "z13e05n27, z13e05n28 and z13e04n27 left out because they add no aquifer ground",
    tile_note="                           # REP-EXT: the tiles with aquifer ground outside the Kansas, Nebraska and\n"
              "                           # Texas exports (Colab notebooks/make_openet_rep_nb.py, measured 2026-11-29)"))
