"""title.py — title slide renderer.

Body syntax:
  # Big Heading          ← main heading (falls back to slide_title)
  > Tagline              ← tagline (falls back to subtitle)
  - chip text            ← rendered as monospace pills
"""

import re
from core import md_inline


def render_title(meta: dict, body: str) -> str:
    title = meta.get("slide_title", "")
    subtitle = meta.get("subtitle", "")

    h1 = re.search(r"^# (.+)$", body, re.MULTILINE)
    bq = re.search(r"^> (.+)$", body, re.MULTILINE)
    chips_raw = re.findall(r"^- \[(.+?)\]$", body, re.MULTILINE)
    plain_chips = re.findall(r"^- (.+)$", body, re.MULTILINE)

    heading = h1.group(1) if h1 else title
    tagline = bq.group(1) if bq else subtitle

    chips_html = ""
    if chips_raw:
        chips_html = '<div class="chips">' + "".join(f'<span class="chip">{c}</span>' for c in chips_raw) + "</div>"
    elif plain_chips and not chips_raw:
        chips_html = '<div class="chips">' + "".join(f'<span class="chip">{c}</span>' for c in plain_chips) + "</div>"

    return f"""
<div class="slide slide--title">
  <div class="title-content">
    <div class="eyebrow"></div>
    <h1 class="title-heading">{md_inline(heading)}</h1>
    <p class="title-tagline">{md_inline(tagline)}</p>
    {chips_html}
  </div>
  <div class="title-decoration"></div>
</div>"""
