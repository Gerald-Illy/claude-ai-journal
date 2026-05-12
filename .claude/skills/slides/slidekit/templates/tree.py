"""tree.py — project team tree slide renderer.

Renders a single-level hierarchy: one root node (the stream lead) with
team members in a row below. Connector lines are deliberately DASHED to
signal project/dotted-line relationships, not line reporting.

Slide markdown format:

    ---
    template: tree
    slide_title: Project Alpha — Leadership Team
    subtitle: Assembled project team · members retain their line reporting
    stream_label: Project Alpha Stream
    ---

    # Alex Morgan [lead] / Stream Lead · VP Engineering

    - Jordan Lee [lead] / Delivery Lead
    - Sam Chen [product] / Product :: Taylor Kim [management] / Program Management
    - Riley Park [engineering] / Engineering
    ...

Root node:  # Name [role] / Role Title
Members:    - Name [role] / Role Title
Pairs:      - Name A [role] / Title :: Name B [role] / Title  (rendered side-by-side, same card size)
"""

import re
from core import md_inline, ROLE_COLORS, _DEFAULT_COLOR, role_wallpaper


def _parse_person(raw: str) -> tuple[str, str, str]:
    """Return (name, role_tag, role_title) from 'Name [tag] / Title'."""
    tag_m = re.search(r'\[(\w+)\]', raw)
    tag = tag_m.group(1).lower() if tag_m else ''
    cleaned = re.sub(r'\[\w+\]', '', raw).strip()
    if '/' in cleaned:
        name, _, title = cleaned.partition('/')
    else:
        name, title = cleaned, ''
    return name.strip(), tag, title.strip()


def _member_card(raw: str) -> str:
    name, tag, title = _parse_person(raw)
    color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
    title_html = f'<span class="tree-member-role">{md_inline(title)}</span>' if title else ''
    return (
        f'<div class="tree-member-card" style="border-top-color:{color}">'
        f'<span class="tree-member-name">{md_inline(name)}</span>'
        f'{title_html}'
        f'</div>'
    )


def _render_item(raw: str) -> str:
    """Render a single card or a paired group (:: separator)."""
    if '::' in raw:
        parts = [p.strip() for p in raw.split('::')]
        cards = ''.join(_member_card(p) for p in parts)
        return f'<div class="tree-member-pair">{cards}</div>'
    return _member_card(raw)


def render_tree(meta: dict, body: str) -> str:
    title        = meta.get('slide_title', '')
    subtitle     = meta.get('subtitle', '')
    stream_label = meta.get('stream_label', '')

    root_raw = ''
    members: list[str] = []

    for line in body.splitlines():
        if line.startswith('# '):
            root_raw = line[2:].strip()
        elif line.startswith('- '):
            members.append(line[2:].strip())

    root_html    = _root_card(root_raw) if root_raw else ''
    members_html = ''.join(_render_item(m) for m in members)

    subtitle_html = (
        f'<p class="slide-subtitle">{md_inline(subtitle)}</p>' if subtitle else ''
    )
    label_html = (
        f'<span class="tree-stream-label">{md_inline(stream_label)}</span>'
        if stream_label else ''
    )

    wallpaper = role_wallpaper()

    return f"""
<div class="slide slide--tree" data-wide="true" style="{wallpaper}">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
    {subtitle_html}
  </div>
  <div class="tree-body">
    {root_html}
    <div class="tree-team-wrap">
      <div class="tree-team">
        {members_html}
      </div>
    </div>
  </div>
</div>"""


def _root_card(raw: str) -> str:
    name, tag, title = _parse_person(raw)
    color = ROLE_COLORS.get(tag, _DEFAULT_COLOR)
    title_html = f'<span class="tree-root-role">{md_inline(title)}</span>' if title else ''
    return (
        f'<div class="tree-root-node" style="border-color:{color}">'
        f'<span class="tree-root-name">{md_inline(name)}</span>'
        f'{title_html}'
        f'</div>'
    )
