"""pptxkit.templates.title — Title/cover slide renderer."""

import re
from pptx.util import Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from utils import DT_GREEN, DT_PURPLE, DT_WHITE, get_placeholder
from core import parse_title_chips


# Chip color mapping — first word match
CHIP_COLORS = {
    "mvp": DT_GREEN,
    "ga": DT_PURPLE,
}


def _chip_color(text):
    """Determine chip color from its text content."""
    lower = text.lower()
    for key, color in CHIP_COLORS.items():
        if lower.startswith(key):
            return color
    return DT_PURPLE


def render(prs, layout, meta, body):
    """Render a title/cover slide.

    Expects:
        meta: slide_title, subtitle
        body: # Heading, > subtitle, - [chip text] lines
    """
    slide = prs.slides.add_slide(layout)

    # Title placeholder (idx=0)
    title_text = meta.get("slide_title", "")
    title_ph = get_placeholder(slide, 0)
    if title_ph is not None:
        title_ph.text = title_text
        for p in title_ph.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(36)

    # Subtitle placeholder (idx=1)
    subtitle_text = meta.get("subtitle", "")
    subtitle_ph = get_placeholder(slide, 1)
    if subtitle_ph and subtitle_text:
        subtitle_ph.text = subtitle_text

    # Chips (bottom-center pills)
    chips = parse_title_chips(body)
    if chips:
        SW = int(prs.slide_width)
        chip_y = Emu(4600000)
        chip_h = Emu(340000)
        gap = Emu(200000)

        # Calculate chip widths proportionally to text length
        base_width = 3600000
        chip_widths = [Emu(max(base_width, len(c) * 120000)) for c in chips]
        total_w = sum(int(w) for w in chip_widths) + int(gap) * (len(chips) - 1)
        start_x = (SW - total_w) // 2

        x = start_x
        for text, width in zip(chips, chip_widths):
            shape = slide.shapes.add_shape(
                MSO_SHAPE.ROUNDED_RECTANGLE, Emu(x), chip_y, width, chip_h
            )
            shape.fill.solid()
            shape.fill.fore_color.rgb = _chip_color(text)
            shape.line.fill.background()
            shape.adjustments[0] = 0.35

            tf = shape.text_frame
            tf.word_wrap = False
            tf.margin_left = Pt(8)
            tf.margin_right = Pt(8)
            tf.margin_top = Pt(2)
            tf.margin_bottom = Pt(2)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = text
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = DT_WHITE
            x += int(width) + int(gap)

    return slide
