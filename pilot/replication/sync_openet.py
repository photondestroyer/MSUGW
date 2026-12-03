"""Copy an OpenET export from Google Drive (G:) to the local drive while the Colab export is still writing it.
A file is copied once its size has not changed for one polling interval; the copy goes to a .part name, is opened
(rep_et.open_tile: frame, processing status, May-September months present) and only then renamed. Stops when the
destination holds `expected` files, or after `max_hours`. Never deletes or edits anything at the source.
Run (detached, survives closing Claude):
  python -m pilot.replication.sync_openet <src> <dst> <expected> [max_hours]
"""
import glob
import os
import shutil
import sys
import time


def rel_files(root):
    return {os.path.relpath(p, root).replace("\\", "/"): os.path.getsize(p)
            for p in glob.glob(f"{root}/[0-9][0-9][0-9][0-9]/*/*.nc")}


def verify(path):
    from .rep_et import open_tile
    ds = open_tile(path)                        # raises unless status and months are right
    ds.close()


def main(src, dst, expected, max_hours=36.0, wait=300):
    t0, seen = time.time(), {}
    while time.time() - t0 < max_hours * 3600:
        have = rel_files(dst)
        if len(have) >= expected:
            print(f"done: {len(have)} files", flush=True)
            return
        for rel, size in rel_files(src).items():
            if have.get(rel) == size:
                continue
            if seen.get(rel) != size:            # not stable yet: check again next round
                seen[rel] = size
                continue
            out = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(os.path.join(src, rel), out + ".part")
            try:
                verify(out + ".part")
            except Exception as e:               # keep the source; retry next round
                os.remove(out + ".part")
                print(f"FAILED check {rel}: {e}", flush=True)
                seen.pop(rel, None)
                continue
            os.replace(out + ".part", out)
            print(f"{time.strftime('%H:%M:%S')} copied {rel} ({size / 1e6:.0f} MB); {len(rel_files(dst))}/{expected}",
                  flush=True)
        time.sleep(wait)
    print(f"stopped after {max_hours} h with {len(rel_files(dst))}/{expected} files", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 36.0)
