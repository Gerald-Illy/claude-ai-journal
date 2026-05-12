"""pptxkit.utils — Reusable PPTX helpers

Colors, shapes, text formatting utilities for PowerPoint generation.
"""

from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Brand colors
DT_NAVY = RGBColor(0x14, 0x16, 0x31)
DT_PURPLE = RGBColor(0x61, 0x2C, 0x85)
DT_GREEN = RGBColor(0x14, 0xA8, 0x73)
DT_BLUE = RGBColor(0x00, 0x8C, 0xDB)
DT_TEAL = RGBColor(0x00, 0xB4, 0xBF)
DT_GRAY = RGBColor(0x6B, 0x72, 0x80)
DT_LIGHT_GRAY = RGBColor(0xE5, 0xE7, 0xEB)
DT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DT_DARK_BG = RGBColor(0x1A, 0x1C, 0x2E)
DT_YELLOW = RGBColor(0xF5, 0xA6, 0x23)
DT_RED = RGBColor(0xE5, 0x3E, 0x3E)
DT_PINK = RGBColor(0xDB, 0x2E, 0x78)
DT_ORANGE = RGBColor(0xF5, 0x7C, 0x00)

BADGE_COLORS = {
    "tbd": DT_YELLOW, "?": DT_YELLOW,
    "task": DT_BLUE,
    "open": DT_ORANGE, "risk": DT_RED,
    "confirm": DT_PURPLE,
    "resolved": DT_GREEN, "decision": DT_GREEN,
    "owner": DT_TEAL,
    "question": DT_PINK,
}

def get_placeholder(slide, idx):
    """Safely get a placeholder by index. Returns None if not found.
    Note: SlidePlaceholders.__contains__ checks object membership, not index,
    so 'idx in slide.placeholders' is unreliable. Use try/except instead.
    """
    try:
        return slide.placeholders[idx]
    except KeyError:
        return None


def remove_all_slides(prs):
    """Remove all existing slides from the presentation."""
    while len(prs.slides) > 0:
        rId = prs.slides._sldIdLst[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        if rId is None:
            rId = prs.slides._sldIdLst[0].attrib.get('r:id')
        prs.part.drop_rel(rId)
        prs.slides._sldIdLst.remove(prs.slides._sldIdLst[0])


def remove_slides_from(prs, start_index):
    """Remove all slides from start_index onward (inclusive)."""
    total = len(prs.slides)
    # Remove from end to avoid index shifting
    for _ in range(total - start_index):
        sld_id = prs.slides._sldIdLst[start_index]
        rId = sld_id.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        if rId is None:
            rId = sld_id.attrib.get('r:id')
        prs.part.drop_rel(rId)
        prs.slides._sldIdLst.remove(sld_id)

def add_textbox(slide, left, top, width, height, text="", font_size=14, bold=False,
                color=DT_NAVY, alignment=PP_ALIGN.LEFT, word_wrap=True, italic=False):
    """Add a text box to the slide."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = word_wrap
    p = tf.paragraphs[0]
    p.alignment = alignment
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return txBox

def add_rounded_rect(slide, left, top, width, height, fill_color, text="",
                     font_size=11, font_color=DT_WHITE, bold=False):
    """Add a rounded rectangle shape with text."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    shape.adjustments[0] = 0.15
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(6)
    tf.margin_right = Pt(6)
    tf.margin_top = Pt(4)
    tf.margin_bottom = Pt(4)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = font_color
    return shape

def add_shadow(shape, blur_pt=4.0, offset_pt=3.0, opacity_pct=18):
    """Add a subtle downward drop shadow to a shape via OOXML.

    blur_pt / offset_pt in points; opacity_pct 0–100.
    Safe to call multiple times — removes any existing effectLst first.
    """
    from pptx.oxml.ns import qn
    from lxml import etree

    EMU_PER_PT = 12700
    sp_pr = shape._element.spPr
    for old in sp_pr.findall(qn('a:effectLst')):
        sp_pr.remove(old)

    effect_lst = etree.SubElement(sp_pr, qn('a:effectLst'))
    outer = etree.SubElement(effect_lst, qn('a:outerShdw'))
    outer.set('blurRad',       str(int(blur_pt   * EMU_PER_PT)))
    outer.set('dist',          str(int(offset_pt * EMU_PER_PT)))
    outer.set('dir',           '5400000')   # 90° — straight down
    outer.set('rotWithShape',  '0')
    clr = etree.SubElement(outer, qn('a:srgbClr'))
    clr.set('val', '000000')
    alpha = etree.SubElement(clr, qn('a:alpha'))
    alpha.set('val', str(int(opacity_pct * 1000)))   # 18% → 18000


def add_paragraph(tf, text, font_size=14, bold=False, color=None, italic=False,
                  level=0, space_before=Pt(4), space_after=Pt(2), alignment=None):
    """Add a paragraph to an existing text frame."""
    p = tf.add_paragraph()
    p.level = level
    if space_before:
        p.space_before = space_before
    if space_after:
        p.space_after = space_after
    if alignment:
        p.alignment = alignment
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    return p
