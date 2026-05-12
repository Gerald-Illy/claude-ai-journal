"""orgchart.py — orgchart slide renderer (static and step-animated).

Each column is a {{step N ...}}...{{/step}} block. Step attrs:
  label=""              breadcrumb label shown in step-track
  col=N                 horizontal position (1-based, determines left→right order)
  cols=N                column span (default 1)
  flex=N                flex-grow weight (default 1); higher = wider column
  group=""              wraps adjacent same-group cols under a shared header + root card
  root=""               root card at top of column: "Name [role] / Role Title"
  format=card-grid      render body as a markdown table → coloured card grid
  format=table          render body as a plain HTML table
  layout=flat           flat pill grid; '::' separates cards on same row; ## headers supported
  compact-on-step=N     this column collapses extras when step N is revealed
  hide-cols="N:A,B"     hide named card-grid columns when maxStep >= N (space-separated rules)
                        e.g. hide-cols="4:need 5:pm,pa"
  flex-on-step="N:V"    change flex to V when maxStep >= N (space-separated rules)
                        e.g. flex-on-step="5:1"  ← shrink to single width when Telecom shown

Pill syntax inside ## sections (layout=flat or default):
  - Name [role] / Role Title
  - Name [role] / Role Title {extra}       ← hidden in compact mode
  - Name A :: Name B [role] / Title        ← side-by-side (flat layout)
  - Name A :: Name B {+N}                  ← compact badge showing overflow count

Roles (color-coded):
  product  engineering  architecture  management  support  customer  compliance
"""

import re
from core import md_inline, parse_table, _render_pill, ROLE_COLORS, _DEFAULT_COLOR

STEP_RE = re.compile(r'\{\{step (\d+)(.*?)\}\}(.*?)\{\{/step\}\}', re.DOTALL)


def parse_step_attrs(attrs_str: str) -> dict:
    label_m   = re.search(r'label="([^"]*)"', attrs_str)
    col_m     = re.search(r'(?<!\w)col=(\d+)', attrs_str)
    cols_m    = re.search(r'cols=(\d+)', attrs_str)
    group_m   = re.search(r'group="([^"]*)"', attrs_str)
    root_m    = re.search(r'root="([^"]*)"', attrs_str)
    flex_m    = re.search(r'flex=(\d+)', attrs_str)
    format_m  = re.search(r'format=([\w-]+)', attrs_str)
    compact_m = re.search(r'compact-on-step=(\d+)', attrs_str)
    layout_m  = re.search(r'layout=(\w+)', attrs_str)
    hide_cols_m = re.search(r'hide-cols="([^"]*)"', attrs_str)
    flex_on_step_m = re.search(r'flex-on-step="([^"]*)"', attrs_str)
    return {
        'label':           label_m.group(1) if label_m else '',
        'col':             int(col_m.group(1)) if col_m else 99,
        'cols':            int(cols_m.group(1)) if cols_m else 1,
        'group':           group_m.group(1) if group_m else None,
        'root':            root_m.group(1) if root_m else None,
        'flex':            int(flex_m.group(1)) if flex_m else 1,
        'format':          format_m.group(1) if format_m else None,
        'compact_on_step': int(compact_m.group(1)) if compact_m else None,
        'layout':          layout_m.group(1) if layout_m else None,
        'hide_cols':       hide_cols_m.group(1) if hide_cols_m else None,
        'flex_on_step':    flex_on_step_m.group(1) if flex_on_step_m else None,
    }


