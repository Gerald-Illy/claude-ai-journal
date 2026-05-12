"""pptxkit.templates.orgchart — Org chart slide renderer."""

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

from utils import (DT_NAVY, DT_BLUE, DT_TEAL, DT_GREEN, DT_PURPLE, DT_PINK,
                   DT_ORANGE, DT_GRAY, DT_LIGHT_GRAY, DT_WHITE, DT_YELLOW,
                   add_rounded_rect, add_textbox, get_placeholder)
from core import (parse_steps, parse_org_people, parse_org_table,
                  ROLE_COLORS, DEFAULT_ROLE_COLOR, clean_markdown)


# Column header colors (by label keyword)
COLUMN_COLORS = {
    "telecom": DT_PINK,
    "mvp": DT_NAVY,
    "ga": DT_PURPLE,
    "cross r&d": DT_BLUE,
    "cross rd": DT_BLUE,
    "cross dt": DT_ORANGE,
}


def _column_color(label):
    """Determine column header color from label text."""
    lower = label.lower()
    for key, color in COLUMN_COLORS.items():
        if key in lower:
            return color
    return DT_NAVY


def _role_color(role_tag):
    """Get RGBColor for a role tag."""
    rgb = ROLE_COLORS.get(role_tag, DEFAULT_ROLE_COLOR)
    return RGBColor(*rgb)


