"""Build a sticker ZIP for a white or pale character on a white background.

    python tools/build_white.py CELLS_DIR OUT.zip MARGIN MAIN.png TAB.png [--walls 19,31] [--outline 4.5]

Unlike the main CLI it never clears pockets enclosed by the drawing (the body,
eye whites and speech bubbles share the background color) and finds captions
only as the text line on top (thick character outlines are not text).
--walls names cells (by file stem) whose body outline is open at the bottom
(bust crops): the image is cut where the drawing ends so that edge closes the body.
MARGIN as in the CLI: 0.085 standard size, 0.168 = 80%, 0.2676 = 70% of 80%.
"""
import argparse
import tempfile
import zipfile
from pathlib import Path

from _common import STICKER, Image, P, border_color, keep_enclosed_white, np


def close_bottom(src: Image.Image) -> Image.Image:
    a = np.asarray(src).astype(int)
    rows = np.nonzero((np.abs(a - border_color(a)).sum(2) > 40).sum(1) > 1)[0]
    w = src.width
    best = None
    for cut in range(rows[-1] + 1, rows[-1] - 25, -1):  # the cut keeping the most pixels closes the body
        pad = Image.new("RGB", (w, cut + 3), (0, 0, 0))
        pad.paste(src.crop((0, 0, w, cut)), (0, 0))
        n = int((np.asarray(P.remove_background(pad, tolerance=30))[..., 3] > 0).sum())
        if best is None or n > best[0] * 1.02:
            best = (n, cut)
    return src.crop((0, 0, w, best[1]))


def load(path: Path, margin: float, outline: float, wall: bool) -> Image.Image:
    src = Image.open(path).convert("RGB")
    if wall:
        src = close_bottom(src)
    w, h = src.size
    padded = Image.new("RGB", (w, h + 3), (0, 0, 0))  # dark strip: the bottom edge acts as a wall
    padded.paste(src, (0, 0))
    img = P.remove_background(padded, tolerance=30).convert("RGBA").crop((0, 0, w, h))
    img = P.clear_specks(img)
    img = img.crop(img.getbbox())
    bw, bh = P.margin_box(STICKER, margin)
    return P.outline_caption(img, outline / min(bw / img.width, bh / img.height), bold_text=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells")
    ap.add_argument("out")
    ap.add_argument("margin", type=float)
    ap.add_argument("main")
    ap.add_argument("tab")
    ap.add_argument("--walls", default="")
    ap.add_argument("--outline", type=float, default=4.5)
    args = ap.parse_args()
    keep_enclosed_white()
    walls = {x for x in args.walls.split(",") if x}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cache = {}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for f in sorted(Path(args.cells).glob("*.png")):
            img = cache[f.resolve()] = load(f, args.margin, args.outline, f.stem in walls)
            P.save_png_under_limit(P.fit_with_margin(img, STICKER, args.margin), work / f"{f.stem}.png")
        def pick(p):
            p = Path(p).resolve()
            return cache.get(p) or load(p, args.margin, args.outline, p.stem in walls)
        P.save_png_under_limit(P.fit_to_canvas(pick(args.main), (240, 240)), work / "main.png")
        P.save_png_under_limit(P.fit_to_canvas(pick(args.tab), (96, 74)), work / "tab.png")
        names = ["main.png", "tab.png"] + sorted(p.name for p in work.glob("[0-9]*.png"))
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for n in names:
                z.write(work / n, arcname=n)
    print(out, len(names), "files")


if __name__ == "__main__":
    main()
