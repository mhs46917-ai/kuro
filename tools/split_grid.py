"""Split sheet images into cells at the real background gutters.

    python tools/split_grid.py OUT_DIR ROWS COLS SHEET [SHEET ...] [--skip 5,17]

Cells are numbered 01, 02, ... across all sheets in reading order (left to right,
top to bottom, sheet by sheet). --skip drops those positions (1-based) and the
remaining cells are numbered without gaps.
"""
import argparse
from pathlib import Path

from _common import Image, border_color, np


def cuts(nonbg, n, size, win=80):
    res = [0]
    for k in range(1, n):
        c = round(k * size / n)
        lo, hi = max(0, c - win), min(size, c + win)
        best, run = (0, None), 0
        for i, empty in enumerate(nonbg[lo:hi] <= 1):
            run = run + 1 if empty else 0
            if run > best[0]:
                best = (run, i)
        if best[1] is None:
            print("  no gutter near", c)
            res.append(c)
        else:
            res.append(lo + best[1] - best[0] // 2)
    res.append(size)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("rows", type=int)
    ap.add_argument("cols", type=int)
    ap.add_argument("sheets", nargs="+")
    ap.add_argument("--skip", default="")
    args = ap.parse_args()
    skip = {int(x) for x in args.skip.split(",") if x}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pos = idx = 0
    for f in args.sheets:
        im = Image.open(f).convert("RGB")
        a = np.asarray(im).astype(int)
        nb = np.abs(a - border_color(a)).sum(axis=2) > 40
        ys = cuts(nb.sum(axis=1), args.rows, im.height)
        for r in range(args.rows):
            xs = cuts(nb[ys[r]:ys[r + 1]].sum(axis=0), args.cols, im.width)
            for c in range(args.cols):
                pos += 1
                if pos in skip:
                    continue
                idx += 1
                im.crop((xs[c] + 2, ys[r] + 2, xs[c + 1] - 2, ys[r + 1] - 2)).save(out / f"{idx:02d}.png")
    print(idx, "cells")


if __name__ == "__main__":
    main()
