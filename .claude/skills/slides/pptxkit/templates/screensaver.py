"""pptxkit.templates.screensaver — Closing slide renderer.

Uses the End layout as-is — no custom overlays.
"""


def render(prs, layout, meta, body):
    """Render the standard closing slide."""
    slide = prs.slides.add_slide(layout)
    return slide
