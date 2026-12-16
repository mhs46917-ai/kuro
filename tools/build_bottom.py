"""Sticker set whose captions sit BELOW the character: build_bottom.py WORKDIR MARGIN N_TEXT MAIN_IDX
(WORKDIR/sorted/01..40.png, text stickers first). Flips each text sticker, outlines the caption, flips back."""
import sys, zipfile
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
from pathlib import Path
from PIL import Image, ImageOps
import line_sticker.processor as P
sys.path.insert(0, str(Path(__file__).parent))
from _common import keep_enclosed_white
keep_enclosed_white()  # keep fills/eye whites/doors that match the background
from line_sticker.constants import MAIN_SIZE, TAB_SIZE, STICKER_MAX_SIZE
S = Path(sys.argv[1]); margin = float(sys.argv[2]); n_text = int(sys.argv[3]); main_i = int(sys.argv[4])
out = S / "out"; out.mkdir(exist_ok=True)
def load(i):
    img = P.remove_background(Image.open(S / "sorted" / f"{i:02d}.png"), tolerance=30).convert("RGBA")
    img = P.clear_specks(img); img = img.crop(img.getbbox())
    if i <= n_text:
        bw, bh = P.margin_box(STICKER_MAX_SIZE, margin)
        scale = min(bw / img.width, bh / img.height)
        img = ImageOps.flip(P.outline_caption(ImageOps.flip(img), 4.5 / scale, bold_text=False))
    return img
paths = []
cache = {}
for i in range(1, 41):
    cache[i] = load(i)
    p = out / f"{i:02d}.png"
    P.save_png_under_limit(P.fit_with_margin(cache[i], STICKER_MAX_SIZE, margin), p); paths.append(p)
P.save_png_under_limit(P.fit_to_canvas(cache[main_i], MAIN_SIZE), out / "main.png")
P.save_png_under_limit(P.fit_to_canvas(cache[main_i], TAB_SIZE), out / "tab.png")
with zipfile.ZipFile(S / "stamp_80.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(out / "main.png", "main.png"); z.write(out / "tab.png", "tab.png")
    for p in paths: z.write(p, p.name)
W, H, cols = 185, 160, 8
sheet = Image.new("RGB", (W * cols, H * 5), (128, 128, 128))
for i in range(1, 41):
    im = Image.open(out / f"{i:02d}.png").convert("RGBA").resize((W, H)); r, c = divmod(i - 1, cols)
    sheet.paste(im, (c * W, r * H), im)
sheet.save(S / "contact.png")
