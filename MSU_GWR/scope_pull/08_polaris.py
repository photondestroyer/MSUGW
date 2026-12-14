"""polaris_soil_texture_wells.nc - POLARIS v1.0 sand, silt and clay (% , mean) at six depths in the 1-arc-second
(~30 m) cell containing each study well. Each tile is read remotely (HTTP range reads, nothing downloaded whole),
once per layer for all wells in it, and must have the expected size, transform, CRS, dtype and nodata."""
import os
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import rasterio

import ptx
from ptx import E

log, run, pieces = ptx.start("polaris")
BASE = "http://hydrology.cee.duke.edu/POLARIS/PROPERTIES/v1.0"          # the site's https certificate does not verify
VARS, STAT = ("sand", "silt", "clay"), "mean"
DEPTHS = ("0_5", "5_15", "15_30", "30_60", "60_100", "100_200")
w = ptx.wells()
TILES = defaultdict(list)                                    # (lat_bottom, lon_left) -> well indices
for i, (la, lo) in enumerate(zip(w["lat"], w["lon"])):
    TILES[(int(np.floor(la)), int(np.floor(lo)))].append(i)
ENV = dict(GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="5", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
           CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")


def name(la, lo):
    return f"lat{la}{la + 1}_lon{lo}{lo + 1}.tif"


def sample(var, depth, key):
    la, lo = key
    idx = TILES[key]
    url = f"/vsicurl/{BASE}/{var}/{STAT}/{depth}/{name(la, lo)}"
    with rasterio.Env(**ENV):
        try:
            r = rasterio.open(url)
        except rasterio.errors.RasterioIOError as e:
            if "404" in str(e) or "does not exist" in str(e):
                return idx, None                               # no tile (ocean/border): fill
            raise
        with r:
            t = tuple(r.transform)[:6]
            ok = (r.width, r.height, r.dtypes[0], r.nodata, r.crs.to_epsg()) == (3600, 3600, "float32", -9999.0, 4326) \
                and abs(t[0] - 1 / 3600) < 1e-12 and abs(t[2] - lo) < 1e-9 and abs(t[5] - (la + 1)) < 1e-9
            if not ok:
                raise E.DataIntegrityError(f"{url}: not the expected 1-arc-second tile")
            return idx, np.array([v[0] for v in r.sample(zip(w["lon"][idx], w["lat"][idx]))], "float32")


for var in VARS:
    for depth in DEPTHS:
        key = f"{var}_{depth}"
        if pieces.done(key):
            continue
        out = np.full(len(w["lat"]), -9999.0, "float32")
        for attempt in range(1, 4):
            try:
                with ThreadPoolExecutor(16) as ex:
                    for idx, vals in ex.map(lambda k: sample(var, depth, k), list(TILES)):
                        if vals is not None:
                            out[idx] = vals
                break
            except rasterio.errors.RasterioIOError as e:
                log.warning("%s attempt %d: %s", key, attempt, e)
                if attempt == 3:
                    raise E.PipelineStop(f"POLARIS {key} could not be read ({e}); run again to resume")
        pieces.save(key, {key: out})
        log.info("%s: %d wells with a value", key, int((out != -9999).sum()))

top = dict(zip(DEPTHS, (0, 5, 15, 30, 60, 100)))
bot = dict(zip(DEPTHS, (5, 15, 30, 60, 100, 200)))
variables = {v: dict(dims=("well", "depth"), dtype="float32", fill=np.float32(-9999.0),
                     attrs=dict(units="%", long_name=f"POLARIS {v} percentage ({STAT})")) for v in VARS}
placements = [(f"{v}_{d}", {v: (slice(None), j)}) for v in VARS for j, d in enumerate(DEPTHS)]


class Renamed:                                                # each piece holds one array named <var>_<depth>
    index = pieces.index

    @staticmethod
    def load(key):
        a = pieces.load(key)[key]
        return {key.split("_")[0]: a}


Renamed.index = {k: dict(e, crc={k.split("_")[0]: e["crc"][k]}) for k, e in pieces.index.items()}
ptx.write_nc(os.path.join(ptx.OUT, "polaris_soil_texture_wells.nc"), dict(well=len(w["lat"]), depth=len(DEPTHS)),
             dict(ptx.well_coords(w),
                  depth=(("depth",), np.array([top[d] for d in DEPTHS], "int16"), dict(units="cm", long_name="layer top")),
                  depth_bottom=(("depth",), np.array([bot[d] for d in DEPTHS], "int16"), dict(units="cm"))),
             variables, placements, Renamed,
             dict(title="POLARIS v1.0 soil texture at the study wells", source=BASE,
                  references="Chaney et al. 2019, Water Resour. Res. 55, 2916-2938, doi:10.1029/2018WR022797"))
