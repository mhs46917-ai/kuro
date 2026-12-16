"""Erase a caption that sits BELOW the drawing: erase_text_bottom.py SRC DST."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from _common import Image, border_color, ndimage, np
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert("RGB")).astype(int)
ref = border_color(a)
nb = np.abs(a - ref).sum(2) > 25
lab, k = ndimage.label(nb, np.ones((3, 3)))
objs = ndimage.find_objects(lab)
sizes = ndimage.sum(nb, lab, range(1, k + 1))
big = int(np.argmax(sizes)); bot = objs[big][0].stop
kill = np.zeros_like(nb); n = 0
for i, s in enumerate(objs):
    if s[0].start >= bot - 5 and sizes[i] > 8 and i != big:
        kill |= lab == i + 1; n += 1
kill = ndimage.binary_dilation(kill, iterations=3)
out = a.copy(); out[kill] = ref
Image.fromarray(out.astype("uint8")).save(dst)
print(src[-6:], "erased pieces", n)