def _build_section_table(slide, left, top, width, sections, header_color, font_size=7):
    """Build a two-column table (Name | Role) for an org column.
    sections: [(section_name, [(name, role_tag, title)])]
    """
    total_rows = sum(1 + len(people) for _, people in sections)
    if total_rows == 0:
        return None

    shape = slide.shapes.add_table(total_rows, 2, left, top, width,
                                    Emu(total_rows * 220000))
    table = shape.table
    table.columns[0].width = Emu(int(width) * 55 // 100)
    table.columns[1].width = Emu(int(width) * 45 // 100)

    row_idx = 0
    for section_name, people in sections:
        # Section header (merged)
        cell_a = table.cell(row_idx, 0)
        cell_b = table.cell(row_idx, 1)
        cell_a.merge(cell_b)
        merged = table.cell(row_idx, 0)
        merged.text = ""
        p = merged.text_frame.paragraphs[0]
        run = p.add_run()
        run.text = section_name
        run.font.size = Pt(font_size + 1)
        run.font.bold = True
        run.font.color.rgb = header_color
        merged.fill.solid()
        merged.fill.fore_color.rgb = RGBColor(0xF3, 0xF4, 0xF6)
        merged.text_frame.margin_top = Pt(2)
        merged.text_frame.margin_bottom = Pt(2)
        merged.text_frame.margin_left = Pt(4)
        row_idx += 1

        # Person rows
        for name, role_tag, title in people:
            color = _role_color(role_tag)

            cell_name = table.cell(row_idx, 0)
            cell_name.text = ""
            p = cell_name.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = name
            run.font.size = Pt(font_size)
            run.font.bold = True
            run.font.color.rgb = color
            cell_name.text_frame.margin_top = Pt(1)
            cell_name.text_frame.margin_bottom = Pt(1)
            cell_name.text_frame.margin_left = Pt(6)

            cell_role = table.cell(row_idx, 1)
            cell_role.text = ""
            p = cell_role.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = title
            run.font.size = Pt(font_size - 1)
            run.font.color.rgb = DT_GRAY
            cell_role.text_frame.margin_top = Pt(1)
            cell_role.text_frame.margin_bottom = Pt(1)
            cell_role.text_frame.margin_left = Pt(4)

            row_idx += 1

    # Clean table styling
    tbl_xml = shape._element.graphic.graphicData.tbl
    tbl_pr = tbl_xml.find(qn("a:tblPr"))
    if tbl_pr is None:
        from lxml import etree
        tbl_pr = etree.SubElement(tbl_xml, qn("a:tblPr"))
    for attr in ("firstRow", "bandRow", "lastRow", "firstCol", "lastCol"):
        tbl_pr.set(attr, "0")

    return shape


def _build_matrix_table(slide, left, top, width, height, headers, rows, header_color):
    """Build a multi-column data table (for Cross R&D style content)."""
    n_data = len(rows)
    n_cols = len(headers)
    n_rows = n_data + 1

    shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = shape.table

    # Column widths — proportional based on count
    col_pcts = {
        6: [0.10, 0.15, 0.10, 0.20, 0.20, 0.25],
        5: [0.12, 0.18, 0.20, 0.25, 0.25],
        4: [0.15, 0.25, 0.30, 0.30],
    }
    pcts = col_pcts.get(n_cols, [1.0 / n_cols] * n_cols)
    for j, pct in enumerate(pcts):
        table.columns[j].width = Emu(int(int(width) * pct))

    # Header row
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = h
        run.font.size = Pt(7)
        run.font.bold = True
        run.font.color.rgb = DT_WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        cell.text_frame.margin_top = Pt(3)
        cell.text_frame.margin_bottom = Pt(3)

    # Data rows
    for i, row_data in enumerate(rows):
        for j in range(min(len(row_data), n_cols)):
            cell = table.cell(i + 1, j)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = clean_markdown(row_data[j])
            run.font.size = Pt(6)
            run.font.color.rgb = DT_NAVY
            if j == 0:
                run.font.bold = True
            cell.text_frame.margin_top = Pt(2)
            cell.text_frame.margin_bottom = Pt(2)
            cell.text_frame.margin_left = Pt(3)
            cell.text_frame.word_wrap = True

        # Alternate row shading
        if i % 2 == 0:
            for j in range(n_cols):
                cell = table.cell(i + 1, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xF8)

    return shape


def render(prs, layout, meta, body):
    """Render an org chart slide with multiple columns.
    Steps with the same group="" attribute are rendered under a shared root card.
    """
    slide = prs.slides.add_slide(layout)

    title_text = meta.get("slide_title", "")
    title_ph = get_placeholder(slide, 0)
    if title_ph:
        title_ph.text = title_text

    SW = int(prs.slide_width)
    SH = int(prs.slide_height)

    steps = parse_steps(body)
    if not steps:
        return slide

    # Sort steps by col attribute for left-to-right layout
    steps.sort(key=lambda s: int(s["attrs"].get("col", s["attrs"].get("step", 0))))

    # Column layout calculations
    n_cols = len(steps)
    margin = 200000
    gap = 80000

    # Determine column width proportions from content type
    units = []
    for step in steps:
        attrs = step["attrs"]
        flex = float(attrs.get("flex", "1"))
        headers, rows = parse_org_table(step["content"])
        if headers and len(headers) >= 5:
            flex = max(flex, 2.5)
        units.append(flex)

    total_units = sum(units)
    available_w = SW - 2 * margin - (n_cols - 1) * gap
    col_widths = [int(u / total_units * available_w) for u in units]

    header_y = 1150000
    header_h = 300000
    body_y = header_y + header_h + 50000
    body_h = SH - body_y - 350000

    col_x = [margin]
    for i in range(1, n_cols):
        col_x.append(col_x[-1] + col_widths[i - 1] + gap)

    # Identify groups: steps with the same group="" value (including empty string)
    # are grouped together and share a root card spanning their combined width.
    group_roots_rendered = set()  # track which groups already have root rendered

    # First pass: find root card for each group and render it spanning grouped columns
    import re
    groups = {}  # group_key -> [step_indices]
    for i, step in enumerate(steps):
        attrs = step["attrs"]
        group_key = attrs.get("group")
        if group_key is not None:
            groups.setdefault(group_key, []).append(i)

    root_offset = {}  # step index -> extra y offset for root card
    for group_key, member_indices in groups.items():
        # Find the root in this group
        root_text = None
        root_color = DT_NAVY
        for idx in member_indices:
            r = steps[idx]["attrs"].get("root")
            if r:
                root_text = r
                root_color = _column_color(steps[idx]["attrs"].get("label", ""))
                break

        if root_text:
            # Calculate span: from first member's x to last member's x + width
            first_idx = member_indices[0]
            last_idx = member_indices[-1]
            span_x = col_x[first_idx]
            span_w = (col_x[last_idx] + col_widths[last_idx]) - col_x[first_idx]
            root_h = 260000

            root_clean = re.sub(r"\[\w+\]", "", root_text).strip()
            add_rounded_rect(slide, Emu(span_x), Emu(body_y), Emu(span_w),
                            Emu(root_h), root_color,
                            root_clean.replace("/", "\n"),
                            font_size=8, bold=True)

            # All members in this group get extra offset
            for idx in member_indices:
                root_offset[idx] = root_h + 30000
            group_roots_rendered.add(group_key)

    # Second pass: render each column
    for i, step in enumerate(steps):
        attrs = step["attrs"]
        label = attrs.get("label", f"Step {attrs.get('step', i + 1)}")
        color = _column_color(label)

        # Column header pill
        add_rounded_rect(slide, Emu(col_x[i]), Emu(header_y), Emu(col_widths[i]),
                        Emu(header_h), color, label, font_size=10, bold=True)

        # Content area
        content = step["content"]
        content_y = body_y + root_offset.get(i, 0)

        # Non-grouped root card (step has root but no group, or group has no root)
        group_key = attrs.get("group")
        root = attrs.get("root")
        if root and (group_key is None or group_key not in group_roots_rendered):
            root_h = 260000
            root_clean = re.sub(r"\[\w+\]", "", root).strip()
            add_rounded_rect(slide, Emu(col_x[i]), Emu(content_y), Emu(col_widths[i]),
                            Emu(root_h), color, root_clean.replace("/", "\n"),
                            font_size=8, bold=True)
            content_y += root_h + 30000

        # Check if content has a table (matrix style)
        headers, rows = parse_org_table(content)
        if headers:
            _build_matrix_table(slide, Emu(col_x[i]), Emu(content_y),
                               Emu(col_widths[i]), Emu(body_h - (content_y - body_y)),
                               headers, rows, color)
        else:
            # People-based sections
            sections = parse_org_people(content)
            if sections:
                _build_section_table(slide, Emu(col_x[i]), Emu(content_y),
                                    Emu(col_widths[i]), sections, color)

    return slide
