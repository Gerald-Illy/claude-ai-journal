"""pptxkit.templates.gaps — Gap/status tracking slide renderer.

Supports two formats:
1. Legacy markdown table:  | Item | Owner | Status | Due |
2. Section + bullets:      ## Heading / - [badge] item text
"""

import re

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from utils import (DT_NAVY, DT_GRAY, DT_WHITE, BADGE_COLORS,
                   add_paragraph, get_placeholder)
from core import parse_gaps_table, parse_sections, clean_markdown, strip_comments

# ── Colors ───────────────────────────────────────────────────────────────────

_SECTION_COLOR = RGBColor(0x14, 0x96, 0xFF)   # DT Blue
_TEXT_COLOR    = DT_NAVY                        # Dark — standard layout has light bg
_MUTED_COLOR   = RGBColor(0x9C, 0xA3, 0xAF)   # Gray 400

_BADGE_MAP = {
    "task":     RGBColor(0x14, 0x96, 0xFF),    # blue
    "open":     RGBColor(0xF5, 0x84, 0x1F),    # orange
    "risk":     RGBColor(0xF5, 0x84, 0x1F),    # orange
    "resolved": RGBColor(0x73, 0xBE, 0x28),    # green
    "decision": RGBColor(0x73, 0xBE, 0x28),    # green
    "confirm":  RGBColor(0xB4, 0xA0, 0xFF),    # purple
    "question": RGBColor(0xEE, 0x79, 0xA2),    # pink
}
_DEFAULT_BADGE = RGBColor(0x6B, 0x72, 0x80)    # gray


# ── Helpers ──────────────────────────────────────────────────────────────────

def _has_sections(body):
    """Return True if body uses ## Section + bullets format."""
    return bool(re.search(r"^## ", body, re.MULTILINE))


def _parse_badge_line(raw):
    """Parse '[badge] text' line → (badge_tag or None, text)."""
    raw = raw.strip().lstrip("- ").strip()
    m = re.match(r"\[([a-zA-Z]+)\]\s*(.*)", raw)
    if m:
        return m.group(1).lower(), m.group(2).strip()
    return None, raw


def _render_section_in_tf(tf, heading, bullets, is_first=False):
    """Render one section heading + its bullet items into a text frame."""
    # Section heading
    if is_first:
        p = tf.paragraphs[0]
        p.space_before = Pt(0)
    else:
        p = tf.add_paragraph()
        p.space_before = Pt(14)
    p.space_after = Pt(5)
    run = p.add_run()
    run.text = heading.upper()
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = _SECTION_COLOR

    for bullet in bullets:
        if isinstance(bullet, tuple):    # subheading tuple from parse_sections
            continue
        badge, text = _parse_badge_line(bullet)
        color = _BADGE_MAP.get(badge, _DEFAULT_BADGE) if badge else _DEFAULT_BADGE

        p = tf.add_paragraph()
        p.space_before = Pt(4)
        p.space_after = Pt(2)

        # Badge label
        if badge:
            run = p.add_run()
            run.text = f"[{badge.upper()}]"
            run.font.size = Pt(7)
            run.font.bold = True
            run.font.color.rgb = color

            run = p.add_run()
            run.text = "  "
            run.font.size = Pt(10)

        # Item text
        run = p.add_run()
        run.text = clean_markdown(text)
        run.font.size = Pt(10)
        run.font.color.rgb = _TEXT_COLOR


# ── Renderer ─────────────────────────────────────────────────────────────────

def render(prs, layout, meta, body):
    """Render a gaps/status slide."""
    body = strip_comments(body)
    slide = prs.slides.add_slide(layout)

    # Title
    title_ph = get_placeholder(slide, 0)
    if title_ph:
        title_ph.text = meta.get("slide_title", "")

    # ── Legacy table format ───────────────────────────────────────────────────
    if not _has_sections(body):
        content = get_placeholder(slide, 23)
        if not content:
            return slide
        tf = content.text_frame
        tf.clear()
        tf.word_wrap = True

        subtitle = meta.get("subtitle", "")
        if subtitle:
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = subtitle
            run.font.size = Pt(12)
            run.font.italic = True
            run.font.color.rgb = DT_GRAY

        for title, desc, owner, status, due in parse_gaps_table(body):
            add_paragraph(tf, "", font_size=4)
            p = tf.add_paragraph()
            p.space_before = Pt(10)
            run = p.add_run()
            run.text = f"\u25a0 {title}"
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = _BADGE_MAP.get(status.lower(), _DEFAULT_BADGE)
            if desc:
                add_paragraph(tf, desc, font_size=10,
                              color=_TEXT_COLOR, space_before=Pt(2))
        return slide

    # ── Section + bullets format — two-column layout ──────────────────────────
    sections = parse_sections(body)

    slide_w  = prs.slide_width
    slide_h  = prs.slide_height
    margin_l = Emu(457200)      # 0.5 in
    margin_r = Emu(457200)
    top      = Emu(1600000)     # below title area
    col_gap  = Emu(228600)      # 0.25 in
    col_w    = (slide_w - margin_l - margin_r - col_gap) // 2
    height   = slide_h - top - Emu(400000)

    mid = (len(sections) + 1) // 2
    columns = [sections[:mid], sections[mid:]]

    for col_idx, col_sections in enumerate(columns):
        if not col_sections:
            continue
        left  = margin_l + col_idx * (col_w + col_gap)
        txBox = slide.shapes.add_textbox(left, top, col_w, height)
        tf = txBox.text_frame
        tf.word_wrap = True

        first = True
        for heading, _quote, bullets in col_sections:
            _render_section_in_tf(tf, heading, bullets, is_first=first)
            first = False

    return slide
