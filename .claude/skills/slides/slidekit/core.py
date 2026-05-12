"""core.py — shared helpers for the slide builder."""

import re

ROLE_COLORS = {
    "product":      "#8B5CF6",   # violet  — vision, strategy
    "engineering":  "#3B82F6",   # blue     — precision, tech
    "architecture": "#06B6D4",   # cyan    — structure, systems
    "management":   "#10B981",   # emerald — business, growth
    "lead":         "#F59E0B",   # gold    — authority, leadership
    "support":      "#EC4899",   # pink    — care, enablement
    "customer":     "#10B981",   # emerald — business cluster
    "compliance":   "#10B981",   # emerald — business cluster
    "partner":      "#10B981",   # emerald — business cluster
    "sales":        "#10B981",   # emerald — business cluster
    "legal":        "#10B981",   # emerald — business cluster
}
_DEFAULT_COLOR = "#94A3B8"       # slate   — neutral, other

# ── Role icons (inline SVG, {c} = role color) ────────────
_ICON_A = 'width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="{c}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"'
ROLE_ICONS = {
    "lead":         '<svg {a}><circle cx="8" cy="8" r="5"/><circle cx="8" cy="8" r="1.5" fill="{c}" stroke="none"/><path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2"/></svg>',
    "product":      '<svg {a}><path d="M8 2l5.5 6L8 14 2.5 8z"/></svg>',
    "engineering":  '<svg {a}><path d="M3 4.5l4 3.5-4 3.5"/><path d="M9 12h4"/></svg>',
    "architecture": '<svg {a}><path d="M8 1.5l5.5 3.2v6.6L8 14.5l-5.5-3.2V4.7z"/></svg>',
    "partner":      '<svg {a}><path d="M8 1.5L2.5 4.5v3.5c0 4 2.5 6.5 5.5 7.5 3-1 5.5-3.5 5.5-7.5V4.5z"/></svg>',
    "compliance":   '<svg {a}><path d="M8 1.5v13M4.5 14.5h7"/><path d="M3 5.5l5-2 5 2"/><path d="M1.5 10l3-4.5 3 4.5M8.5 10l3-4.5 3 4.5"/></svg>',
    "management":   '<svg {a}><circle cx="8" cy="8" r="6"/><path d="M8 4v4.5l3 1.5"/></svg>',
}


def role_icon(tag: str) -> str:
    """Return inline SVG icon for a role tag, or empty string."""
    tpl = ROLE_ICONS.get(tag, '')
    if not tpl:
        return ''
    color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
    svg = tpl.replace('{a}', _ICON_A).replace('{c}', color)
    return f'<span class="role-icon">{svg}</span>'


def role_wallpaper(opacity: float = 0.07) -> str:
    """Generate a CSS background-image with tiling role icons.

    Returns a complete inline <style> block that targets .slide--tree.
    Icons are placed in a repeating SVG tile with varied positions and rotations.
    """
    import base64

    # Icon placements within a 480×420 tile: (role, x, y, rotation, scale)
    # Base icon size is 16×16; effective size = scale * SIZE_FACTOR (~56px at 3.5x)
    SIZE_FACTOR = 3.5
    placements = [
        ("lead",         30,   20,  -12, 1.0),
        ("product",      200,  30,   18, 0.9),
        ("engineering",  370,  10,   -8, 1.1),
        ("architecture", 100,  140,  22, 1.0),
        ("partner",      290,  160, -15, 0.9),
        ("management",   50,   280,   8, 1.1),
        ("compliance",   220,  300, -20, 1.0),
        ("lead",         380,  250,  15, 0.85),
        ("engineering",  140,  370,  -5, 0.95),
        ("product",      330,  370,  10, 1.0),
    ]

    icon_groups = []
    for role, x, y, rot, scale in placements:
        tpl = ROLE_ICONS.get(role, '')
        if not tpl:
            continue
        color = ROLE_COLORS.get(role, _DEFAULT_COLOR)
        # Build inner SVG content (strip outer <svg> wrapper)
        inner = tpl.replace('{a}', _ICON_A).replace('{c}', color)
        # Extract content between <svg ...> and </svg>
        inner = re.sub(r'^<svg[^>]*>', '', inner)
        inner = re.sub(r'</svg>$', '', inner)
        effective_scale = scale * SIZE_FACTOR
        # Compensate stroke-width so it stays visually ~1.8px after scaling
        sw = round(1.8 / effective_scale, 3)
        icon_groups.append(
            f'<g transform="translate({x},{y}) rotate({rot}) scale({effective_scale})" '
            f'opacity="{opacity}" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none">{inner}</g>'
        )

    tile_svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="420" '
        f'viewBox="0 0 480 420" fill="none" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f'{"".join(icon_groups)}'
        f'</svg>'
    )

    encoded = base64.b64encode(tile_svg.encode('utf-8')).decode('ascii')
    return f"background: #14191F url('data:image/svg+xml;base64,{encoded}') repeat;"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.index("---", 3)
    raw = text[3:end].strip()
    body = text[end + 3:].strip()
    meta = {}
    for line in raw.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta, body


