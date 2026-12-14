# -*- coding: utf-8 -*-
"""マニュアル定義（manuals/<slug>.py の MANUAL）から Markdown と PDF を生成する。

レイアウト・配色はすべてここに集約しているので、マニュアルを増やすときは
manuals/ にデータを1ファイル足すだけでよい。
"""
import io
import os
import re

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)

from jp_font import register_japanese_font

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, "docs")
IMAGES_ROOT = os.path.join(DOCS, "images")

CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"

NAVY = colors.HexColor("#1f3a5f")
ACCENT = colors.HexColor("#c0392b")
LIGHT = colors.HexColor("#eef2f7")
LINE = colors.HexColor("#c8d2de")
GREY = colors.HexColor("#666666")

MARGIN = 16 * mm
PW, PH = A4
FRAME_W = PW - 2 * MARGIN


def step_number(i):
    return CIRCLED[i] if i < len(CIRCLED) else f"({i + 1})"


def image_dir(manual):
    return os.path.join(IMAGES_ROOT, manual["slug"])


# --------------------------------------------------------------------------
# Markdown
# --------------------------------------------------------------------------

def _plain(text):
    return re.sub(r"</?b>", "**", text)


def _build_markdown_sheet(manual):
    """表裏1枚もの（sheet レイアウト）の Markdown。"""
    slug = manual["slug"]
    out = [f'# {manual["title"]}', ""]
    if manual.get("meta"):
        out += ["| 項目 | 内容 |", "| --- | --- |"]
        out += [f"| {k} | {v} |" for k, v in manual["meta"]]
        out.append("")
    out += [f'> 印刷用PDF：[{manual["title"]}.pdf]({manual["title"]}.pdf)（A4 両面1枚）', ""]

    for page in manual["pages"]:
        out += ["---", "", f'## {page["side"]}　{page["title"]}', ""]
        if page.get("highlight"):
            out += [f'> ⏰ **{_plain(page["highlight"])}**', ""]
        if page.get("lead"):
            out += [_plain(page["lead"]), ""]
        for i, step in enumerate(page["steps"], start=1):
            out += [f'{i}. {_plain(step["text"])}']
            if step.get("image"):
                out += ["", f'![{page["title"]}{i}](images/{slug}/{step["image"]})', ""]
        out.append("")
        if page.get("image"):
            out += [f'![{page["title"]}](images/{slug}/{page["image"]})', ""]
        for note in page.get("notes", []):
            out += [f'> ⚠️ {_plain(note)}', ""]

    path = os.path.join(DOCS, f'{manual["title"]}.md')
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return path


def build_markdown(manual):
    if manual.get("layout") == "sheet":
        return _build_markdown_sheet(manual)
    slug = manual["slug"]
    out = [f'# {manual["title"]}', ""]

    if manual.get("meta"):
        out += ["| 項目 | 内容 |", "| --- | --- |"]
        out += [f"| {k} | {v} |" for k, v in manual["meta"]]
        out.append("")

    out += [f'> 印刷用PDF：[{manual["title"]}.pdf]({manual["title"]}.pdf)', "", "---", ""]

    n = 0
    if manual.get("purpose"):
        n += 1
        out += [f"## {n}. 目的", "", manual["purpose"], ""]

    freq = manual.get("frequency")
    if freq:
        n += 1
        out += [f"## {n}. 清掃頻度", "",
                "| " + " | ".join(freq["columns"]) + " |",
                "| " + " | ".join("---" for _ in freq["columns"]) + " |"]
        for row in freq["rows"]:
            out.append("| " + " | ".join(c.replace("\n", "<br>") for c in row) + " |")
        out.append("")

    if manual.get("preparation"):
        n += 1
        out += [f"## {n}. 事前準備", ""] + [f"- {x}" for x in manual["preparation"]] + [""]

    if manual.get("safety"):
        n += 1
        out += [f"## {n}. 安全上の注意", ""]
        for i, x in enumerate(manual["safety"]):
            if i:
                out.append(">")
            out.append(f"> ⚠️ {_plain(x)}")
        out += ["", "---", ""]

    n += 1
    out += [f"## {n}. 作業手順", ""]
    for i, step in enumerate(manual["steps"]):
        num = step_number(i)
        out += [f'### 手順{num} {step["title"]}', ""]
        out += [_plain(l) for l in step["lines"]]
        out.append("")
        if step.get("images"):
            for item in step["images"]:
                cap = item.get("caption", step["title"])
                out += [f'![{cap}](images/{slug}/{item["image"]})', ""]
        elif step.get("image"):
            out += [f'![{step["title"]}](images/{slug}/{step["image"]})', ""]
        elif step.get("placeholder"):
            out += ["（写真は後で差し込む）", ""]
        out += ["---", ""]

    if manual.get("checklist"):
        n += 1
        out += [f"## {n}. 作業完了後の確認", ""]
        out += [f"- [ ] {x}" for x in manual["checklist"]] + [""]

    cols = manual.get("record_columns")
    if cols:
        n += 1
        out += [f"## {n}. 実施記録", "",
                "| " + " | ".join(cols) + " |",
                "| " + " | ".join("---" for _ in cols) + " |",
                "| " + " | ".join("" for _ in cols) + " |", ""]

    path = os.path.join(DOCS, f'{manual["title"]}.md')
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return path


