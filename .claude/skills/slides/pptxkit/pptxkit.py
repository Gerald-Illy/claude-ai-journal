"""pptxkit.pptxkit — Append-only PPTX builder from markdown slides.

Opens an existing PowerPoint file (or copies the template on first run),
finds the "pptxkit" section, removes all slides in it, and appends freshly
rendered slides grouped under that section. All manual slides outside the
section remain untouched — comments, approvals, and formatting are preserved.

Uses PowerPoint's native section feature (p14: namespace, Office 2010+).
"""

import sys
import shutil
import uuid
from pathlib import Path
from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree

from core import parse_frontmatter, strip_comments
from utils import remove_slides_from
from templates import RENDERERS


# ── Template layout indices ──────────────────────────────────────────────────
DEFAULT_LAYOUTS = {
    "cover":      0,    # Cover slide (CENTER_TITLE + SUBTITLE)
    "standard":   6,    # Standard slide (TITLE idx=0 + OBJECT idx=23)
    "title_only": 11,   # Title Only (TITLE idx=0, free canvas)
    "end":        57,   # End slide (no content placeholders)
}

TEMPLATE_LAYOUT_MAP = {
    "title":       "cover",
    "content":     "title_only",
    "milestone":   "title_only",
    "orgchart":    "title_only",
    "table":       "standard",
    "gaps":        "standard",
    "screensaver": "end",
    "tree":        "title_only",
}

SECTION_NAME = "pptxkit \u2014 Generated"

# PowerPoint 2010+ sections live in p14: namespace inside p:extLst
_P_NS  = "http://schemas.openxmlformats.org/presentationml/2006/main"
_P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"
_SECTIONS_EXT_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"


# ── Section XML helpers ──────────────────────────────────────────────────────

def _get_section_lst(prs):
    """Return the existing p14:sectionLst element, or None."""
    ext_lst = prs._element.find(f"{{{_P_NS}}}extLst")
    if ext_lst is None:
        return None
    for ext in ext_lst.findall(f"{{{_P_NS}}}ext"):
        if ext.get("uri") == _SECTIONS_EXT_URI:
            return ext.find(f"{{{_P14_NS}}}sectionLst")
    return None


def _find_section_start(prs):
    """Find the starting slide index of the pptxkit section.
    Returns the index, or -1 if not found.
    """
    sec_lst = _get_section_lst(prs)
    if sec_lst is None:
        return -1

    for section in sec_lst.findall(f"{{{_P14_NS}}}section"):
        if section.get("name") == SECTION_NAME:
            sld_id_lst = section.find(f"{{{_P14_NS}}}sldIdLst")
            if sld_id_lst is not None:
                first = sld_id_lst.find(f"{{{_P14_NS}}}sldId")
                if first is not None:
                    target_id = first.get("id")
                    for i, elem in enumerate(prs.slides._sldIdLst):
                        if elem.get("id") == target_id:
                            return i
    return -1


def _remove_section(prs):
    """Remove the pptxkit section from the p14:sectionLst."""
    sec_lst = _get_section_lst(prs)
    if sec_lst is None:
        return
    for section in list(sec_lst.findall(f"{{{_P14_NS}}}section")):
        if section.get("name") == SECTION_NAME:
            sec_lst.remove(section)


