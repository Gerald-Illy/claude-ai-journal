"""content.py — content slide renderer.

Two modes (mutually exclusive per slide):

Mode A — sections + bullets:
  ## Section Label
  - bullet **bold** *em* `code` [tag]

Mode B — card grid:
  {{card-grid cols=3}}
  - Card Title
    Detail line
  - Another Card
    Detail line
  {{/card-grid}}
"""

import re
from core import md_inline, render_bullets, ROLE_COLORS, _DEFAULT_COLOR


def _render_card_grid(block: str, cols: int) -> str:
    """Parse card-grid block content (cards with auftrag/outcome/lead/team) into a CSS grid."""
    cards = []
    current: dict = {}

    for line in block.splitlines():
        if re.match(r'^-\s', line):
            if current:
                cards.append(current)
            title = line[2:].strip()
            current = {'title': title, 'sections': {}}
        elif line.strip() and current:
            match = re.match(r'(\w+):\s*(.+)', line.strip())
            if match:
                key, value = match.groups()
                if key not in current['sections']:
                    current['sections'][key] = []
                current['sections'][key].append(value)
            else:
                # untagged line (e.g., [question])
                last_key = list(current['sections'].keys())[-1] if current['sections'] else None
                if last_key:
                    current['sections'][last_key].append(line.strip())

    if current:
        cards.append(current)

    cards_html = ""
    for card in cards:
        if not card.get('title'):
            continue

        title_html = md_inline(card['title'])
        body_html = ""

        # Resolve role color for card top-bar
        role_tag = card['sections'].get('role', [''])[0].strip().lower()
        card_color = ROLE_COLORS.get(role_tag, '') if role_tag else ''
        border_style = f' style="border-top:3px solid {card_color}"' if card_color else ''

        # Render sections in order: lead, job/auftrag, outcome, team (all stacked vertically)
        for section_key in ['lead', 'job', 'auftrag', 'outcome', 'team']:
            if section_key in card['sections']:
                values = card['sections'][section_key]
                value_html = '<br>'.join(md_inline(v) for v in values)
                label = {'auftrag': 'JOB', 'job': 'JOB', 'outcome': 'OUTCOME', 'lead': 'LEAD', 'team': 'TEAM'}[section_key]
                extra_class = ' card-line--team' if section_key == 'team' else ''
                body_html += (
                    f'<div class="card-line{extra_class}">'
                    f'<span class="card-label">{label}</span>'
                    f'<span class="card-text">{value_html}</span>'
                    f'</div>'
                )

        cards_html += (
            f'<div class="content-card"{border_style}>'
            f'<div class="card-title">{title_html}</div>'
            f'<div class="card-body">{body_html}</div>'
            f'</div>'
        )

    return f'<div class="content-card-grid" style="--grid-cols:{cols}">{cards_html}</div>'


def render_content(meta: dict, body: str) -> str:
    title = meta.get("slide_title", "")
    subtitle = meta.get("subtitle", "")
    subtitle_html = f'<p class="slide-subtitle">{md_inline(subtitle)}</p>' if subtitle else ""

    # ── card-grid pattern ──────────────────────────────────────
    cg_match = re.search(
        r'\{\{card-grid(?:\s+cols=(\d+))?\}\}(.*?)\{\{/card-grid\}\}',
        body, re.DOTALL
    )
    if cg_match:
        cols = int(cg_match.group(1) or 3)
        block = cg_match.group(2)
        body_html = _render_card_grid(block, cols)
        return f"""
<div class="slide slide--content">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="content-body content-body--grid">{body_html}</div>
</div>"""

    # ── default section rendering ──────────────────────────────
    sections_html = ""
    current_section = None
    current_lines: list[str] = []

    def flush():
        nonlocal current_section, current_lines
        if current_lines:
            sections_html_inner = render_bullets(current_lines)
            header = f'<h3 class="section-heading">{md_inline(current_section)}</h3>' if current_section else ""
            return f'<div class="content-section">{header}{sections_html_inner}</div>'
        return ""

    for line in body.splitlines():
        if line.startswith("## "):
            flushed = flush()
            sections_html += flushed if flushed else ""
            current_section = line[3:].strip()
            current_lines = []
        elif line.strip():
            current_lines.append(line)

    flushed = flush()
    sections_html += flushed if flushed else ""

    return f"""
<div class="slide slide--content">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="content-body">{sections_html}</div>
</div>"""