# --------------------------------------------------------------------------
# PDF
# --------------------------------------------------------------------------

def _styles(font):
    bold = font + "-Bold"
    return {
        "title": ParagraphStyle("t", fontName=bold, fontSize=20, leading=26, textColor=NAVY),
        "sub": ParagraphStyle("s", fontName=font, fontSize=10, leading=14, textColor=GREY),
        "h2": ParagraphStyle("h2", fontName=font, fontSize=12, leading=16,
                             textColor=colors.white, leftIndent=3 * mm),
        "steph": ParagraphStyle("sh", fontName=font, fontSize=11.5, leading=15,
                                textColor=colors.white, leftIndent=2.5 * mm),
        "body": ParagraphStyle("b", fontName=font, fontSize=9.6, leading=15, alignment=TA_LEFT,
                               textColor=colors.HexColor("#1a1a1a"), spaceAfter=1.2 * mm),
        "cell": ParagraphStyle("c", fontName=font, fontSize=9.5, leading=14),
        "cellh": ParagraphStyle("ch", fontName=font, fontSize=9.5, leading=14,
                                textColor=colors.white),
        "note": ParagraphStyle("n", fontName=font, fontSize=9, leading=14,
                               textColor=colors.HexColor("#8a1c12")),
        "cap": ParagraphStyle("cp", fontName=font, fontSize=9, leading=12,
                              alignment=1, textColor=colors.HexColor("#1f3a5f")),
        "ph": ParagraphStyle("ph", fontName=font, fontSize=9, leading=12,
                             alignment=1, textColor=colors.HexColor("#9aa7b8")),
    }


def _bar(text, style, color=NAVY, width=None):
    t = Table([[Paragraph(text, style)]], colWidths=[width or FRAME_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2 * mm),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def _placeholder(width, height, style, label="写真"):
    """写真を後から差し込むための空き枠。"""
    t = Table([[Paragraph(label, style)]], colWidths=[width], rowHeights=[height])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f4f6f9")),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#b9c4d2")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


# PDFに埋め込む写真の解像度（dpi）。紙に出る大きさに対して十分な値に縮め、ファイルを軽くする。
# 元の写真ファイルは変えない。環境変数 MANUAL_IMAGE_DPI で変更できる（0 なら縮めない）
PDF_IMAGE_DPI = int(os.environ.get("MANUAL_IMAGE_DPI", "200"))
PDF_IMAGE_QUALITY = 80


