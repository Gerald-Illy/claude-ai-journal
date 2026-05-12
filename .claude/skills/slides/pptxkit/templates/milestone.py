"""pptxkit.templates.milestone — Milestone slide renderer."""

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from utils import (DT_NAVY, DT_BLUE, DT_TEAL, DT_GREEN, DT_PURPLE, DT_GRAY,
                   DT_LIGHT_GRAY, DT_WHITE, DT_YELLOW,
                   add_textbox, add_paragraph, get_placeholder)
from core import (parse_timeline, parse_bottomline, parse_milestone_sections,
                  parse_sections, clean_markdown, extract_bold)


# Node color cycle for timeline dots
NODE_COLORS = [DT_GRAY, DT_BLUE, DT_TEAL, DT_GREEN, DT_PURPLE]

# Card colors for milestone sections (cycle)
CARD_COLORS = [DT_BLUE, DT_TEAL, DT_GREEN, DT_PURPLE, DT_NAVY]

# Card background tints
CARD_BG = [
    RGBColor(0xEF, 0xF6, 0xFF),  # light blue
    RGBColor(0xF0, 0xFD, 0xFA),  # light teal
    RGBColor(0xF0, 0xFD, 0xF4),  # light green
    RGBColor(0xF5, 0xF3, 0xFF),  # light purple
    RGBColor(0xFA, 0xFA, 0xFA),  # neutral
]


def _render_timeline(prs, slide, nodes):
    """Render a horizontal timeline bar with labeled nodes."""
    SW = int(prs.slide_width)
    tl_y = Emu(1500000)
    bar_left = Emu(800000)
    bar_width = Emu(SW - 1600000)

    # Timeline bar
    bar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, bar_left, tl_y + Emu(20000), bar_width, Emu(80000)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = DT_LIGHT_GRAY
    bar.line.fill.background()

    n = len(nodes)
    for i, (label, date) in enumerate(nodes):
        pct = i / max(n - 1, 1)
        color = NODE_COLORS[i % len(NODE_COLORS)]
        x = int(bar_left) + int(pct * int(bar_width)) - 60000

        # Dot
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Emu(x), tl_y, Emu(120000), Emu(120000)
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = color
        dot.line.fill.background()

        # Label above
        add_textbox(slide, Emu(x - 400000), tl_y - Emu(350000), Emu(920000), Emu(250000),
                    label, font_size=14, bold=True, color=color, alignment=PP_ALIGN.CENTER)
        # Date below
        add_textbox(slide, Emu(x - 400000), tl_y + Emu(180000), Emu(920000), Emu(200000),
                    date, font_size=10, color=DT_GRAY, alignment=PP_ALIGN.CENTER)


def _render_milestone_cards(prs, slide, sections):
    """Render milestone sections as cards (side by side or stacked)."""
    SW = int(prs.slide_width)
    n = len(sections)

    if n == 0:
        return

    margin = 400000
    gap = 200000
    total_w = SW - 2 * margin
    card_w = (total_w - (n - 1) * gap) // n
    card_y = Emu(2200000)
    card_h = Emu(3800000)

    for i, (title, goal, groups) in enumerate(sections):
        color = CARD_COLORS[i % len(CARD_COLORS)]
        bg = CARD_BG[i % len(CARD_BG)]
        x = Emu(margin + i * (card_w + gap))

        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x, card_y, Emu(card_w), card_h
        )
        card.fill.solid()
        card.fill.fore_color.rgb = bg
        card.line.color.rgb = color
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Pt(10)
        tf.margin_right = Pt(10)
        tf.margin_top = Pt(8)

        # Title
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = title
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = color

        # Goal
        if goal:
            add_paragraph(tf, goal, font_size=8, italic=True, color=DT_GRAY,
                         space_before=Pt(2))

        # Groups (Day 0, Day 1, Day 2, or section groups)
        for group_label, items in groups:
            add_paragraph(tf, group_label, font_size=9, bold=True, color=DT_YELLOW,
                         space_before=Pt(6))
            for item in items:
                add_paragraph(tf, f"- {clean_markdown(item)}", font_size=8,
                             color=DT_NAVY, space_before=Pt(1), space_after=Pt(0))


