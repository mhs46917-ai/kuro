# Where to edit images

The user wants image editing done on their own PC. If this session runs in a cloud
container (Claude Code on the web / a remote environment: `CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE`
or other `CLAUDE_CODE_REMOTE_*` variables are set), ask the user before processing any
image (cutting out backgrounds, erasing text, building ZIPs) and wait for a yes. On the
user's own PC, go ahead without asking.

# Sticker set defaults

Unless the user says otherwise, build every LINE sticker set at the agreed size and with outlined captions:

```
python -m line_sticker.cli process <cells_dir> -o <zip> --margin 0.085 --text-outline 4.5 --main <cell> --tab <cell>
```

- `--margin 0.085`: each sticker's content (caption + character) is fit inside the 370x320 canvas leaving 8.5% of each dimension empty on every side (about 27px top/bottom, content ~266px tall). The user settled on this after 0.23 and 0.175 both looked too small. Size from this margin, not from a fixed scale, so sets from different source resolutions look the same.
- `--text-outline 4.5`: white outline, 4.5px at sticker size, around the caption text drawn into the artwork.
- Add `--trim 3` for single full-frame images (not grid cells), which often have a dark 1-2px compression rim.
- Grid images: split into cells first at the real background gutters per row (and inside white grid lines when present), skipping the cells the user asks to drop.
- Add `--no-bold-text` for characters with big solid dark patches (pug ears and black face mask): otherwise those are taken for bold lettering and get a white outline around the head and ears. Check the contact sheet for white rims on ears/heads.

# Helper scripts (tools/)

Run from the repo root with the venv's python. Each script's docstring has the details.

- `tools/split_grid.py OUT ROWS COLS SHEETS... [--skip N,..]`: cut sheets (3x3, 2x3, 3x4...) into cells at the background gutters, numbered across all sheets in reading order.
- `tools/erase_text.py SRC DST [box]`: erase the caption (for "テキスト文字のみ消して"); decorations next to the text are kept unless fully inside the box. Check the result: a "!" or "?" beside the text may need a wider box.
- `tools/build_white.py CELLS OUT.zip MARGIN MAIN TAB [--walls stems]`: the whole set for white/pale characters on a white background (keeps body fill, eye whites, bubbles). `--walls` for bust crops whose body is open at the bottom.
- `tools/fix_one.py SRC DST MARGIN [--pocket F] [--box ..] [--no-bold-text]`: redo one sticker when a ring's inside stays filled (`--pocket 0.6`) or a caption got no outline (`--box`).
- `tools/fix_rim.py SRC DST MARGIN rim|pieces`: restore a drawn white rim around the character, or give separate marks (swirls) a white rim.
- `tools/emoji.py CELLS OUT.zip TAB_INDEX [--text-only]`: LINE emoji (180x180, 001..NNN + tab.png, no main image).

Set conventions the user asks for:
- Sizes are given as a percent of standard: 80% = `--margin 0.168`, 70% = `0.21`, 90% = `0.127`. "No-text ones at 70%" after an 80% set meant 70% of their current size: `0.2676`.
- "テキスト文字あり、なしで並び替え": text stickers first, then no-text (including ones whose text was erased), each in original order. The main/tab cell keeps its new number.
- Check a grey-background contact sheet before sending: captions all outlined, no white rims on characters, eye whites and bubbles not transparent.
- Sheets whose captions are BELOW the character (the other tools assume captions above): `tools/erase_text_bottom.py SRC DST` erases them; `tools/build_bottom.py WORKDIR MARGIN N_TEXT MAIN_IDX` builds the ZIP with the caption outlined (the default CLI would outline the head instead).