def _fit_image(path, max_w, max_h):
    with PILImage.open(path) as im:
        w, h = im.size
        scale = min(max_w / w, max_h / h)
        disp_w, disp_h = w * scale, h * scale          # 紙面上の大きさ（pt）
        if PDF_IMAGE_DPI > 0:
            need_w = int(disp_w / 72 * PDF_IMAGE_DPI) + 1
            if need_w < w:                              # 必要な画素数より大きいときだけ縮める
                small = im.convert("RGB").resize(
                    (need_w, max(1, round(h * need_w / w))), PILImage.LANCZOS)
                buf = io.BytesIO()
                small.save(buf, "JPEG", quality=PDF_IMAGE_QUALITY, optimize=True)
                buf.seek(0)
                return Image(buf, width=disp_w, height=disp_h)
    return Image(path, width=disp_w, height=disp_h)


def _page_footer(manual, font):
    def on_page(canv, doc):
        canv.saveState()
        canv.setFont(font, 7.5)
        canv.setFillColor(GREY)
        canv.drawString(MARGIN, 10 * mm, manual["title"])
        canv.drawRightString(PW - MARGIN, 10 * mm, f"- {canv.getPageNumber()} -")
        canv.setStrokeColor(LINE)
        canv.setLineWidth(0.4)
        canv.line(MARGIN, 13 * mm, PW - MARGIN, 13 * mm)
        canv.restoreState()
    return on_page


def _render(manual, story, font):
    """story を A4 の PDF に書き出してパスを返す。"""
    path = os.path.join(DOCS, f'{manual["title"]}.pdf')
    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                          topMargin=MARGIN, bottomMargin=18 * mm,
                          title=manual["title"], author=manual.get("author", ""))
    frame = Frame(MARGIN, 18 * mm, FRAME_W, PH - MARGIN - 18 * mm, id="n",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame],
                                       onPage=_page_footer(manual, font))])
    doc.build(story)
    return path


def _note_box(text, style, color=ACCENT, bg="#fdf0ee"):
    t = Table([[Paragraph(text, style)]], colWidths=[FRAME_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
        ("BOX", (0, 0), (-1, -1), 0.8, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
        ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
    ]))
    return t


def build_pdf_sheet(manual):
    """表裏1枚もの。1ページ＝1面で、写真を大きく載せる。"""
    font = register_japanese_font()
    st = _styles(font)
    bold = font + "-Bold"
    imgdir = image_dir(manual)

    st_side = ParagraphStyle("side", fontName=bold, fontSize=10, leading=13,
                             textColor=colors.white, alignment=1)
    st_ptitle = ParagraphStyle("pt", fontName=bold, fontSize=19, leading=24, textColor=NAVY)
    st_lead = ParagraphStyle("ld", fontName=font, fontSize=11, leading=17,
                             textColor=colors.HexColor("#1a1a1a"))
    st_hi = ParagraphStyle("hi", fontName=bold, fontSize=12.5, leading=18, textColor=NAVY)
    st_num = ParagraphStyle("nm", fontName=bold, fontSize=15, leading=20,
                            textColor=colors.white, alignment=1)
    st_step = ParagraphStyle("sp", fontName=font, fontSize=12.5, leading=19,
                             textColor=colors.HexColor("#1a1a1a"))
    st_warn = ParagraphStyle("wn", fontName=font, fontSize=10.5, leading=16,
                             textColor=colors.HexColor("#8a1c12"))

    story = []
    for pi, page in enumerate(manual["pages"]):
        if pi:
            story.append(PageBreak())

        head = Table([[Paragraph(page["side"], st_side), Paragraph(page["title"], st_ptitle)]],
                     colWidths=[20 * mm, FRAME_W - 20 * mm])
        head.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, 0), NAVY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (1, 0), (1, 0), 4 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm),
        ]))
        story.append(head)
        hr = Table([[""]], colWidths=[FRAME_W], rowHeights=[1.2])
        hr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY)]))
        story += [hr, Spacer(1, 4 * mm)]

        if page.get("highlight"):
            story += [_note_box(page["highlight"], st_hi, NAVY, "#eef2f7"), Spacer(1, 4 * mm)]
        if page.get("lead"):
            story += [Paragraph(page["lead"], st_lead), Spacer(1, 4 * mm)]

        img_h = page.get("image_height_mm", 78) * mm
        for i, step in enumerate(page["steps"], start=1):
            badge = Table([[Paragraph(str(i), st_num)]], colWidths=[9 * mm], rowHeights=[9 * mm])
            badge.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            row = Table([[badge, Paragraph(step["text"], st_step)]],
                        colWidths=[9 * mm, FRAME_W - 9 * mm])
            row.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (1, 0), (1, 0), 4 * mm),
                ("LEFTPADDING", (0, 0), (0, 0), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            block = [row]
            if step.get("image"):
                photo = _fit_image(os.path.join(imgdir, step["image"]), FRAME_W * 0.52, img_h)
                holder = Table([[photo]], colWidths=[FRAME_W])
                holder.setStyle(TableStyle([
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]))
                block.append(holder)
            block.append(Spacer(1, 5 * mm))
            story.append(KeepTogether(block))

        if page.get("image"):
            photo = _fit_image(os.path.join(imgdir, page["image"]), FRAME_W * 0.62, img_h)
            holder = Table([[photo]], colWidths=[FRAME_W])
            holder.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 3 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm),
            ]))
            story += [holder, Spacer(1, 5 * mm)]

        for note in page.get("notes", []):
            story += [_note_box("※ " + note, st_warn), Spacer(1, 3 * mm)]

    return _render(manual, story, font)