def render_org_col_content(content: str, cols: int = 1) -> str:
    """Render org content: sections by stream, pill color by role tag.

    Supports:
    - :: separator → side-by-side pill pair (.pill-pair)
    - {extra} on section header → section hidden in compact mode
    - {extra} on person line → individual pill hidden in compact mode
    - cols=2 → splits sections; right half gets extra-detail if all-extra
    """
    root_html = ""
    sections: list[tuple[bool, str]] = []
    cur_section: str | None = None
    cur_is_extra: bool = False
    cur_pills: str = ""

    def flush_section() -> None:
        nonlocal cur_pills
        if not cur_pills:
            return
        label_html = (
            f'<div class="col-subsection-label">{md_inline(cur_section)}</div>'
            if cur_section else ""
        )
        extra_class = ' extra-detail' if cur_is_extra else ''
        sections.append((
            cur_is_extra,
            f'<div class="col-subsection{extra_class}">{label_html}{cur_pills}</div>'
        ))
        cur_pills = ""

    i = 0
    root_rendered = False
    lines = content.splitlines()
    while i < len(lines):
        line = lines[i]
        if line.startswith("# ") and not root_rendered:
            root_raw = line[2:].strip()
            style_m = re.search(r'\[(\w+)\]', root_raw)
            tag = style_m.group(1).lower() if style_m else "management"
            color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
            clean_name = re.sub(r'\[\w+\]', '', root_raw).strip()
            desc = ""
            if (i + 1 < len(lines) and lines[i+1].strip()
                    and not lines[i+1].startswith('#')
                    and not lines[i+1].startswith('-')):
                desc = lines[i+1].strip()
                i += 1
            desc_html = f'<span class="p-role">{md_inline(desc)}</span>' if desc else ''
            root_html = (
                f'<div class="col-root-card" style="border-left-color:{color}">'
                f'<span class="p-name">{md_inline(clean_name)}</span>{desc_html}</div>'
            )
            root_rendered = True
        elif line.startswith("## "):
            flush_section()
            raw_header = line[3:].strip()
            cur_is_extra = '{extra}' in raw_header
            cur_section = raw_header.replace('{extra}', '').strip()
            cur_pills = ""
        elif line.startswith("- "):
            raw_person = line[2:].strip()
            if '::' in raw_person:
                parts = [p.strip() for p in raw_person.split('::')]
                pair_html = ''.join(_render_pill(p) for p in parts)
                cur_pills += f'<div class="pill-pair">{pair_html}</div>'
            else:
                cur_pills += _render_pill(raw_person)
        i += 1

    flush_section()

    if cols == 2 and len(sections) > 1:
        mid = (len(sections) + 1) // 2
        left_secs  = sections[:mid]
        right_secs = sections[mid:]
        left  = "".join(html for _, html in left_secs)
        right = "".join(html for _, html in right_secs)
        all_right_extra = all(is_extra for is_extra, _ in right_secs)
        right_class = ' extra-detail' if all_right_extra else ''
        body_html = (
            f'<div class="col-inner-grid">'
            f'<div class="col-inner-half">{left}</div>'
            f'<div class="col-inner-half{right_class}">{right}</div>'
            f'</div>'
        )
    else:
        body_html = "".join(html for _, html in sections)

    return root_html + body_html