def _add_section(prs, start_idx):
    """Add a PowerPoint section (p14:) for generated slides from start_idx onward.
    Creates sectionLst infrastructure and a Default Section for earlier slides
    if this is the first time sections are added to the file.
    """
    # Ensure p:extLst exists
    ext_lst = prs._element.find(f"{{{_P_NS}}}extLst")
    if ext_lst is None:
        ext_lst = etree.SubElement(prs._element, f"{{{_P_NS}}}extLst")

    # Find or create the sections p:ext
    sec_ext = None
    for ext in ext_lst.findall(f"{{{_P_NS}}}ext"):
        if ext.get("uri") == _SECTIONS_EXT_URI:
            sec_ext = ext
            break
    if sec_ext is None:
        sec_ext = etree.SubElement(ext_lst, f"{{{_P_NS}}}ext")
        sec_ext.set("uri", _SECTIONS_EXT_URI)

    # Find or create p14:sectionLst
    sec_lst = sec_ext.find(f"{{{_P14_NS}}}sectionLst")
    if sec_lst is None:
        sec_lst = etree.SubElement(sec_ext, f"{{{_P14_NS}}}sectionLst")

    # If no sections exist yet, add a Default Section for manual slides
    if len(sec_lst.findall(f"{{{_P14_NS}}}section")) == 0 and start_idx > 0:
        default = etree.SubElement(sec_lst, f"{{{_P14_NS}}}section")
        default.set("name", "Default Section")
        default.set("id", "{" + str(uuid.uuid4()).upper() + "}")
        default_ids = etree.SubElement(default, f"{{{_P14_NS}}}sldIdLst")
        for i in range(start_idx):
            ref = etree.SubElement(default_ids, f"{{{_P14_NS}}}sldId")
            ref.set("id", prs.slides._sldIdLst[i].get("id"))

    # Add pptxkit section
    section = etree.SubElement(sec_lst, f"{{{_P14_NS}}}section")
    section.set("name", SECTION_NAME)
    section.set("id", "{" + str(uuid.uuid4()).upper() + "}")
    sld_id_lst = etree.SubElement(section, f"{{{_P14_NS}}}sldIdLst")
    for i in range(start_idx, len(prs.slides)):
        ref = etree.SubElement(sld_id_lst, f"{{{_P14_NS}}}sldId")
        ref.set("id", prs.slides._sldIdLst[i].get("id"))


# ── Main build ──────────────────────────────────────────────────────────────

def build(slides_dir, output_file, template_pptx, title=None, layout_map=None):
    """Build (append-only) a PPTX presentation from markdown slide files.

    - If output_file exists: opens it, finds the pptxkit section, removes
      all slides in that section, and appends fresh slides.
    - If output_file does not exist: copies the template as starting point,
      then appends generated slides in a new pptxkit section.

    Manual slides outside the pptxkit section are never touched.
    """
    slides_dir = Path(slides_dir)
    output_file = Path(output_file)
    template_pptx = Path(template_pptx)

    if not template_pptx.exists():
        print(f"ERROR: Template not found: {template_pptx}")
        sys.exit(1)

    layouts = {**DEFAULT_LAYOUTS, **(layout_map or {})}

    # Open existing PPTX or copy template for first run
    if output_file.exists():
        prs = Presentation(str(output_file))
        sec_start = _find_section_start(prs)
        if sec_start >= 0:
            remove_slides_from(prs, sec_start)
            _remove_section(prs)
            print(f"  Cleared pptxkit section (was at slide {sec_start + 1})")
        else:
            print(f"  No pptxkit section found — appending at the end")
    else:
        shutil.copy2(str(template_pptx), str(output_file))
        prs = Presentation(str(output_file))
        from utils import remove_all_slides
        remove_all_slides(prs)
        print(f"  First run — created {output_file.name} from template")

    gen_start = len(prs.slides)

    # Discover and render slide files
    md_files = sorted(
        f for f in slides_dir.glob("*.md")
        if not f.name.startswith("_")
    )

    if not md_files:
        print(f"  WARNING: No slide files found in {slides_dir}")
        prs.save(str(output_file))
        return

    total = len(md_files)
    for i, md_file in enumerate(md_files, 1):
        text = md_file.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        body = strip_comments(body)
        template_name = meta.get("template", "content")

        renderer = RENDERERS.get(template_name)
        if renderer is None:
            print(f"  WARNING: Unknown template '{template_name}' in {md_file.name}, skipping")
            continue

        layout_key = TEMPLATE_LAYOUT_MAP.get(template_name, "title_only")
        layout_idx = layouts[layout_key]
        layout = prs.slide_layouts[layout_idx]

        renderer(prs, layout, meta, body)
        print(f"  [{i}/{total}] {md_file.stem} ({template_name})")

    # Add PowerPoint section grouping the generated slides
    _add_section(prs, gen_start)

    prs.save(str(output_file))
    manual = gen_start
    generated = len(prs.slides) - gen_start
    print(f"  Saved: {output_file.name} ({manual} manual + {generated} generated = {len(prs.slides)} slides)")
