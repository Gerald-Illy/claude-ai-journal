"""pptxkit.templates.content — Content slide renderer (card-grid, bullets)."""

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from utils import (DT_NAVY, DT_TEAL, DT_BLUE, DT_PURPLE, DT_GREEN,
                   DT_ORANGE, DT_PINK, DT_GRAY, DT_WHITE, add_textbox, add_paragraph,
                   get_placeholder)
from core import parse_card_grid, parse_bullets, clean_markdown


# Workstream name → color mapping
CARD_COLORS = {
    "product": DT_TEAL,
    "engineering": DT_BLUE,
    "architecture": DT_PURPLE,
    "account": DT_GREEN,
    "business": DT_ORANGE,
    "partner": DT_PINK,
}


def _card_color(name):
    """Match card color by first word of name."""
    first = name.lower().split()[0] if name else ""
    return CARD_COLORS.get(first, DT_NAVY)


def _render_card_grid(prs, slide, meta, cols, cards):
    """Render a card-grid layout on a title-only slide."""
    SW = int(prs.slide_width)
    n_cards = len(cards)
    rows = (n_cards + cols - 1) // cols

    margin = 350000
    gap_x = 180000
    gap_y = 180000
    total_w = SW - 2 * margin
    card_w = (total_w - (cols - 1) * gap_x) // cols
    card_h = 2500000
    start_y = 1300000

    for i, card in enumerate(cards):
        r = i // cols
        c = i % cols
        x = Emu(margin + c * (card_w + gap_x))
        y = Emu(start_y + r * (card_h + gap_y))
        color = _card_color(card["name"])

        shape = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Emu(card_w), Emu(card_h)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(0xFA, 0xFA, 0xFA)
        shape.line.color.rgb = color
        shape.line.width = Pt(2)

        tf = shape.text_frame
        tf.word_wrap = True
        tf.margin_left = Pt(10)
        tf.margin_right = Pt(10)
        tf.margin_top = Pt(8)

        # Name
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = card["name"]
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = color

        # Lead
        if card.get("lead"):
            add_paragraph(tf, f"Lead: {card['lead']}", font_size=9, bold=True,
                         color=DT_NAVY, space_before=Pt(4))

        # Job
        if card.get("job"):
            add_paragraph(tf, "Job:", font_size=8, bold=True, color=DT_GRAY, space_before=Pt(6))
            add_paragraph(tf, card["job"], font_size=9, color=DT_NAVY, space_before=Pt(1))

        # Outcome
        if card.get("outcome"):
            add_paragraph(tf, "Outcome:", font_size=8, bold=True, color=DT_GRAY,
                         space_before=Pt(4))
            add_paragraph(tf, card["outcome"], font_size=9, color=DT_GREEN, space_before=Pt(1))

        # Team
        if card.get("team"):
            add_paragraph(tf, "Team:", font_size=8, bold=True, color=DT_GRAY, space_before=Pt(4))
            add_paragraph(tf, card["team"], font_size=7, color=DT_NAVY, space_before=Pt(1))


def render(prs, layout, meta, body):
    """Render a content slide. Supports card-grid and bullet layouts."""
    slide = prs.slides.add_slide(layout)

    # Title
    title_text = meta.get("slide_title", "")
    title_ph = get_placeholder(slide, 0)
    if title_ph:
        title_ph.text = title_text

    # Check for card-grid pattern
    cols, cards = parse_card_grid(body)
    if cards:
        _render_card_grid(prs, slide, meta, cols, cards)
        return slide

    # Fallback: simple bullets
    bullets = parse_bullets(body)
    if bullets:
        SW = int(prs.slide_width)
        y = 1300000
        for bullet in bullets:
            add_textbox(slide, Emu(500000), Emu(y), Emu(SW - 1000000), Emu(300000),
                       f"- {clean_markdown(bullet)}", font_size=14, color=DT_NAVY)
            y += 350000

    return slide
