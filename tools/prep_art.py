#!/usr/bin/env python3
"""Turn any picture into TV art: 1920x1080, dimmed, on a mat, saved as a JPG.

Usage:
  python3 tools/prep_art.py IN.jpg [OUT.jpg] [--dim 0.82] [--mat 0.07] [--mat-color "#c9bca4"] [--fill]

  --dim        brightness, 1.0 = unchanged. Around 0.8 looks like a print, not a lit screen.
  --mat        mat width as a share of the screen height. 0 for no mat.
  --mat-color  the mat colour.
  --fill       crop to fill the space inside the mat instead of fitting the whole picture.

OUT defaults to IN's name with -dim-1080p.jpg. Needs Pillow: pip install pillow
"""
import argparse
import os

from PIL import Image, ImageEnhance, ImageOps

W, H = 1920, 1080


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--dim", type=float, default=0.82)
    ap.add_argument("--mat", type=float, default=0.07)
    ap.add_argument("--mat-color", default="#c9bca4")
    ap.add_argument("--fill", action="store_true")
    a = ap.parse_args()

    out = a.out or os.path.splitext(a.src)[0] + "-dim-1080p.jpg"
    pic = ImageOps.exif_transpose(Image.open(a.src)).convert("RGB")
    m = round(H * a.mat)
    box = (W - 2 * m, H - 2 * m)
    pic = ImageOps.fit(pic, box, Image.LANCZOS) if a.fill else ImageOps.contain(pic, box, Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), a.mat_color)
    canvas.paste(pic, ((W - pic.width) // 2, (H - pic.height) // 2))
    canvas = ImageEnhance.Brightness(canvas).enhance(a.dim)
    canvas.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    print(f"{out}: {W}x{H}, dim {a.dim}, mat {m}px")


if __name__ == "__main__":
    main()
