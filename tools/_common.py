"""Shared helpers for the one-off scripts in tools/ (run them from the repo root)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402

from line_sticker import processor as P  # noqa: E402

STICKER = (370, 320)


def border_color(a: np.ndarray) -> np.ndarray:
    return np.median(np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]), axis=0)


def keep_enclosed_white() -> None:
    """Never clear pockets enclosed by the drawing: eye whites, speech bubbles and white
    characters share the background color and would otherwise turn transparent."""
    P._BIG_POCKET_AREA_FRACTION = 0
    orig = P._color_key_background
    P._color_key_background = lambda img, tol, *a, **k: orig(img, tol, max_enclosed_size=0)


def caption_box(a: np.ndarray, threshold: int = 25):
    """Rows/columns of the caption: the pieces sitting above the largest drawing.
    Returns (top, bottom, left, right) or None."""
    nb = np.abs(a - border_color(a)).sum(2) > threshold
    lab, k = ndimage.label(nb, np.ones((3, 3)))
    if k == 0:
        return None
    objs = ndimage.find_objects(lab)
    sizes = ndimage.sum(nb, lab, range(1, k + 1))
    big = int(np.argmax(sizes))
    top = objs[big][0].start
    tx = [s for i, s in enumerate(objs) if s[0].stop <= top + 5 and sizes[i] > 8]
    if not tx:
        return None
    return (min(s[0].start for s in tx), max(s[0].stop for s in tx),
            min(s[1].start for s in tx), max(s[1].stop for s in tx))
