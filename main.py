# SPDX-License-Identifier: MIT
"""Entry program: copy the rendered front page to the output directory.

The image (entry.png, drawn by render.py) sums up Thursday
3 December 2026 world news. Copying is byte-for-byte deterministic:
two runs write identical bytes. No network access.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUT.mkdir(parents=True, exist_ok=True)
shutil.copyfile(HERE / "entry.png", OUT / "entry.png")
print("wrote", OUT / "entry.png")