def build_pdf_grid(manual):
    """1ページもの。手順を2列のカードに並べて1枚に収める。"""
    font = register_japanese_font()
    st = _styles(font)
    imgdir = image_dir(manual)
    cols = manual.get("grid_columns", 2)
    story = []

    story.append(Paragraph(manual["title"], st["title"]))
    if manual.get("subtitle"):
        story += [Spacer(1, 1.5 * mm), Paragraph(manual["subtitle"], st["sub"])]
    story.append(Spacer(1, 1 * mm))
    hr = Table([[""]], colWidths=[FRAME_W], rowHeights=[1.2])
    hr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY)]))
    story += [hr, Spacer(1, 4 * mm)]

    if manual.get("safety"):
        story += [_bar("安全上の注意", st["h2"], ACCENT), Spacer(1, 2 * mm)]
        body = "<br/>".join("・" + x for x in manual["safety"])
        warn = Table([[Paragraph(body, st["note"])]], colWidths=[FRAME_W])
        warn.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fdf0ee")),
            ("BOX", (0, 0), (-1, -1), 0.6, ACCENT),
            ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
        ]))
        story += [warn, Spacer(1, 4 * mm)]

    if manual.get("notice"):
        body = "<br/>".join("・" + x for x in manual["notice"])
        box = Table([[Paragraph(body, st["cell"])]], colWidths=[FRAME_W])
        box.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.8, NAVY),
            ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
        ]))
        story += [box, Spacer(1, 4 * mm)]

    default_h = manual.get("image_max_height_mm", 70)

    def make_card(index, step, inner_w):
        head = _bar(f'{step_number(index)}　{step["title"]}', st["steph"], NAVY, inner_w)
        text = [Paragraph(l, st["body"]) for l in step["lines"]]
        h = step.get("image_height_mm", default_h) * mm

        if step.get("images") and step.get("stack"):
            # "stack": True なら写真を縦に積む。1枚あたりの高さは image_height_mm（既定は h）で、
            # 幅はセル幅いっぱいまで使う。横並びより1枚を大きく保てる
            rows_ = []
            for item in step["images"]:
                # 写真ごとに "height_mm" を指定でき、無ければ手順の高さ h を使う
                ih = item.get("height_mm", None)
                pic = _fit_image(os.path.join(imgdir, item["image"]), inner_w - 8 * mm,
                                 ih * mm if ih else h)
                rows_.append([pic])
                if item.get("caption"):
                    rows_.append([Paragraph(item["caption"], st["cap"])])
                rows_.append([Spacer(1, 1.5 * mm)])
            art = Table(rows_, colWidths=[inner_w - 4 * mm])
            art.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
        elif step.get("images") and step.get("per_row"):
            # "per_row": N なら写真をN枚ずつ並べて何段かに折り返す（枚数が多い手順用）。
            # 最後の段が足りなくても、各写真の幅は揃える
            per = step["per_row"]
            cell = (inner_w - 4 * mm) / per
            cap_style = ParagraphStyle("capsmall", fontName=font, fontSize=7.5, leading=9,
                                       alignment=1, textColor=NAVY)
            items = step["images"]
            tiers = []
            for k in range(0, len(items), per):
                chunk = items[k:k + per]
                photos = [_fit_image(os.path.join(imgdir, it["image"]), cell - 3 * mm, h)
                          for it in chunk] + [""] * (per - len(chunk))
                caps = [Paragraph(it.get("caption", ""), cap_style) for it in chunk] \
                       + [""] * (per - len(chunk))
                t = Table([photos, caps], colWidths=[cell] * per)
                t.setStyle(TableStyle([
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 1 * mm),
                    ("BOTTOMPADDING", (0, 1), (-1, 1), 2 * mm),
                ]))
                tiers.append([t])
            art = Table(tiers, colWidths=[inner_w - 4 * mm])
            art.setStyle(TableStyle([
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
        elif step.get("images"):
            n_img = len(step["images"])
            cell = (inner_w - 4 * mm) / n_img
            photos, caps = [], []
            for item in step["images"]:
                photos.append(_fit_image(os.path.join(imgdir, item["image"]),
                                         cell - 3 * mm, h))
                caps.append(Paragraph(item.get("caption", ""), st["cap"]))
            # "keep_height": True なら写真の行を指定の高さで固定する（枠の大きさを変えない）
            # 写真の行は写真自身の高さにし、固定する余白は最下行（キャプションの後ろ）に足す
            row_h = None
            rows_ = [photos, caps]
            if step.get("keep_height"):
                # 枠の高さ h を保つよう、写真＋キャプションの残りを空行で埋める
                pic_h = max(getattr(ph, "drawHeight", h) for ph in photos)
                rows_.append([Spacer(1, max(0, h - pic_h - 5 * mm))] * n_img)
            art = Table(rows_, colWidths=[cell] * n_img, rowHeights=row_h)
            art.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                # keep_height のときは枠の上に詰める（余白は下へ）。通常は縦中央
                ("VALIGN", (0, 0), (-1, 0), "TOP" if step.get("keep_height") else "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 1 * mm),
            ]))
        elif step.get("image"):
            art = _fit_image(os.path.join(imgdir, step["image"]), inner_w - 8 * mm, h)
        elif step.get("placeholder"):
            # 既定は写真らしい4:3程度の形。"placeholder_full": True ならセル幅いっぱいに
            # 指定の高さまで伸ばす（写真を複数枚貼る手順で、縦に広い枠が欲しいとき）
            if step.get("placeholder_full"):
                art = _placeholder(inner_w - 8 * mm, h, st["ph"])
            else:
                art = _placeholder(min(inner_w - 8 * mm, h * 4 / 3), h, st["ph"])
        else:
            art = None

        rows = [[head], [text]]
        if art is not None:
            holder = Table([[art]], colWidths=[inner_w])
            holder.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            rows.append([holder])
        card = Table(rows, colWidths=[inner_w])
        card.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 1), (-1, 1), 2 * mm),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 1.5 * mm),
            ("LEFTPADDING", (0, 1), (-1, 1), 2 * mm),
            ("RIGHTPADDING", (0, 1), (-1, 1), 2 * mm),
            ("BOTTOMPADDING", (0, -1), (-1, -1), 2.5 * mm),
            ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ]))
        return card

    # page_break_after でページを分ける
    groups, index = [[]], []
    for i, step in enumerate(manual["steps"]):
        groups[-1].append((i, step))
        if step.get("page_break_after"):
            groups.append([])
    groups = [g for g in groups if g]

    for gi, group in enumerate(groups):
        if gi:
            story.append(PageBreak())
        # 手順に "column" の指定があるページは、列ごとに独立して上から積む。
        # 行の高さに引きずられないので、短いカード（①）の直下に次のカードが来る。
        if any(it[1].get("column") for it in group):
            col_stacks = [[] for _ in range(cols)]
            for it in group:
                c = max(1, min(cols, it[1].get("column", 1))) - 1
                col_stacks[c].append(it)
            cellw = FRAME_W / cols
            inner_w = cellw - 4 * mm
            col_tables = []
            for stack in col_stacks:
                rows_ = []
                for idx, st_ in stack:
                    rows_.append([make_card(idx, st_, inner_w)])
                    rows_.append([Spacer(1, 4 * mm)])
                if not rows_:
                    rows_ = [[Spacer(1, 1)]]
                t = Table(rows_, colWidths=[inner_w])
                t.setStyle(TableStyle([
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ]))
                col_tables.append(t)
            wrapper = Table([col_tables], colWidths=[cellw] * cols)
            wrapper.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]))
            story.append(wrapper)
            continue

        # full_width の手順は単独の行にし、それ以外は cols 枚ずつ並べる
        chunks, cur = [], []
        for item in group:
            if item[1].get("full_width"):
                if cur:
                    chunks.append(cur)
                    cur = []
                chunks.append([item])
            else:
                cur.append(item)
                if len(cur) == cols:
                    chunks.append(cur)
                    cur = []
        if cur:
            chunks.append(cur)

        for chunk in chunks:
            n = len(chunk)
            # 行に1枚しか無いときは全幅に広げて余白を作らない
            cellw = FRAME_W / n
            cards = [make_card(i, st_, cellw - 4 * mm) for i, st_ in chunk]
            row = Table([cards], colWidths=[cellw] * n)
            row.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4 * mm),
            ]))
            story.append(row)

    return _render(manual, story, font)


