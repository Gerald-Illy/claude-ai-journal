"""gaps.py — gaps/status slide renderer.

Supports two formats:
1. Markdown table:  | Item | Owner | Status | Due |
2. Section+bullets: ## Heading / - [badge] item text  (two-column layout)

Status badges: [open] [task] [confirm] [resolved] [risk] [question] [decision]
"""

import re
from core import md_inline, parse_table


def _has_sections(body: str) -> bool:
    return bool(re.search(r"^## ", body, re.MULTILINE))


def _render_sections(body: str) -> str:
    """Render ## Section + - [badge] bullets as a two-column gaps layout."""
    sections = []
    current = None
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if current is not None:
                sections.append(current)
            current = {"heading": stripped[3:].strip(), "items": []}
        elif current is not None and stripped.startswith("- "):
            current["items"].append(stripped[2:].strip())
    if current is not None:
        sections.append(current)

    mid = (len(sections) + 1) // 2
    cols = [sections[:mid], sections[mid:]]

    html = '<div class="gaps-columns">'
    for col in cols:
        html += '<div class="gaps-col">'
        for sec in col:
            items_html = "".join(
                f'<li>{md_inline(item)}</li>' for item in sec["items"]
            )
            html += (
                f'<div class="gaps-section">'
                f'<h3 class="gaps-section-title">{sec["heading"]}</h3>'
                f'<ul class="gaps-list">{items_html}</ul>'
                f'</div>'
            )
        html += "</div>"
    html += "</div>"
    return html


def render_gaps(meta: dict, body: str) -> str:
    title    = meta.get("slide_title", "")
    subtitle = meta.get("subtitle", "")

    if _has_sections(body):
        content_html = _render_sections(body)
    else:
        content_html = parse_table(body.splitlines())

    subtitle_html = f'<p class="slide-subtitle">{md_inline(subtitle)}</p>' if subtitle else ""
    return f"""
<div class="slide slide--gaps">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="table-body">{content_html}</div>
</div>"""
