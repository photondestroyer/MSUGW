"""Helpers for the 30 m static layers (notebooks 06-08): CRC-checked zip members, grid identity, coordinates."""
from __future__ import annotations

import os
import shutil
import zipfile

import numpy as np
import rasterio

import conus_zarr_engine as E


def extract(zip_path, member, dest_dir):
    """One member of a zip to dest_dir; zipfile verifies it against the CRC stored in the zip while reading."""
    os.makedirs(dest_dir, exist_ok=True)
    out = os.path.join(dest_dir, os.path.basename(member))
    if os.path.exists(out):
        return out
    tmp = out + ".part"
    with zipfile.ZipFile(zip_path) as z, z.open(member) as src, open(tmp, "wb") as dst:
        shutil.copyfileobj(src, dst, length=16 << 20)                # raises BadZipFile on a CRC mismatch
    os.replace(tmp, out)
    return out


def grid_of(path):
    with rasterio.open(path) as r:
        return dict(width=r.width, height=r.height, transform=tuple(r.transform)[:6], crs=r.crs.to_wkt(),
                    dtype=r.dtypes[0], nodata=r.nodata, count=r.count)


def same_grid(a, b, tol=1e-9):
    return (a["width"], a["height"], a["crs"]) == (b["width"], b["height"], b["crs"]) and \
        all(abs(x - y) <= tol * max(1.0, abs(x)) for x, y in zip(a["transform"], b["transform"]))


def check_grid(path, ref, what):
    g = grid_of(path)
    if not same_grid(g, ref) or g["dtype"] != ref["dtype"] or g["nodata"] != ref["nodata"]:
        raise E.DataIntegrityError(f"{what}: grid/dtype/nodata differ from the reference ({g} vs {ref})")
    return g


def centres(g):
    a, b, c, d, e, f = g["transform"]
    if b or d:
        raise E.DataIntegrityError(f"rotated grid {g['transform']}")
    return f + e * (np.arange(g["height"]) + 0.5), c + a * (np.arange(g["width"]) + 0.5)   # y (rows), x (cols)


def read_rows(path, r0, r1):
    from rasterio.windows import Window
    with rasterio.open(path) as r:
        return r.read(1, window=Window(0, r0, r.width, r1 - r0))