def build_pdf(manual):
    if manual.get("layout") == "sheet":
        return build_pdf_sheet(manual)
    if manual.get("layout") == "grid":
        return build_pdf_grid(manual)
    font = register_japanese_font()
    st = _styles(font)
    imgdir = image_dir(manual)
    story = []

    story.append(Paragraph(manual["title"], st["title"]))
    if manual.get("subtitle"):
        story += [Spacer(1, 1.5 * mm), Paragraph(manual["subtitle"], st["sub"])]
    story.append(Spacer(1, 1 * mm))
    hr = Table([[""]], colWidths=[FRAME_W], rowHeights=[1.2])
    hr.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY)]))
    story += [hr, Spacer(1, 5 * mm)]

    freq = manual.get("frequency")
    if freq:
        story += [_bar("清掃頻度", st["h2"]), Spacer(1, 2.5 * mm)]
        rows = [[Paragraph(c, st["cellh"]) for c in freq["columns"]]]
        rows += [[Paragraph(c.replace("\n", "<br/>"), st["cell"]) for c in r] for r in freq["rows"]]
        widths = freq.get("widths", [1.0 / len(freq["columns"])] * len(freq["columns"]))
        t = Table(rows, colWidths=[FRAME_W * w for w in widths])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b9c4d2")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2.2 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2 * mm),
            ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
        ]))
        story += [t, Spacer(1, 5 * mm)]

    if manual.get("safety"):
        story += [_bar("安全上の注意", st["h2"], ACCENT), Spacer(1, 2.5 * mm)]
        body = "<br/>".join("・" + x for x in manual["safety"])
        warn = Table([[Paragraph(body, st["note"])]], colWidths=[FRAME_W])
        warn.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fdf0ee")),
            ("BOX", (0, 0), (-1, -1), 0.6, ACCENT),
            ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm),
        ]))
        story += [warn, Spacer(1, 5 * mm)]

    story += [_bar("作業手順", st["h2"]), Spacer(1, 3 * mm)]

    img_w = FRAME_W * manual.get("image_column_ratio", 0.38)
    txt_w = FRAME_W - img_w
    img_h = manual.get("image_max_height_mm", 62) * mm
    for i, step in enumerate(manual["steps"]):
        head = _bar(f'{step_number(i)}　{step["title"]}', st["steph"])
        text = [Paragraph(l, st["body"]) for l in step["lines"]]
        h = step.get("image_height_mm", manual.get("image_max_height_mm", 62)) * mm

        if step.get("images"):
            # 写真2枚を横並び。説明文は上に全幅で置く
            n = len(step["images"])
            cell = FRAME_W / n
            photos, caps = [], []
            for item in step["images"]:
                photos.append(_fit_image(os.path.join(imgdir, item["image"]),
                                         cell - 10 * mm, h))
                caps.append(Paragraph(item.get("caption", ""), st["cap"]))
            grid = Table([photos, caps], colWidths=[cell] * n)
            grid.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, 0), 0),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 1.5 * mm),
                ("TOPPADDING", (0, 1), (-1, 1), 0),
            ]))
            inner = Table([[text], [grid]], colWidths=[FRAME_W])
            inner.setStyle(TableStyle([
                ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm),
                ("TOPPADDING", (0, 0), (-1, 0), 2.5 * mm),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 2.5 * mm),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
            ]))
        else:
            photo = _fit_image(os.path.join(imgdir, step["image"]), img_w - 4 * mm, h)
            inner = Table([[text, photo]], colWidths=[txt_w, img_w])
            inner.setStyle(TableStyle([
                ("VALIGN", (0, 0), (0, 0), "TOP"),
                ("VALIGN", (1, 0), (1, 0), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (0, 0), 2 * mm),
                ("RIGHTPADDING", (0, 0), (0, 0), 3 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("LINEBEFORE", (1, 0), (1, 0), 0.5, LINE),
            ]))
        story.append(KeepTogether([head, inner, Spacer(1, 4 * mm)]))

    if manual.get("checklist"):
        ct = Table([[Paragraph("□", st["cell"]), Paragraph(c, st["cell"])]
                    for c in manual["checklist"]],
                   colWidths=[8 * mm, FRAME_W - 8 * mm])
        ct.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b9c4d2")),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, LIGHT]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 1.8 * mm),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8 * mm),
            ("LEFTPADDING", (1, 0), (1, -1), 3 * mm),
        ]))
        story.append(KeepTogether([Spacer(1, 1 * mm), _bar("作業完了後の確認", st["h2"]),
                                   Spacer(1, 2.5 * mm), ct, Spacer(1, 5 * mm)]))

    cols = manual.get("record_columns")
    if cols:
        nrows = manual.get("record_rows", 5)
        rec = [[Paragraph(c, st["cellh"]) for c in cols]]
        rec += [[Paragraph("", st["cell"]) for _ in cols] for _ in range(nrows)]
        widths = manual.get("record_widths", [1.0 / len(cols)] * len(cols))
        rt = Table(rec, colWidths=[FRAME_W * w for w in widths],
                   rowHeights=[8 * mm] + [9 * mm] * nrows, repeatRows=1)
        rt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b9c4d2")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm),
        ]))
        story.append(KeepTogether([_bar("実施記録", st["h2"]), Spacer(1, 2.5 * mm), rt]))

    return _render(manual, story, font)


def validate(manual):
    """画像の不足・未使用をチェックして警告リストを返す。"""
    warnings = []
    imgdir = image_dir(manual)
    used = set()
    if manual.get("layout") == "sheet":
        targets = []
        for page in manual["pages"]:
            if page.get("image"):
                targets.append((page["side"], page["image"]))
            for i, step in enumerate(page["steps"], start=1):
                if step.get("image"):
                    targets.append((f'{page["side"]}手順{i}', step["image"]))
    else:
        targets = []
        for i, step in enumerate(manual["steps"]):
            label = f"手順{step_number(i)}"
            if step.get("images"):
                targets += [(label, it["image"]) for it in step["images"]]
            elif step.get("image"):
                targets.append((label, step["image"]))
    for label, name in targets:
        used.add(name)
        p = os.path.join(imgdir, name)
        if not os.path.exists(p):
            warnings.append(f"{label}: 画像がありません -> {p}")
    if os.path.isdir(imgdir):
        for f in sorted(os.listdir(imgdir)):
            if f.lower().endswith((".jpg", ".jpeg", ".png")) and f not in used:
                warnings.append(f"未使用の画像: {f}")
    else:
        warnings.append(f"画像フォルダがありません -> {imgdir}")
    return warnings
