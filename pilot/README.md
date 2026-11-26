# pilot: groundwater thickness and the drought response of irrigated ET

Question: does irrigated ET respond differently to drought where the aquifer is thin?

| Round | Sample | Status | Report |
|---|---|---|---|
| 1, pilot | Kansas 2016-2024 | exploratory; frozen run of 17 November 2026 | `pilot_test_summary.docx` |
| 2, replication | Kansas 2011-2015, SW Nebraska, Texas High Plains | confirmatory (`analysis_plan.md`); follow-ups are exploratory | `round2_replication_summary.docx`, `aquifer_thickness_TX_NE_summary.docx` |

Kansas 2016-2024 is never pooled with the confirmatory samples.

## Documents

| What | Where |
|---|---|
| Pilot protocol | `GW_ET_High_Plains_pilot.docx` (repo root) |
| Round 2 task list | `Next stpes.docx` (repo root) |
| Committed analysis plan; section 10 lists every dated departure | `pilot/analysis_plan.md` |
| Decision logs | `pilot/decisions.yaml` (pilot), `pilot/replication/decisions_rep.yaml` (Round 2) |
| Definitions and decisions, generated from code | `docs/pilot/DEFINITIONS.md`, `docs/pilot/DECISIONS.md` |
| Design | `docs/superpowers/specs/2026-11-14-pilot-design.md` |
| Source data inventory | `pilot test/README_datasets.md` |

## Folder structure

```
pilot/
  __main__.py          command line: python -m pilot <command>
  config.py            paths, years, run modes: the one file that says where and how a run happens
  decisions.py/.yaml   decision log
  definitions.py       every pilot term as code (never re-implemented elsewhere)
  blinding.py          the only gate through which pilot ET reaches disk
  pipeline.py          task graph of the pilot
  freeze.py/.json      the freeze: sample, exclusions, formulas, thresholds
  docs_gen.py          writes docs/pilot/DEFINITIONS.md and DECISIONS.md
  sync.py              copies Colab inputs to Google Drive
  renv_setup.py        isolated R environment for Task 0.3
  analysis_plan.md     Round 2 plan
  *.docx               reports

  core/                runner, provenance, logging, file and NetCDF I/O
  common/              grids, cells, zonal statistics, input readers, statistics, report writer
  phase0/              counties, manifest, cells and masks, benchmark, blinding audit
  phase1/              weather, SMAP footprints and S, ET extraction, wells, support tables
  phase2/              feasibility checks 2.1-2.9, memo, paper items
  phase3/              Kansas models, run after the freeze
  replication/         Round 2: inputs, tests and follow-ups for the replication samples
  tests/               definitions, unit, blinding and end-to-end tests
  results/             small outputs (tables, figures, README per run)
```

Related folders outside `pilot/`:

| Folder | Content | In git |
|---|---|---|
| `Colab notebooks/` | OpenET and SMAP exports and the scripts that generate them | see `.gitignore` |
| `pilot test/` | source datasets | no |
| `H:\MSU_GWB\pilot_out\` | large intermediate files (parquet, per-task folders) | outside the repo |

Do not rename `pilot test/` or move source files: their paths are part of each frozen output's signature, and the Kansas results can then no longer be found. The same holds for editing a module that a frozen stage lists (including `common/stats.py`).

## phase3: Kansas models

| Module | What it does |
|---|---|
| `main_models.py`, `main_figs.py` | frozen pilot models C1, P1, J1, T1 and figures |
| `explore_t1_by_month.py`, `extensive_margin*.py` | exploratory: T1 by month; irrigated area by thickness |
| `stage1.py` | corrected uncertainty for Kansas 2016-2024 |
| `pixel_et.py`, `stage2_primary.py`, `stage2_secondary.py` | ET over baseline-irrigated pixels; primary and secondary tests |
| `wimas_panel.py`, `wimas_models.py`, `wimas_task12.py`, `wimas_check50.py` | reported pumping and irrigated acres; 50-unit check |
| `ott_check.py`, `extensive_drought.py` | pumping against Net ET; retirement of irrigation in drought |

## replication: Round 2

| Step | Modules | Reads confirmatory ET |
|---|---|---|
| Regions and inputs | `regions.py`, `check_inputs.py`, `rep_cells.py`, `ks_2011_2015.py` | no |
| Thickness and its checks | `rep_thickness.py`, `kriging_test.py`, `base_check_tx.py`, `datum_check.py` | no |
| Limits, support, power | `rep_limits.py`, `support_sheet.py` | no |
| ET | `version_check.py` (2016 and 2022 only), `rep_et.py` | `rep_et` only |
| Tests | `primary_b.py` (Option B, the plan's primary), `option_a.py` and `pool_a.py` (Option A), `secondary_b.py`, `sm_contrast.py`, `rep_monthly.py` | yes |
| Exploratory | `ks_2016_2024.py`, `demand_tracking.py`, `yearly_gap.py`, `factor_importance.py` | - |
| Records | `data_dictionary.py` | schemas only |

## Results

```
results/
  main_2026-11-17/             frozen pilot run, one folder per task
  complete_round_2026_11/
    inputs/                    input coverage checks
    requests/                  data request and hand-check lists
    stage1/  stage2/           Kansas Round 2 (stage2: pixel_et, primary, secondary, wimas, extensive_drought)
    replication/
      <sample>/                inputs, thickness, monthly_models per sample
      primary_B*/  secondary_B*/  sm_contrast*/
      option_a/  option_A_pool*/
      demand_tracking/  yearly_gap/  factor_importance/
      version_check/  datum_check/  literature/
      figures/  figures_300dpi/
      data_dictionary.csv      column meanings