def render_flat_content(content: str) -> str:
    """Flat card grid: each ``- `` line is a row, ``::`` separates cards,
    ``{+N}`` adds a compact-only count badge, ``{extra}`` hides the row
    in compact mode.  All pills share uniform width via a single CSS grid
    with ``--flat-cols`` set to the global max card count across ALL rows.
    ``## Section`` lines render as full-width labels inside the single grid."""
    root_html = ""
    items: list[str] = []       # ordered: labels + pill rows
    all_row_widths: list[int] = []
    cur_rows: list[tuple[str, int]] = []
    root_rendered = False

    def flush_rows() -> None:
        for html, n in cur_rows:
            items.append(html)
            all_row_widths.append(n)
        cur_rows.clear()

    lines = content.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("# ") and not root_rendered:
            root_raw = line[2:].strip()
            style_m = re.search(r'\[(\w+)\]', root_raw)
            tag = style_m.group(1).lower() if style_m else "management"
            color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
            clean_name = re.sub(r'\[\w+\]', '', root_raw).strip()
            desc = ""
            if (i + 1 < len(lines) and lines[i + 1].strip()
                    and not lines[i + 1].startswith('#')
                    and not lines[i + 1].startswith('-')):
                desc = lines[i + 1].strip()
                i += 1
            desc_html = f'<span class="p-role">{md_inline(desc)}</span>' if desc else ''
            root_html = (
                f'<div class="col-root-card" style="border-left-color:{color}">'
                f'<span class="p-name">{md_inline(clean_name)}</span>{desc_html}</div>'
            )
            root_rendered = True
        elif line.startswith("## "):
            flush_rows()
            raw_header = line[3:].strip().replace('{extra}', '').strip()
            items.append(f'<div class="flat-section-label">{md_inline(raw_header)}</div>')
        elif line.startswith("- "):
            raw = line[2:].strip()
            is_extra = '{extra}' in raw
            raw = raw.replace('{extra}', '').strip()
            count_m = re.search(r'\{(\+\d+)\}', raw)
            count_badge = ''
            if count_m:
                count_badge = f'<span class="compact-count">{count_m.group(1)}</span>'
                raw = (raw[:count_m.start()] + raw[count_m.end():]).strip()
            parts = [p.strip() for p in raw.split('::')]
            pills = ''.join(_render_pill(p) for p in parts)
            extra_cls = ' extra-detail' if is_extra else ''
            cur_rows.append((
                f'<div class="pill-row{extra_cls}">{pills}{count_badge}</div>',
                len(parts),
            ))
        i += 1

    flush_rows()
    global_max = max(all_row_widths, default=1)
    body_html = f'<div class="flat-grid" style="--flat-cols:{global_max}">{"".join(items)}</div>'
    return root_html + body_html


# Column accent colours for card-grid (keyed by lowercase header text)
_CARD_GRID_COLORS = {
    "lead": "#F59E0B", "pe": "#3B82F6", "pm": "#8B5CF6", "pa": "#06B6D4", "need": "#FFFFFF",
}

# Column flex widths for card-grid (default 1fr; keyed by lowercase header text)
_CARD_GRID_WIDTHS = {
    "need": "2fr",
}


def _render_role_legend() -> str:
    role_labels = [
        ("product",      "Product"),
        ("engineering",  "Engineering"),
        ("architecture", "Architecture"),
        ("lead",         "Leadership"),
        ("management",   "Business"),
        ("support",      "Support"),
    ]
    items = [
        f'<span class="legend-item">'
        f'<span class="legend-swatch" style="background:{ROLE_COLORS[k]}"></span>{label}'
        f'</span>'
        for k, label in role_labels
    ]
    items.append(
        f'<span class="legend-item">'
        f'<span class="legend-swatch" style="background:{_DEFAULT_COLOR}"></span>Other'
        f'</span>'
    )
    return f'<div class="role-legend">{"".join(items)}</div>'


def render_table_as_card_grid(lines: list[str]) -> str:
    """Render a markdown table as a card grid with coloured left borders.
    Empty / '—' cells become ghost placeholders to keep column alignment."""
    rows = [l for l in lines if l.strip().startswith("|")
            and not re.match(r"^\|[-| :]+\|$", l.strip())]
    if len(rows) < 2:
        return ""
    headers = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    n_cols = len(headers)
    col_colors = [_CARD_GRID_COLORS.get(h.lower(), "#6B7280") for h in headers]
    col_keys = [h.lower() for h in headers]

    col_widths = " ".join(
        _CARD_GRID_WIDTHS.get(k, "1fr") for k in col_keys[1:]
    )
    html = (
        f'<div class="org-card-grid" '
        f'style="grid-template-columns:160px {col_widths}">'
    )
    _STREAM_WIDTH = "160px"
    for i, (h, color, key) in enumerate(zip(headers, col_colors, col_keys)):
        width = _STREAM_WIDTH if i == 0 else _CARD_GRID_WIDTHS.get(key, "1fr")
        html += f'<div class="gcg-header" data-col="{key}" data-col-width="{width}" style="color:{color}">{md_inline(h)}</div>'
    for row in rows[1:]:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        while len(cells) < n_cols:
            cells.append("—")
        html += f'<div class="gcg-stream" data-col="{col_keys[0]}">{md_inline(cells[0])}</div>'
        for ci, cell in enumerate(cells[1:n_cols], 1):
            is_empty = cell in ("—", "")
            if is_empty:
                html += f'<div class="gcg-cell gcg-cell--empty" data-col="{col_keys[ci]}"></div>'
            else:
                html += (
                    f'<div class="gcg-cell" data-col="{col_keys[ci]}" style="border-left-color:{col_colors[ci]}">'
                    f'{md_inline(cell)}</div>'
                )
    html += '</div>'
    return html


