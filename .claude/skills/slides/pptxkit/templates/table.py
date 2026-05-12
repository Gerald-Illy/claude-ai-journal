"""pptxkit.templates.table — Data table slide renderer."""

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from utils import DT_NAVY, DT_BLUE, DT_GRAY, DT_WHITE, get_placeholder
from core import parse_table_block, clean_markdown


def render(prs, layout, meta, body):
    """Render a table slide using the Standard layout (TITLE + OBJECT placeholders)."""
    slide = prs.slides.add_slide(layout)

    title_text = meta.get("slide_title", "")
    title_ph = get_placeholder(slide, 0)
    if title_ph:
        title_ph.text = title_text

    headers, rows = parse_table_block(body)
    if not headers or not rows:
        return slide

    SW = int(prs.slide_width)
    n_cols = len(headers)
    n_rows = len(rows) + 1  # +1 for header

    margin = 500000
    tbl_w = SW - 2 * margin
    tbl_h = n_rows * 350000
    tbl_y = 1400000

    shape = slide.shapes.add_table(n_rows, n_cols,
                                    Emu(margin), Emu(tbl_y), Emu(tbl_w), Emu(tbl_h))
    table = shape.table

    # Even column widths
    col_w = tbl_w // n_cols
    for j in range(n_cols):
        table.columns[j].width = Emu(col_w)

    # Header row
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = ""
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = clean_markdown(h)
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = DT_WHITE
        cell.fill.solid()
        cell.fill.fore_color.rgb = DT_BLUE
        cell.text_frame.margin_top = Pt(4)
        cell.text_frame.margin_bottom = Pt(4)

    # Data rows
    for i, row_data in enumerate(rows):
        for j in range(min(len(row_data), n_cols)):
            cell = table.cell(i + 1, j)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            run = p.add_run()
            run.text = clean_markdown(row_data[j])
            run.font.size = Pt(9)
            run.font.color.rgb = DT_NAVY
            cell.text_frame.margin_top = Pt(3)
            cell.text_frame.margin_bottom = Pt(3)
            cell.text_frame.margin_left = Pt(6)
            cell.text_frame.word_wrap = True

        # Alternate row shading
        if i % 2 == 0:
            for j in range(n_cols):
                cell = table.cell(i + 1, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

    return slide