```

Folder suffixes:

| Suffix | Meaning | Set with |
|---|---|---|
| `_dxirr` | completed model, adds deficit x irrigated (departure made after the results) | `REP_DXIRR=1` |
| `_necsd` | Nebraska thickness with UNL-CSD wells added | `REP_NECSD=1` |
| `_kansas_2016_2024` | that sample alone, exploratory | `REP_SAMPLES=kansas_2016_2024` |

Other switches: `REP_CORRECT=1` (WIMAS thickness-error correction), `REP_ET_MONTHS=5,9` (extra months for the monthly
models), `REP_ET_AGGREGATE_ONLY=1` (rebuild cell-year ET without reading tiles).

`.gitignore` excludes `*.csv`, `*.json`, `*.txt` and `*.npz`, so a new result table needs `git add -f <file>`.

## Rules, and how the code keeps them

1. **Blinding** (pilot): dry flags come from weather and soil moisture only. `blinding.gate()` lets through rainfed rows
   and cohort rows of non-dry months; dry cohort ET is dropped in memory. `python -m pilot audit` fails on a leak.
2. **Freeze**: dry cohort ET is read only in `main` mode, after `freeze.json`.
3. **Order** (Round 2): the plan was committed before any Texas, Nebraska or Kansas 2011-2015 ET was read. Later
   changes are dated rows in plan section 10.
4. **ET release**: OpenET v2.1
5. **Decision log**: a task on real data stops while a decision it uses is `proposed`; every output's sidecar records
   the log's MD5 and the commit.
6. **Targets are reported, not enforced**: checks write observed value next to target.
7. **Texas** is reported without thickness-error correction (plan section 7).

## How to run (PowerShell, from `H:\MSU_GWB\datasets`)

| `PILOT_RUN_MODE` | Meaning | Output root under `pilot_out\` |
|---|---|---|
| `test` (default) | synthetic data | synthetic folder |
| `smoke` | one county, a code test, never a result | `_smoke\` |
| `stage2` | processing-test counties (D27) | `_stage2\` |
| `stage3` | all Kansas, blinded | root |
| `main` | after the freeze; also Round 2 | `_main\` |

Other settings: `PILOT_RUN_ENV` (`local` or `colab`), `PILOT_LOCAL_DRIVE` (default `G:/My Drive/MSUGWB`),
`PILOT_LOCAL_OUT` (default `H:/MSU_GWB/pilot_out`).

### Pilot tasks

```powershell
python -m pilot decisions
python -m pilot status
python -m pilot preflight
python -m pilot test
python -m pilot audit
```

```powershell
$env:PILOT_RUN_MODE = "smoke"; python -m pilot run all
```

```powershell
python -m pilot decisions fix all --by "<your name>"
```

```powershell
$env:PILOT_RUN_MODE = "stage3"; python -m pilot run all
```

Task order: counties, 0.1, 0.4, 0.2, then 1.1, 1.5, 1.2, 1.3, dry, sample, then 1.4, et_cells, 1.6, 1.7, then
2.1-2.9, memo, paper, fig_thick. `run all` leaves out Task 0.3, which needs R (`python -m pilot r-env --dry-run`).
A stopped run continues with the same command.

### Round 2 modules

Each module's docstring gives its inputs and outputs, and most give the exact command.

```powershell
$env:PILOT_RUN_MODE = "main"; $env:PILOT_LOCAL_DRIVE = "H:/MSU_GWB/drive_local/MSUGWB"
```

```powershell
python -m pilot.replication.primary_b
```

```powershell
$env:REP_DXIRR = "1"; python -m pilot.replication.primary_b; Remove-Item Env:REP_DXIRR
```


## Irrigation maps

LANID is primary (D06) and decides which cell-years are irrigated; AIM-HPA is the secondary check. Reference
footprints (D12) are labelled from AIM-HPA 2011-2015.

