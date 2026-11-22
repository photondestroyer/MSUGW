"""Build SMAP_L3E_TX_NE_rep.ipynb from SMAP_VOD.ipynb (the original is only read). Same edits as
make_smap_kansas_pilot_nb.py; the box and names come from pilot/replication/regions.py.

One run for both regions: each daily granule is global, so the run time (about 17 h in Kansas) follows the number
of days, not the box. The box is the union of the two regions' boxes (counties + 150 km + 18 km), unmasked, so
reference footprints off the aquifer are observed too.
Regenerate after any change:   python "Colab notebooks/make_smap_rep_nb.py"
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from pilot.replication import regions as RG  # noqa: E402

SRC = HERE / "SMAP_VOD.ipynb"
DST = HERE / "SMAP_L3E_TX_NE_rep.ipynb"
BOX = RG.SMAP_BOX
nb = json.load(open(SRC, encoding="utf-8"))
cells = nb["cells"]


def sub_any(old, new):
    hits = [i for i, c in enumerate(cells) if old in "".join(c["source"])]
    if len(hits) != 1:
        sys.exit(f"expected one cell with {old[:60]!r}, found {len(hits)}")
    i = hits[0]
    s = "".join(cells[i]["source"])
    if s.count(old) != 1:
        sys.exit(f"cell {i}: {old[:60]!r} occurs {s.count(old)} times")
    cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)


sub_any('DRIVE_OUT_DIR = "/content/drive/MyDrive/SMAP_L3E_Ogallala"',
        f'DRIVE_OUT_DIR = "/content/drive/MyDrive/MSUGWB/{RG.SMAP_FOLDER}"   # REP: own folder')
sub_any('OUTPUT_PREFIX = "SPL3SMP_E_Ogallala_reprocessed_"',
        f'OUTPUT_PREFIX = "{RG.SMAP_PREFIX}"   # REP')
sub_any('''def load_roi(shp_path, deg=0.1):
    gdf = gpd.read_file(shp_path)
    if gdf.crs is None or gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs(epsg=4326)
    roi = gdf.geometry.union_all() if hasattr(gdf.geometry, "union_all") else gdf.geometry.unary_union
    return roi.simplify(deg, preserve_topology=True)''',
        f'''REP_BOX = {BOX}   # REP: lon_min, lat_min, lon_max, lat_max - TX High Plains and SW Nebraska counties + 168 km


def load_roi(shp_path, deg=0.1):
    """REP: a box with NO polygon mask: every 9 km cell whose centre lies in the box keeps NASA's values, so
    reference footprints off the aquifer are observed too (pilot Task 1.2). shp_path is not used."""
    return shapely.box(*REP_BOX)''')
sub_any('m_var.long_name = "cell centre inside the High Plains aquifer polygon (hp_bound2010, simplified 0.1 deg)"',
        'm_var.long_name = "cell centre inside the replication box (TX High Plains + SW Nebraska counties + 168 km); no polygon mask"')
sub_any('ds.title = "SMAP Enhanced L3 radiometer soil moisture and VOD (SPL3SMP_E v006), High Plains aquifer subset"',
        'ds.title = "SMAP Enhanced L3 radiometer soil moisture and VOD (SPL3SMP_E v006), TX + NE replication box (unmasked)"')
sub_any('"the aquifer polygon set to _FillValue.")', '"the replication box set to _FillValue (no polygon mask).")')

HEAD = f"""# REPLICATION copy: SMAP L3E (SPL3SMP_E) over a box around the Texas High Plains and SW Nebraska counties, no mask

A copy of `SMAP_VOD.ipynb`, built by `make_smap_rep_nb.py`; do not edit by hand. Same pipeline as the Kansas pilot run.

| Setting | Value | Why |
|---|---|---|
| Region | box lon {BOX[0]} to {BOX[2]}, lat {BOX[1]} to {BOX[3]}; **no polygon mask** | both regions' counties + 150 km (reference footprints) + 18 km (half a footprint) |
| Output | `MyDrive/MSUGWB/{RG.SMAP_FOLDER}/{RG.SMAP_PREFIX}<date>.nc` | never mixed with the Kansas or aquifer files |
| Period | mission start to today | the plan needs 2015-2024 (climatology) and 2016-2024 (panel) |

One run serves both regions: each daily granule is global, so the run time follows the days, not the box.
Run: *Run all* (Earthdata login is asked once). Rerun after any stop: it resumes after the last day written.
Afterwards copy the newest file to `H:/MSU_GWB/drive_local/MSUGWB/{RG.SMAP_FOLDER}/` and run
`python -m pilot.replication.check_inputs`.
"""
cells.insert(0, {"cell_type": "markdown", "metadata": {}, "source": HEAD.splitlines(keepends=True)})
for c in cells:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
json.dump(nb, open(DST, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("written", DST, len(cells), "cells")