def md_inline(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    badge_colors = {
        "open": "#F5841F", "task": "#1496FF", "confirm": "#B4A0FF",
        "resolved": "#73BE28", "question": "#EE79A2", "risk": "#F5841F",
        "decision": "#73BE28", "owner": "#00BFB3", "tbd": "#EAB308",
        "?": "#EAB308",
    }
    def badge(m):
        tag = m.group(1).lower()
        color = badge_colors.get(tag, "#6B7280")
        return f'<span class="badge" style="background:{color}20;color:{color};border:1px solid {color}40">{tag}</span>'
    text = re.sub(r"\[([a-zA-Z?]+)\]", badge, text)
    # Standalone TBD plain text → badge
    tbd_color = "#EAB308"
    tbd_html = f'<span class="badge" style="background:{tbd_color}20;color:{tbd_color};border:1px solid {tbd_color}40">tbd</span>'
    text = re.sub(r'\bTBD\b', tbd_html, text)
    return text


def render_bullets(lines: list[str]) -> str:
    items = [l.lstrip("-•* ").strip() for l in lines if l.strip().lstrip("-•* ")]
    html = "<ul>"
    for item in items:
        # Pull all `number` codes out and append grouped at the end
        codes = re.findall(r'`(\d+)`', item)
        clean = re.sub(r'\s*`\d+`', '', item).strip()
        rendered = md_inline(clean)
        if codes:
            rendered += ' ' + ''.join(f'<code>{c}</code>' for c in codes)
        html += f"<li>{rendered}</li>"
    html += "</ul>"
    return html


def parse_table(lines: list[str]) -> str:
    rows = [l for l in lines if l.strip().startswith("|") and not re.match(r"^\|[-| :]+\|$", l.strip())]
    if not rows:
        return ""
    html = '<table><thead>'
    for i, row in enumerate(rows):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        tag = "th" if i == 0 else "td"
        tr = "".join(f"<{tag}>{md_inline(c)}</{tag}>" for c in cells)
        if i == 0:
            html += f"<tr>{tr}</tr></thead><tbody>"
        else:
            html += f"<tr>{tr}</tr>"
    html += "</tbody></table>"
    return html


def _render_pill(raw: str) -> str:
    """`raw` may contain [role] tag and {extra} marker for compact-hide."""
    is_extra = '{extra}' in raw
    raw = raw.replace('{extra}', '').strip()
    style_m = re.search(r'\[(\w+)\]', raw)
    tag = style_m.group(1).lower() if style_m else ""
    color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
    cleaned = re.sub(r'\[\w+\]', '', raw).strip()
    name, _, role = cleaned.partition('/')
    role_html = f'<span class="p-role">{md_inline(role.strip())}</span>' if role.strip() else ''
    extra_class = ' extra-detail' if is_extra else ''
    return (
        f'<div class="person-pill{extra_class}" style="border-color:{color}">'
        f'<span class="p-name">{md_inline(name.strip())}</span>{role_html}'
        f'</div>'
    )


def _short_title(stem: str) -> str:
    """Derive breadcrumb label from filename stem, e.g. '03-org-structure' → 'Org Structure'."""
    parts = stem.split('-')
    words = parts[1:] if parts and parts[0].isdigit() else parts
    return ' '.join(w.capitalize() for w in words)
