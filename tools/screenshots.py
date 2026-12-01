#!/usr/bin/env python3
"""Build the screenshots/ set from the committed artwork.

01-cover.png is the artwork itself; 02/03 are the 128 px and 64 px
game-icon previews the design spec asks the site to show. Everything
is generated from image.png by this script — nothing is copied in
from outside the repository.
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)

art = Image.open(ROOT / "image.png")
assert art.size == (1024, 1024), art.size
art.save(OUT / "01-cover.png", format="PNG", optimize=True)
art.resize((128, 128), Image.LANCZOS).save(OUT / "02-icon-128.png",
                                            format="PNG", optimize=True)
art.resize((64, 64), Image.LANCZOS).save(OUT / "03-icon-64.png",
                                         format="PNG", optimize=True)
for name in ("01-cover.png", "02-icon-128.png", "03-icon-64.png"):
    p = OUT / name
    print(f"{name}: {Image.open(p).size} {p.stat().st_size} bytes")
