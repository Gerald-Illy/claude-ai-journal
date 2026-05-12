"""table.py — table slide renderer.

Body: standard markdown table, up to 5 columns.
  | Header A | Header B | Header C |
  |----------|----------|----------|
  | cell     | cell     | cell     |
"""

from core import md_inline, parse_table


def render_table(meta: dict, body: str) -> str:
    title = meta.get("slide_title", "")
    subtitle = meta.get("subtitle", "")
    table_html = parse_table(body.splitlines())
    subtitle_html = f'<p class="slide-subtitle">{md_inline(subtitle)}</p>' if subtitle else ""
    return f"""
<div class="slide slide--table">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="table-body">{table_html}</div>
</div>"""
