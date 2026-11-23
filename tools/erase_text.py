"""Erase the caption from a cell by painting it with the background color.

    python tools/erase_text.py SRC DST [x0,y0,x1,y1]

Without a box, the caption found above the drawing is erased. With a box (cell
pixel coordinates), every non-background piece lying fully inside it is erased;
pieces that only overlap it (the character, a nearby decoration) are kept.
"""
import sys

from _common import Image, border_color, caption_box, ndimage, np


def main():
    src, dst = sys.argv[1], sys.argv[2]
    a = np.asarray(Image.open(src).convert("RGB")).astype(int)
    if len(sys.argv) > 3:
        x0, y0, x1, y1 = map(int, sys.argv[3].split(","))
    else:
        box = caption_box(a)
        if box is None:
            sys.exit("no caption found; pass a box")
        x0, y0, x1, y1 = 0, 0, a.shape[1], box[1] + 3
    ref = border_color(a)
    nb = np.abs(a - ref).sum(2) > 25
    lab, _ = ndimage.label(nb, np.ones((3, 3)))
    kill = np.zeros_like(nb)
    for i, s in enumerate(ndimage.find_objects(lab), 1):
        if s[0].start >= y0 and s[0].stop <= y1 and s[1].start >= x0 and s[1].stop <= x1:
            kill |= lab == i
    kill = ndimage.binary_dilation(kill, iterations=3)
    a[kill] = ref
    Image.fromarray(a.astype(np.uint8)).save(dst)
    print("erased box", (x0, y0, x1, y1), int(kill.sum()), "px")


if __name__ == "__main__":
    main()
