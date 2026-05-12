"""pptxkit.templates.tree — Project team tree slide renderer.

Layout: classic two-level tree diagram, no connector lines.

  Level 0  │  Root (Lead) — centred, navy card
           │
  Level 1  │  All first persons from each row — horizontal strip
           │  (Member A, Member B, Member C, Member D, Member E)
           │
  Level 2  │  Second persons where present, directly below their Level-1
           │  partner (Sub-B below Member B, Sub-C below Member C, …)
           │  Columns without a pair partner are left empty.

Column count = number of markdown rows.  All columns have equal width.
Card height is calculated dynamically to fill the available slide height
and scaled font sizes are applied so text fills the cards.
"""

import re
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from utils import (DT_NAVY, DT_TEAL, DT_GRAY, DT_WHITE, DT_YELLOW,
                   DT_LIGHT_GRAY, get_placeholder)
from core import ROLE_COLORS, DEFAULT_ROLE_COLOR, clean_markdown

_CARD_BG     = DT_WHITE
_CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)


def _parse_person(raw):
    tag_m   = re.search(r'\[(\w+)\]', raw)
    tag     = tag_m.group(1).lower() if tag_m else ''
    cleaned = re.sub(r'\[\w+\]', '', raw).strip()
    if '/' in cleaned:
        name, _, title = cleaned.partition('/')
    else:
        name, title = cleaned, ''
    return name.strip(), tag, title.strip()


# ── Card builders ─────────────────────────────────────────────────────────────

def _root_card(slide, left, top, width, height, name, title,
               name_pt=14, title_pt=9):
    """Navy card — gold name, white title, text vertically centred."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = DT_NAVY
    shape.line.fill.background()
    _vcenter(shape)

    tf = shape.text_frame
    tf.word_wrap    = True
    tf.margin_left  = Pt(14)
    tf.margin_right = Pt(14)
    tf.margin_top   = Pt(0)
    tf.margin_bottom = Pt(0)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text, r1.font.size, r1.font.bold = name, Pt(name_pt), True
    r1.font.color.rgb = DT_YELLOW

    if title:
        p2 = tf.add_paragraph()
        p2.alignment    = PP_ALIGN.CENTER
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text, r2.font.size, r2.font.bold = clean_markdown(title), Pt(title_pt), False
        r2.font.color.rgb = DT_WHITE


def _member_card(slide, left, top, width, height, name, title,
                 name_pt=10, title_pt=7.5):
    """White card — navy name, grey title, vertically centred."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = _CARD_BG
    shape.line.color.rgb  = _CARD_BORDER
    shape.line.width      = Pt(0.75)
    _vcenter(shape)

    tf = shape.text_frame
    tf.word_wrap    = True
    tf.margin_left  = Pt(10)
    tf.margin_right = Pt(10)
    tf.margin_top   = Pt(0)
    tf.margin_bottom = Pt(0)

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text, r1.font.size, r1.font.bold = name, Pt(name_pt), True
    r1.font.color.rgb = DT_NAVY

    if title:
        p2 = tf.add_paragraph()
        p2.alignment    = PP_ALIGN.CENTER
        p2.space_before = Pt(3)
        r2 = p2.add_run()
        r2.text, r2.font.size, r2.font.bold = clean_markdown(title), Pt(title_pt), False
        r2.font.color.rgb = DT_GRAY


def _vcenter(shape):
    """Set bodyPr anchor=ctr for true vertical centring."""
    from pptx.oxml.ns import qn
    body_pr = shape.text_frame._txBody.find(qn('a:bodyPr'))
    if body_pr is not None:
        body_pr.set('anchor', 'ctr')


def _font_sizes(card_h):
    """Scale name/title font sizes linearly with card height.

    Anchors: 580 000 EMU → 9 / 7 pt,  1 400 000 EMU → 13 / 10 pt.
    """
    lo_h, hi_h = 580_000,  1_400_000
    lo_n, hi_n = 9.0,      13.0
    lo_t, hi_t = 7.0,      10.0
    t = max(0.0, min(1.0, (card_h - lo_h) / (hi_h - lo_h)))
    return lo_n + t * (hi_n - lo_n), lo_t + t * (hi_t - lo_t)


# ── Main renderer ─────────────────────────────────────────────────────────────

