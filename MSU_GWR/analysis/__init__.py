"""Rainfall-recharge analysis package for CONUS groundwater wells.

Implements Stages 1-4 of the research plan with strict anti-leakage checks,
non-destructive quality flagging, and chunk-aligned streaming I/O.
"""

from __future__ import annotations

import os
import sys

VENV_SITE_PACKAGES = r"H:\MSU_GWR\scope_pull\.venv\Lib\site-packages"
if os.path.isdir(VENV_SITE_PACKAGES) and VENV_SITE_PACKAGES not in sys.path:
    sys.path.insert(0, VENV_SITE_PACKAGES)
