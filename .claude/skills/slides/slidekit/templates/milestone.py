"""milestone.py — milestone/timeline slide renderer.

Body syntax:
  {{timeline}}
  - Today · April 2026
  - M1 · June 2026
  - M2 · September 2026
  - M3 · December 2026
  {{/timeline}}

  ## Milestone Name · Q1 2026
  > One-line outcome statement
  - deliverable one
  - deliverable two

  {{bottomline}}
  Key takeaway shown full-width at bottom.
  {{/bottomline}}

When all node labels contain month names, an HTML timeline is rendered with
percentage-based node positions — fully responsive, no SVG distortion.
Falls back to equally-spaced dots when months can't be parsed.
"""

import re
from core import md_inline, render_bullets

_MONTHS = ["January", "February", "March", "April", "May", "June",
           "July", "August", "September", "October", "November", "December"]
_ABBREV = {m[:3].lower(): i for i, m in enumerate(_MONTHS)}

_CARD_COLORS = ["#73BE28", "#F5841F", "#1496FF", "#B4A0FF"]

_FALLBACK_COLORS = {
    2: ["#6B7280", "#1496FF"],
    3: ["#6B7280", "#73BE28", "#1496FF"],
    4: ["#6B7280", "#73BE28", "#F5841F", "#1496FF"],
}


def _parse_date(label: str) -> tuple[int, int] | None:
    ll = label.lower()
    month_idx = None
    for i, m in enumerate(_MONTHS):
        if m.lower() in ll:
            month_idx = i
            break
    if month_idx is None:
        for abbrev, i in _ABBREV.items():
            if re.search(r'\b' + abbrev + r'\b', ll):
                month_idx = i
                break
    if month_idx is None:
        return None
    year_m = re.search(r'\b(20\d{2})\b', label)
    year = int(year_m.group(1)) if year_m else 0
    return (year, month_idx)


def _seq(ym: tuple[int, int]) -> int:
    return ym[0] * 12 + ym[1]


def _all_months_between(start: tuple[int, int], end: tuple[int, int]) -> list[tuple[int, int]]:
    result = []
    y, m = start
    while (y, m) <= end:
        result.append((y, m))
        m += 1
        if m > 11:
            m = 0
            y += 1
    return result


def _split_label(label: str) -> tuple[str, str]:
    if ' · ' in label:
        parts = label.split(' · ', 1)
        return parts[0].strip(), parts[1].strip()
    return '', label.strip()


def _build_month_html(nodes: list[str], colors: list[str]) -> str | None:
    """Build month-aware HTML timeline. Percentage-based — no SVG, no distortion."""
    dates = [_parse_date(n) for n in nodes]
    if any(d is None for d in dates):
        return None
    for i in range(1, len(dates)):
        if _seq(dates[i]) <= _seq(dates[i - 1]):
            return None

    all_months = _all_months_between(dates[0], dates[-1])
    start_seq = _seq(dates[0])
    end_seq   = _seq(dates[-1])
    ms_map    = {dates[i]: (nodes[i], colors[i]) for i in range(len(nodes))}

    def x_pct(ym: tuple[int, int]) -> float:
        return (_seq(ym) - start_seq) / (end_seq - start_seq) * 100

    items: list[str] = []
    seen_years: set[int] = set()

    for ym in all_months:
        x = x_pct(ym)
        if ym in ms_map:
            label, color = ms_map[ym]
            title, date  = _split_label(label)
            seen_years.add(ym[0])
            top = f'<span class="tl-top" style="color:{color}">{title}</span>' if title else ''
            bot = f'<span class="tl-bot" style="color:{color}">{date}</span>'
            items.append(
                f'<div class="tl-ms" style="left:{x:.2f}%;background:{color}">'
                f'{top}{bot}</div>'
            )
        else:
            y, m = ym
            short = _MONTHS[m][:3]
            if y not in seen_years:
                short = f"{short}'{str(y)[2:]}"
                seen_years.add(y)
            items.append(f'<div class="tl-month" style="left:{x:.2f}%">{short}</div>')

    inner = '\n    '.join(items)
    return (
        '<div class="tl-wrap">'
        '<div class="tl-line"></div>'
        f'\n    {inner}\n  '
        '</div>'
    )


