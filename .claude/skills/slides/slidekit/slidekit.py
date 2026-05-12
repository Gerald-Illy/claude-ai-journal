"""slidekit.py — HTML slide builder orchestrator.

Usage from a per-artifact build-slides.py:

    import sys
    from pathlib import Path

    def _repo_root():
        d = Path(__file__).resolve().parent
        while d != d.parent:
            if (d / "CLAUDE.md").exists():
                return d
            d = d.parent
        return Path(__file__).resolve().parent.parent

    sys.path.insert(0, str(_repo_root() / ".claude" / "skills" / "slides" / "slidekit"))
    from slidekit import build

    build(
        slides_dir=Path(__file__).parent / "slides",
        output_file=Path(__file__).parent / "my-presentation.html",
        title="My Presentation",
    )
"""

import re
from pathlib import Path

from core import parse_frontmatter, _short_title
from breadcrumb import _build_breadcrumb
from templates.orgchart import STEP_RE, parse_step_attrs, render_orgchart
from templates.title import render_title
from templates.content import render_content
from templates.table import render_table
from templates.gaps import render_gaps
from templates.milestone import render_milestone
from templates.screensaver import render_screensaver
from templates.tree import render_tree

BUILDER_DIR = Path(__file__).parent

RENDERERS = {
    "title":       render_title,
    "content":     render_content,
    "orgchart":    render_orgchart,
    "table":       render_table,
    "gaps":        render_gaps,
    "milestone":   render_milestone,
    "screensaver": render_screensaver,
    "tree":        render_tree,
}


def build(slides_dir: Path, output_file: Path, title: str = "Presentation",
          repo_url: str | None = None, slides_path: str | None = None) -> None:
    slide_files = [f for f in sorted(slides_dir.glob("*.md")) if not f.name.startswith("_")]
    if not slide_files:
        print("No slides found in", slides_dir)
        return

    css = (BUILDER_DIR / "styles.css").read_text(encoding="utf-8")
    js  = (BUILDER_DIR / "runtime.js").read_text(encoding="utf-8")

    slides_html = ""
    bc_nodes = []

    for i, f in enumerate(slide_files):
        text = f.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        body = re.sub(r'<!--.*?-->', '', body, flags=re.DOTALL).strip()
        template = meta.get("template", "content")
        renderer = RENDERERS.get(template, render_content)
        slides_html += renderer(meta, body) + "\n"

        full_title = meta.get("slide_title", f.stem)
        label = meta.get("nav_title") or _short_title(f.stem)
        steps = []
        for m in STEP_RE.finditer(body):
            attrs = parse_step_attrs(m.group(2))
            steps.append({'step': int(m.group(1)), 'label': attrs['label']})
        steps.sort(key=lambda x: x['step'])
        bc_nodes.append({'index': i, 'label': label, 'full_title': full_title, 'steps': steps})

    slide_filenames = [f.name for f in slide_files]
    bc_html = _build_breadcrumb(bc_nodes, slide_files=slide_filenames,
                                repo_url=repo_url, slides_path=slides_path)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{css}</style>
</head>
<body>
<div class="deck-wrapper">
  <div class="deck">
{slides_html}
  </div>
  {bc_html}
</div>
<script>{js}</script>
</body>
</html>"""

    output_file.write_text(html, encoding="utf-8")
    size_kb = output_file.stat().st_size / 1024
    print(f"Built: {output_file.name}  ({size_kb:.1f} KB)  —  {len(slide_files)} slide(s)")