def render_orgchart_steps(meta: dict, body: str) -> str:
    title = meta.get("slide_title", "")

    steps = []
    for m in STEP_RE.finditer(body):
        attrs = parse_step_attrs(m.group(2))
        steps.append({
            'step':            int(m.group(1)),
            'label':           attrs['label'],
            'col':             attrs['col'],
            'cols':            attrs['cols'],
            'group':           attrs['group'],
            'root':            attrs['root'],
            'content':         m.group(3).strip(),
            'flex':            attrs['flex'],
            'format':          attrs['format'],
            'compact_on_step': attrs['compact_on_step'],
            'layout':          attrs['layout'],
            'hide_cols':       attrs['hide_cols'],
            'flex_on_step':    attrs['flex_on_step'],
        })

    track_html = '<div class="step-track">'
    for s in sorted(steps, key=lambda x: x['step']):
        active = ' active' if s['step'] == 1 else ''
        track_html += f'<div class="step-pip{active}" data-step="{s["step"]}">{s["label"]}</div>'
    track_html += '</div>'

    sorted_steps = sorted(steps, key=lambda x: x['col'])
    cols_html = ''
    i = 0
    while i < len(sorted_steps):
        s = sorted_steps[i]
        group = s.get('group')
        if group is not None:
            group_steps = []
            j = i
            while j < len(sorted_steps) and sorted_steps[j].get('group') == group:
                group_steps.append(sorted_steps[j])
                j += 1
            root_html = ''
            for gs in group_steps:
                if gs.get('root'):
                    raw = gs['root']
                    style_m = re.search(r'\[(\w+)\]', raw)
                    tag = style_m.group(1).lower() if style_m else 'management'
                    color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
                    cleaned = re.sub(r'\[\w+\]', '', raw).strip()
                    name, _, role = cleaned.partition('/')
                    role_html = f'<span class="p-role">{md_inline(role.strip())}</span>' if role.strip() else ''
                    root_html = (
                        f'<div class="col-group-root" style="border-left-color:{color}">'
                        f'<span class="p-name">{md_inline(name.strip())}</span>{role_html}'
                        f'</div>'
                    )
                    break
            inner = ''
            for gs in group_steps:
                hidden = ' hidden' if gs['step'] != 1 else ''
                compact_attr = f' data-compact-on-step="{gs["compact_on_step"]}"' if gs.get('compact_on_step') else ''
                hide_cols_attr = f' data-hide-cols="{gs["hide_cols"]}"' if gs.get('hide_cols') else ''
                flex_on_step_attr = f' data-flex-on-step="{gs["flex_on_step"]}" data-base-flex="{gs["flex"]}"' if gs.get('flex_on_step') else ''
                flex_style = f' style="flex:{gs["flex"]}"' if gs.get('flex', 1) != 1 else ''
                if gs.get('layout') == 'flat':
                    col_content = render_flat_content(gs['content'])
                elif gs.get('format') == 'card-grid':
                    col_content = render_table_as_card_grid(gs['content'].splitlines())
                elif gs.get('format') == 'table':
                    col_content = f'<div class="org-table">{parse_table(gs["content"].splitlines())}</div>'
                else:
                    col_content = render_org_col_content(gs['content'], gs['cols'])
                inner += (
                    f'<div class="org-step-col{hidden}" data-step="{gs["step"]}" data-col="{gs["col"]}"'
                    f'{compact_attr}{hide_cols_attr}{flex_on_step_attr}{flex_style}>'
                    f'<div class="col-header">{gs["label"]}</div>'
                    f'{col_content}'
                    f'</div>'
                )
            cols_html += (
                f'<div class="col-group">'
                + (f'<div class="col-group-header">{group}</div>' if group.strip() else '')
                + f'{root_html}'
                f'<div class="col-group-inner">{inner}</div>'
                f'</div>'
            )
            i = j
        else:
            hidden = ' hidden' if s['step'] != 1 else ''
            compact_attr = f' data-compact-on-step="{s["compact_on_step"]}"' if s.get('compact_on_step') else ''
            hide_cols_attr = f' data-hide-cols="{s["hide_cols"]}"' if s.get('hide_cols') else ''
            flex_on_step_attr = f' data-flex-on-step="{s["flex_on_step"]}" data-base-flex="{s["flex"]}"' if s.get('flex_on_step') else ''
            flex_style = f' style="flex:{s["flex"]}"' if s.get('flex', 1) != 1 else ''
            if s.get('layout') == 'flat':
                col_content = render_flat_content(s['content'])
            elif s.get('format') == 'card-grid':
                col_content = render_table_as_card_grid(s['content'].splitlines())
            elif s.get('format') == 'table':
                col_content = f'<div class="org-table">{parse_table(s["content"].splitlines())}</div>'
            else:
                col_content = render_org_col_content(s['content'], s['cols'])
            cols_html += (
                f'<div class="org-step-col{hidden}" data-step="{s["step"]}" data-col="{s["col"]}"'
                f'{compact_attr}{hide_cols_attr}{flex_on_step_attr}{flex_style}>'
                f'<div class="col-header">{s["label"]}</div>'
                f'{col_content}'
                f'</div>'
            )
            i += 1

    return f"""
<div class="slide slide--orgchart" data-wide="true" data-steps="{len(steps)}">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    <div class="slide-header-track-row">
      {track_html}
      {_render_role_legend()}
    </div>
  </div>
  <div class="org-canvas">
    {cols_html}
  </div>
</div>"""