def _build_fallback_html(nodes: list[str], colors: list[str]) -> str:
    """Equally-spaced HTML dot layout — fallback when months can't be parsed."""
    n = len(nodes)
    items = []
    for i, (node, color) in enumerate(zip(nodes, colors)):
        x = i / max(n - 1, 1) * 100
        title, date = _split_label(node)
        top = f'<span class="tl-top" style="color:{color}">{title}</span>' if title else ''
        bot = f'<span class="tl-bot" style="color:{color}">{date}</span>'
        items.append(
            f'<div class="tl-ms" style="left:{x:.2f}%;background:{color}">'
            f'{top}{bot}</div>'
        )
    inner = '\n    '.join(items)
    return (
        '<div class="tl-wrap">'
        '<div class="tl-line"></div>'
        f'\n    {inner}\n  '
        '</div>'
    )


def render_milestone(meta: dict, body: str) -> str:
    title = meta.get("slide_title", "")

    # Extract {{timeline}}
    tl_match = re.search(r'\{\{timeline\}\}(.*?)\{\{/timeline\}\}', body, re.DOTALL)
    timeline_nodes = []
    if tl_match:
        tl_content = tl_match.group(1).strip()
        timeline_nodes = [l.lstrip("- ").strip() for l in tl_content.splitlines() if l.strip()]
        body = body[:tl_match.start()] + body[tl_match.end():]

    # Extract {{bottomline}}
    bottom_line = None
    bl_match = re.search(r'\{\{bottomline\}\}(.*?)\{\{/bottomline\}\}', body, re.DOTALL)
    if bl_match:
        bottom_line = bl_match.group(1).strip()
        body = body[:bl_match.start()] + body[bl_match.end():]

    # Parse ## section cards
    cards: list[tuple[str, list[str]]] = []
    cur_title, cur_lines = None, []
    for line in body.splitlines():
        if line.startswith("## "):
            if cur_title is not None:
                cards.append((cur_title, cur_lines))
            cur_title, cur_lines = line[3:].strip(), []
        elif cur_title is not None and line.strip():
            cur_lines.append(line)
    if cur_title is not None:
        cards.append((cur_title, cur_lines))

    # Build timeline
    n = max(2, min(len(timeline_nodes), 4))
    colors = _FALLBACK_COLORS.get(n, _FALLBACK_COLORS[3])
    card_colors = [c for c in colors if c != "#6B7280"] or _CARD_COLORS

    tl_inner = _build_month_html(timeline_nodes[:n], colors)
    if tl_inner:
        tl_html = f'<div class="timeline-bar">{tl_inner}</div>'
    else:
        tl_html = f'<div class="timeline-bar">{_build_fallback_html(timeline_nodes[:n], colors)}</div>'

    # Render card bodies
    def render_card_body(lines: list[str]) -> str:
        outcome, outcome_line = None, None
        for line in lines:
            if line.strip().startswith("> "):
                outcome = line.strip()[2:].strip()
                outcome_line = line
                break
        groups: list[tuple[str | None, list[str]]] = []
        cur_label, cur_bullets = None, []
        for line in lines:
            if line is outcome_line:
                continue
            bm = re.match(r'^\*\*(.+?):\*\*$', line.strip())
            hm = re.match(r'^###\s+(.+)$', line.strip())
            if bm or hm:
                if cur_bullets:
                    groups.append((cur_label, cur_bullets))
                cur_label = (bm or hm).group(1)
                cur_bullets = []
            elif line.startswith("- "):
                cur_bullets.append(line)
        if cur_bullets:
            groups.append((cur_label, cur_bullets))
        html = f'<p class="mc-outcome">{md_inline(outcome)}</p>' if outcome else ""
        for label, bullets in groups:
            lh = f'<div class="mc-group-label">{md_inline(label)}</div>' if label else ""
            html += f'<div class="mc-group">{lh}{render_bullets(bullets)}</div>'
        return html

    extra = " milestone-cards--3" if len(cards) == 3 else ""
    cards_html = f'<div class="milestone-cards{extra}">'
    for i, (ct, cl) in enumerate(cards):
        color = card_colors[i] if i < len(card_colors) else "#6B7280"
        cards_html += (
            f'<div class="milestone-card" style="border-top-color:{color}">'
            f'<h3 class="milestone-card-title" style="color:{color}">{md_inline(ct)}</h3>'
            f'{render_card_body(cl)}'
            f'</div>'
        )
    cards_html += '</div>'

    bl_html = (
        f'<div class="bottom-line"><span class="bl-arrow">→</span>'
        f'<span>{md_inline(bottom_line)}</span></div>'
    ) if bottom_line else ""

    return f"""
<div class="slide slide--milestone">
  <div class="slide-header">
    <h2 class="slide-heading">{md_inline(title)}</h2>
  </div>
  {tl_html}
  {cards_html}
  {bl_html}
</div>"""
