"""Rebuild a single sticker (white background, enclosed whites kept) adding a white rim.

    python tools/fix_rim.py SRC DST MARGIN rim|pieces [--radius 10] [--outline 4.5]

rim     restore the drawn white rim around the character: background pixels within
        RADIUS source px outside its dark outline, below the caption (where the rim
        merges into the white background, e.g. a head poking out of a colored circle)
pieces  give every separate dark piece around the character (swirls, marks) a white
        rim of RADIUS px
"""
import argparse
from pathlib import Path

from _common import STICKER, Image, P, border_color, caption_box, keep_enclosed_white, ndimage, np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("margin", type=float)
    ap.add_argument("mode", choices=["rim", "pieces"])
    ap.add_argument("--radius", type=float, default=10)
    ap.add_argument("--outline", type=float, default=4.5)
    args = ap.parse_args()
    keep_enclosed_white()
    src = Image.open(args.src).convert("RGB")
    a = np.asarray(src).astype(int)
    lum = a @ [0.299, 0.587, 0.114]
    img = np.asarray(P.remove_background(src, tolerance=30).convert("RGBA")).copy()
    dark = lum < 110
    if args.mode == "rim":
        box = caption_box(a)
        tb = box[1] if box else 0
        below = np.arange(a.shape[0])[:, None] > tb
        near = ndimage.distance_transform_edt(~(dark & below)) <= args.radius
        keep = near & (img[..., 3] == 0) & (a.min(2) > 200)  # only cleared background, never the fill
        keep[:tb + 2] = False
        img[keep] = [255, 255, 255, 255]
    else:
        nb = np.abs(a - border_color(a)).sum(2) > 25
        lab, k = ndimage.label(nb, np.ones((3, 3)))
        sizes = ndimage.sum(nb, lab, range(1, k + 1))
        big = int(np.argmax(sizes))
        pieces = np.isin(lab, [i + 1 for i in range(k) if i != big and sizes[i] > 20]) & dark
        closed = ndimage.binary_closing(pieces, np.ones((5, 5), bool))
        ring = (ndimage.distance_transform_edt(~closed) <= args.radius) & (img[..., 3] < 255)
        img[ring] = [255, 255, 255, 255]
    im = Image.fromarray(img, "RGBA")
    im = P.clear_specks(im)
    im = im.crop(im.getbbox())
    bw, bh = P.margin_box(STICKER, args.margin)
    im = P.outline_caption(im, args.outline / min(bw / im.width, bh / im.height), bold_text=False)
    P.save_png_under_limit(P.fit_with_margin(im, STICKER, args.margin), Path(args.dst))


if __name__ == "__main__":
    main()