def render_orgchart(meta: dict, body: str) -> str:
    if '{{step' in body:
        return render_orgchart_steps(meta, body)

    title = meta.get("slide_title", "")
    subtitle = meta.get("subtitle", "")

    root_html = ""
    sections: list[tuple[str, list[str]]] = []
    cur_section = None
    cur_people: list[str] = []

    for line in body.splitlines():
        if line.startswith("# "):
            root_html = line[2:].strip()
        elif line.startswith("## "):
            if cur_section is not None:
                sections.append((cur_section, cur_people))
            cur_section = line[3:].strip()
            cur_people = []
        elif line.startswith("- "):
            cur_people.append(line[2:].strip())

    if cur_section is not None:
        sections.append((cur_section, cur_people))

    def person_card(raw: str) -> str:
        style_match = re.search(r"\[(\w+)\]", raw)
        tag = style_match.group(1).lower() if style_match else "engineering"
        color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
        cleaned = re.sub(r"\[\w+\]", "", raw).strip()
        name, role = (cleaned.partition("/")[0], cleaned.partition("/")[2]) if "/" in cleaned else (cleaned, "")
        role_html = f'<span class="person-role">{role.strip()}</span>' if role.strip() else ""
        return f'<div class="person-card" style="border-top:3px solid {color}"><span class="person-name">{name.strip()}</span>{role_html}</div>'

    root_node = ""
    if root_html:
        sty = re.search(r"\[(\w+)\]", root_html)
        tag = sty.group(1).lower() if sty else "management"
        color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
        clean_root = re.sub(r"\[\w+\]", "", root_html).strip()
        root_node = f'<div class="org-root" style="border-color:{color}">{md_inline(clean_root)}</div>'

    sections_html = ""
    for sec_name, people in sections:
        cards = "".join(person_card(p) for p in people)
        sections_html += f'<div class="org-section"><div class="org-section-label">{md_inline(sec_name)}</div><div class="org-people">{cards}</div></div>'

    subtitle_html = f'<p class="slide-subtitle">{md_inline(subtitle)}</p>' if subtitle else ""

    return f"""
<div class="slide slide--orgchart">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="org-body">
    {root_node}
    <div class="org-sections">{sections_html}</div>
  </div>
</div>"""
