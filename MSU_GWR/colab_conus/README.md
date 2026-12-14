# CONUS input datasets as zarr (rainfall–recharge plan)

One Colab notebook per dataset. Each writes **one zarr v3 store** on Google Drive, holding the dataset on its
native grid for its whole record, values exactly as the provider stores them.

| Notebook | Store (in `MyDrive/MSUGWR/CONUS_zarr/`) | Grid, record | Disk (estimate) |
|---|---|---|---|
| 01 PRISM daily | `PRISM_ppt_800m_daily_CONUS.zarr` | 800 m (3105 × 7025), 1981-01-01 → latest | ~90 GB (measured 5.2 MB/day) |
| 02 gridMET daily | `gridMET_daily_CONUS.zarr` (`pet`, `etr`) | 1/24° (585 × 1386), 1979-01-01 → latest | ~6.5 GB (measured) |
| 03 SMAP L3E | `SMAP_L3E_SPL3SMP_E_v006_9km_daily_CONUS.zarr` | EASE2 9 km (290 × 627), 2015-03-31 → latest | a few GB |
| 04 SMAP/SMOS | `SMAP_SMOS_L3_NSIDC0800_v2_9km_daily_CONUS.zarr` | EASE2 9 km, 2015-03-31 → latest | a few GB |
| 05 SMAP L4 | `SMAP_L4_SPL4SMGP_v008_9km_3hourly_CONUS.zarr` | EASE2 9 km, 3-hourly, 2015-03-31 → latest | tens of GB |
| 06 Annual NLCD | `Annual_NLCD_C1V2_30m_CONUS.zarr` (`LndCov`) | 30 m (105000 × 160000), 1985–2025 | tens of GB |
| 07 LANID | `LANID_v3_30m_1997-2017_CONUS.zarr` | 30 m (95127 × 153710), 1997–2017 + derived | a few GB |
| 08 POLARIS | `POLARIS_v1_soil_1arcsec_CONUS.zarr` (sand/silt/clay mean, 6 depths) | 1″ (97200 × 212400) | several hundred GB |

## How to run

1. Put this folder on Drive as `MyDrive/MSUGWR/colab_conus/` (the notebooks copy `conus_*.py` from there).
2. Open a notebook in Colab, keep `TEST_MODE = True`, Run all. It writes the first two blocks and the last one
   into `CONUS_zarr/_test/` — check the printed STATUS and the store.
3. Set `TEST_MODE = False`, Run all. Long runs stop when Colab disconnects; **Run all again resumes** from the
   ledger. Run again later to extend a store to newer data.
4. Notebooks 03–05 need an Earthdata login: add Colab secrets `EARTHDATA_USERNAME` / `EARTHDATA_PASSWORD`.

## What makes it safe

- Each array is sharded so one shard file = one block (e.g. 32 days × the whole grid). A block is built in
  scratch, its shard copied to Drive under a temporary name, re-read, checked (size + MD5) and renamed into place;
  only then is it written to `<name>_logs/ledger.jsonl` with a CRC32 of the data. A dead runtime loses at most
  the block in progress; scratch never holds more than about one block.
- Every source file is verified before use (server size, ETag, magic bytes, MD5 where published, zip CRCs, the
  exact grid/CRS/dtype/nodata of the first file). PRISM's 2-downloads-per-24-h rule is enforced by the notebook.
- The audit cell re-reads blocks **from Drive** and must reproduce the ledger's CRC32s. `processing_status` in the
  store's attributes is `complete` only when every block is written, the audit is clean and the source has no
  newer data.
- Changing a store's layout is refused; `REBUILD = True` moves the old store aside (nothing is deleted).

## Reading

```python
import xarray as xr
ds = xr.open_zarr("/content/drive/MyDrive/MSUGWR/CONUS_zarr/PRISM_ppt_800m_daily_CONUS.zarr", consolidated=False)
```
Fill values decode to NaN and packed integers (gridMET) are scaled; `mask_and_scale=False` gives the stored values.

## Files

`conus_zarr_engine.py` (shared engine), `conus_ease2.py` (NASA 9 km products), `conus_raster.py` (30 m layers),
`src/*.py` (notebook sources — edit these, then `python build_notebooks.py`).
