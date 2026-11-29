#!/usr/bin/env python3
"""Unify Slicer branding for the OrcaSlicer base: replaces the Orca app icon, splash logo and
window/taskbar images with the Unify "U" tile (same mark as gen_u.py). Run from the repo root:
    python3 unify/branding/brand_orca.py
Needs Pillow. The generated files are committed, so builds do not need to run this."""
import io, pathlib, struct, sys
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gen_u import POLY, splash_svg  # the U mark in a 140-unit box

ROOT = pathlib.Path(__file__).resolve().parents[2]
IMG = ROOT / "resources" / "images"
TILE = (23, 23, 23, 255)   # #171717, as in the Snapmaker-based Unify icon
GLYPH = (255, 255, 255, 255)


def tile(size, gray=False):
    k = 8
    S = size * k
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 20 / 140), fill=TILE)
    d.polygon([(x * S / 140, y * S / 140) for x, y in POLY], fill=GLYPH)
    im = im.resize((size, size), Image.LANCZOS)
    if gray:
        a = im.getchannel("A")
        im = im.convert("L").convert("RGBA")
        im.putalpha(a)
    return im


def png(name, size=None, gray=False):
    p = IMG / name
    if size is None:
        size = Image.open(p).size[0] if p.exists() else 256
    tile(size, gray).save(p, optimize=True)
    print("  U logo:", name, size)


def write_icns(dst):
    frames = [(b"icp4", 16), (b"icp5", 32), (b"icp6", 64), (b"ic07", 128), (b"ic08", 256), (b"ic09", 512),
              (b"ic10", 1024), (b"ic11", 32), (b"ic12", 64), (b"ic13", 256), (b"ic14", 512)]
    out = b""
    for t, size in frames:
        b = io.BytesIO(); tile(size).save(b, "PNG", optimize=True); b = b.getvalue()
        out += t + struct.pack(">I", len(b) + 8) + b
    dst.write_bytes(b"icns" + struct.pack(">I", len(out) + 8) + out)
    print("  U logo:", dst.relative_to(ROOT))


def write_ico(dst):
    tile(256).save(dst, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("  U logo:", dst.relative_to(ROOT))


def main():
    for p in sorted(IMG.glob("OrcaSlicer*.png")):
        png(p.name, gray="grayscale" in p.name)
    write_icns(ROOT / "resources" / "Icon.icns")
    write_icns(IMG / "OrcaSlicer.icns")
    for name in ("OrcaSlicer.ico", "OrcaSlicerTitle.ico", "OrcaSlicer-mac_256px.ico"):
        write_ico(IMG / name)
    svg = splash_svg()
    for name in ("splash_logo.svg", "splash_logo_dark.svg", "OrcaSlicer.svg"):
        (IMG / name).write_text(svg)
        print("  U logo:", name)


if __name__ == "__main__":
    main()
