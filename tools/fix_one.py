"""Rebuild a single sticker with one-off tweaks, writing a 370x320 PNG.

    python tools/fix_one.py SRC DST MARGIN [--pocket 0.6] [--box x0,y0,x1,y1] [--no-bold-text] [--outline 4.5]

--pocket   clear big enclosed background-colored pockets up to this fraction of the
           image (e.g. the inside of a ring that stayed filled with background)
--box      force the caption outline on dark or red/brown lettering inside this box
           (coordinates in the background-removed, cropped image) when automatic
           detection misses it (text touching a decoration, two-color text)
"""
import argparse
from pathlib import Path

from _common import STICKER, Image, P, np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("margin", type=float)
    ap.add_argument("--pocket", type=float)
    ap.add_argument("--box")
    ap.add_argument("--no-bold-text", action="store_true")
    ap.add_argument("--outline", type=float, default=4.5)
    args = ap.parse_args()
    if args.pocket is not None:
        P._BIG_POCKET_AREA_FRACTION = args.pocket
    img = P.remove_background(Image.open(args.src), tolerance=30).convert("RGBA")
    img = P.clear_specks(img)
    img = img.crop(img.getbbox())
    if args.box:
        x0, y0, x1, y1 = map(int, args.box.split(","))
        orig, w = P._bold_lettering, img.width

        def patched(rgb, lum, opaque):
            pad = (rgb.shape[1] - w) // 2
            dark = (lum < 110) & (rgb[..., 0] - rgb[..., 2] > 15)
            red = (rgb[..., 0] - rgb[..., 1] > 50) & (rgb[..., 0] > 120)
            sel = opaque & (dark | red)
            m = np.zeros(opaque.shape, bool)
            ys, xs = slice(pad + y0, pad + y1), slice(pad + x0, pad + x1)
            m[ys, xs] = sel[ys, xs]
            return m if args.no_bold_text else m | orig(rgb, lum, opaque)

        P._bold_lettering = patched
    bw, bh = P.margin_box(STICKER, args.margin)
    img = P.outline_caption(img, args.outline / min(bw / img.width, bh / img.height),
                            bold_text=not args.no_bold_text or bool(args.box))
    P.save_png_under_limit(P.fit_with_margin(img, STICKER, args.margin), Path(args.dst))


if __name__ == "__main__":
    main()
