"""Build a LINE emoji ZIP: 180x180 PNGs 001..NNN plus tab.png (96x74). LINE emoji
have no main image; the tab is the one to name.

    python tools/emoji.py CELLS_DIR OUT.zip TAB_INDEX [--margin 0.05] [--outline 3] [--text-only]

Default: a character with a caption underneath; the white outline goes around the
caption only and enclosed whites (eyes) are kept.
--text-only: lettering only; the outline goes around everything, after dropping the
pale grey drop shadow such sheets draw under the lettering's white rim (left
alone it reads as an outline shifted down-right).
"""
import argparse
import tempfile
import zipfile
from pathlib import Path

from _common import Image, P, keep_enclosed_white, ndimage, np

CANVAS = (180, 180)


def stroke_under(img: Image.Image, mask: np.ndarray, r: float) -> Image.Image:
    pad = int(np.ceil(r)) + 3
    smooth = ndimage.binary_closing(np.pad(mask, pad), np.ones((5, 5), bool))
    stroke = np.clip(r + 0.5 - ndimage.distance_transform_edt(~smooth), 0, 1)
    base = np.zeros(smooth.shape + (4,), np.float32)
    base[..., :3] = 255
    base[..., 3] = stroke * 255
    layer = Image.fromarray(base.astype(np.uint8), "RGBA")
    top = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    top.paste(img, (pad, pad))
    layer.alpha_composite(top)
    return layer.crop(layer.getbbox())


def load(path: Path, text_only: bool) -> tuple[Image.Image, np.ndarray]:
    img = P.remove_background(Image.open(path), tolerance=30).convert("RGBA")
    if text_only:
        a = np.asarray(img).copy()
        rgb = a[..., :3].astype(int)
        clear = a[..., 3] == 0
        pale = ~clear & (rgb.min(2) >= 190) & (rgb.max(2) - rgb.min(2) <= 18)
        shadow = ndimage.binary_dilation(clear, iterations=0, mask=clear | pale)
        a[shadow, 3] = 0
        img = Image.fromarray(a, "RGBA")
    img = P.clear_specks(img)
    img = img.crop(img.getbbox())
    op = np.asarray(img)[..., 3] > 0
    if text_only:
        return img, op
    lab, n = ndimage.label(op, np.ones((3, 3)))
    sizes = ndimage.sum(op, lab, range(1, n + 1))
    objs = ndimage.find_objects(lab)
    face = int(np.argmax(sizes))
    fb = objs[face][0].stop
    text = np.isin(lab, [j + 1 for j, s in enumerate(objs) if s[0].start >= fb - 3 and j != face])
    return img, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cells")
    ap.add_argument("out")
    ap.add_argument("tab", type=int)
    ap.add_argument("--margin", type=float, default=0.05)
    ap.add_argument("--outline", type=float, default=3)
    ap.add_argument("--text-only", action="store_true")
    args = ap.parse_args()
    if not args.text_only:
        keep_enclosed_white()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for i, f in enumerate(sorted(Path(args.cells).glob("*.png")), 1):
            img, mask = load(f, args.text_only)
            bw, bh = P.margin_box(CANVAS, args.margin)
            img = stroke_under(img, mask, args.outline / min(bw / img.width, bh / img.height))
            P.save_png_under_limit(P.fit_with_margin(img, CANVAS, args.margin), work / f"{i:03d}.png")
            if i == args.tab:
                P.save_png_under_limit(P.fit_to_canvas(img, (96, 74)), work / "tab.png")
        names = sorted(p.name for p in work.glob("[0-9]*.png")) + ["tab.png"]
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for n in names:
                z.write(work / n, arcname=n)
    print(out, len(names), "files")


if __name__ == "__main__":
    main()
