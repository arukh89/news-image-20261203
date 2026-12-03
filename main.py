# SPDX-License-Identifier: MIT
"""Publish the finished front page for Thursday 3 December 2026.

render.py draws entry.png next to this file. The entry program's
only job is to place those exact bytes where the harness expects
them: $MAKEFUN_OUTPUT_DIR when set, /output otherwise. It reads
nothing from the network and writes nothing else, so repeated
runs produce identical output.
"""
import os
from pathlib import Path

SOURCE = Path(__file__).with_name("entry.png")


def destination() -> Path:
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"


def main() -> None:
    target = destination()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(SOURCE.read_bytes())
    print(f"entry.png -> {target} ({target.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