def render(prs, layout, meta, body):
    slide  = prs.slides.add_slide(layout)
    SW, SH = int(prs.slide_width), int(prs.slide_height)

    # Title + optional subtitle
    ph = get_placeholder(slide, 0)
    if ph:
        ph.text = meta.get('slide_title', '')
        subtitle = meta.get('subtitle', '')
        if subtitle:
            p2 = ph.text_frame.add_paragraph()
            p2.space_before   = Pt(2)
            r2                = p2.add_run()
            r2.text           = subtitle
            r2.font.size      = Pt(9)
            r2.font.bold      = False
            r2.font.color.rgb = DT_GRAY

    # Parse
    root_raw, members = '', []
    for line in body.splitlines():
        if   line.startswith('# '):  root_raw = line[2:].strip()
        elif line.startswith('- '):  members.append(line[2:].strip())

    # Split each member line into left (level 1) and optional right (level 2)
    rows = [
        [p.strip() for p in m.split('::')] if '::' in m else [m]
        for m in members
    ]
    level1 = [row[0] for row in rows]                          # always present
    level2 = [row[1] if len(row) > 1 else None for row in rows]  # may be None
    has_level2 = any(p is not None for p in level2)

    # ── Layout ────────────────────────────────────────────────────────────────
    MX         = int(SW * 0.024)
    CW         = SW - 2 * MX
    N_COLS     = len(rows)
    CARD_GAP_X = int(SW * 0.007)

    ROOT_H      = int(SH * 0.080)
    LABEL_GAP   = int(SH * 0.016)
    LABEL_H     = int(SH * 0.038)
    LABEL_GAP_B = int(SH * 0.018)
    ROW_GAP     = int(SH * 0.012)

    CONTENT_TOP   = int(SH * 0.185)
    BOTTOM_MARGIN = int(SH * 0.038)

    # Dynamic card height for the number of member levels
    n_levels  = 2 if has_level2 else 1
    overhead  = ROOT_H + LABEL_GAP + LABEL_H + LABEL_GAP_B
    avail     = SH - CONTENT_TOP - BOTTOM_MARGIN - overhead
    raw_h     = (avail - (n_levels - 1) * ROW_GAP) // n_levels if n_levels else avail
    CARD_H    = max(min(raw_h, int(SH * 0.28)), int(SH * 0.10))  # 10 %–28 % of SH

    col_w  = (CW - (N_COLS - 1) * CARD_GAP_X) // N_COLS
    name_pt, title_pt = _font_sizes(CARD_H)

    y = CONTENT_TOP

    # Root card
    if root_raw:
        rname, _, rtitle = _parse_person(root_raw)
        rw = col_w * 2 + CARD_GAP_X   # spans two column widths — visually prominent
        rx = MX + (CW - rw) // 2
        _root_card(slide, Emu(rx), Emu(y), Emu(rw), Emu(ROOT_H),
                   rname, rtitle,
                   name_pt=int(name_pt + 2), title_pt=int(title_pt + 1))
        y += ROOT_H + LABEL_GAP

    # Stream label
    stream_label = meta.get('stream_label', '')
    if stream_label:
        lbl = slide.shapes.add_textbox(
            Emu(MX), Emu(y), Emu(CW), Emu(LABEL_H))
        tf = lbl.text_frame
        tf.word_wrap = False
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text, r.font.size, r.font.bold = stream_label, Pt(9), False
        r.font.color.rgb = DT_TEAL
        y += LABEL_H + LABEL_GAP_B
    else:
        y += LABEL_GAP_B

    # Level 1 — one card per column
    for col_i, raw in enumerate(level1):
        name, _, title = _parse_person(raw)
        cx = MX + col_i * (col_w + CARD_GAP_X)
        _member_card(slide, Emu(cx), Emu(y), Emu(col_w), Emu(CARD_H),
                     name, title, name_pt, title_pt)

    y += CARD_H + ROW_GAP

    # Level 2 — only fill columns that have a pair partner
    if has_level2:
        for col_i, raw in enumerate(level2):
            if raw is None:
                continue
            name, _, title = _parse_person(raw)
            cx = MX + col_i * (col_w + CARD_GAP_X)
            _member_card(slide, Emu(cx), Emu(y), Emu(col_w), Emu(CARD_H),
                         name, title, name_pt, title_pt)

    return slide