def _render_two_card_layout(prs, slide, sections):
    """Render exactly 2 milestone sections as large side-by-side cards."""
    SW = int(prs.slide_width)
    margin = 500000
    gap = 300000
    card_w = (SW - 2 * margin - gap) // 2
    card_y = Emu(2200000)
    card_h = Emu(3800000)

    for i, (title, goal, groups) in enumerate(sections):
        color = CARD_COLORS[i % len(CARD_COLORS)] if i == 0 else DT_PURPLE
        bg = CARD_BG[i % len(CARD_BG)]
        if i == 0:
            color = DT_GREEN
            bg = RGBColor(0xF0, 0xFD, 0xF4)
        else:
            color = DT_PURPLE
            bg = RGBColor(0xF5, 0xF3, 0xFF)

        x = Emu(margin + i * (card_w + gap))
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x, card_y, Emu(card_w), card_h
        )
        card.fill.solid()
        card.fill.fore_color.rgb = bg
        card.line.color.rgb = color
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_left = Pt(14)
        tf.margin_right = Pt(14)
        tf.margin_top = Pt(10)

        # Title
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = title
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = color

        # Goal
        if goal:
            add_paragraph(tf, f"Goal: {goal}", font_size=10, italic=True, color=DT_GRAY,
                         space_before=Pt(6))
            add_paragraph(tf, "", font_size=4)

        # Groups with bold headers + bullets, or plain bullets
        for group_label, items in groups:
            if group_label:
                add_paragraph(tf, group_label, font_size=12, bold=True, color=DT_NAVY)
            for item in items:
                add_paragraph(tf, f"- {clean_markdown(item)}", font_size=11 if not groups[0][0] else 9,
                             color=DT_NAVY if group_label else DT_GRAY)

        # If no groups, render flat bullets from section body
        if not groups:
            pass  # already handled above


def render(prs, layout, meta, body):
    """Render a milestone slide with timeline, cards, and bottomline."""
    slide = prs.slides.add_slide(layout)

    # Title
    title_text = meta.get("slide_title", "")
    title_ph = get_placeholder(slide, 0)
    if title_ph:
        title_ph.text = title_text

    # Timeline
    nodes = parse_timeline(body)
    if nodes:
        _render_timeline(prs, slide, nodes)

    # Milestone sections
    sections = parse_milestone_sections(body)

    # If sections have sub-groups (### Day 0, etc.) → card layout
    # If sections have plain bullets → two-card layout
    has_subgroups = any(groups for _, _, groups in sections)

    if has_subgroups and len(sections) > 2:
        _render_milestone_cards(prs, slide, sections)
    elif len(sections) == 2:
        # Two-card layout (overview with MVP + GA)
        # Re-parse as plain sections to get bold headers + bullets
        plain_sections = _parse_two_card_sections(body)
        _render_two_card_layout(prs, slide, plain_sections)
    elif sections:
        _render_milestone_cards(prs, slide, sections)

    # Bottomline
    bottomline = parse_bottomline(body)
    if bottomline:
        SW = int(prs.slide_width)
        add_textbox(slide, Emu(500000), Emu(6200000), Emu(SW - 1000000), Emu(350000),
                    bottomline, font_size=14, bold=True, color=DT_GREEN,
                    alignment=PP_ALIGN.CENTER)

    return slide


def _parse_two_card_sections(body):
    """Parse sections for two-card milestone layout.
    Returns [(title, goal, [(group_label, [items])])].
    Groups are bold-headed (**text:**) sections within a ## section.
    """
    import re
    # Strip timeline and bottomline
    cleaned = re.sub(r"\{\{timeline\}\}.*?\{\{/timeline\}\}", "", body, flags=re.DOTALL)
    cleaned = re.sub(r"\{\{bottomline\}\}.*?\{\{/bottomline\}\}", "", cleaned, flags=re.DOTALL)

    sections = []
    current_title = None
    current_goal = None
    current_groups = []
    current_group_label = ""
    current_group_items = []

    for line in cleaned.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if current_title is not None:
                if current_group_items:
                    current_groups.append((current_group_label, current_group_items))
                sections.append((current_title, current_goal, current_groups))
            current_title = stripped[3:].strip()
            current_goal = None
            current_groups = []
            current_group_label = ""
            current_group_items = []
        elif stripped.startswith("> ") and current_title is not None:
            goal_text = stripped[2:].strip()
            if goal_text.lower().startswith("goal:"):
                goal_text = goal_text[5:].strip()
            current_goal = goal_text
        elif stripped.startswith("**") and stripped.endswith("**") and current_title is not None:
            # Bold-only line = group header
            if current_group_items:
                current_groups.append((current_group_label, current_group_items))
            m = re.match(r"\*\*(.+?)\*\*", stripped)
            current_group_label = m.group(1).rstrip(":") if m else stripped
            current_group_items = []
        elif re.match(r"\*\*(.+?):?\*\*$", stripped) and current_title is not None:
            if current_group_items:
                current_groups.append((current_group_label, current_group_items))
            m = re.match(r"\*\*(.+?):?\*\*", stripped)
            current_group_label = m.group(1).rstrip(":") if m else stripped
            current_group_items = []
        elif stripped.startswith("- ") and current_title is not None:
            item = stripped[2:].strip()
            # Handle Note: prefix
            if item.lower().startswith("note:"):
                item = item[5:].strip()
            current_group_items.append(item)

    if current_title is not None:
        if current_group_items:
            current_groups.append((current_group_label, current_group_items))
        sections.append((current_title, current_goal, current_groups))

    return sections
