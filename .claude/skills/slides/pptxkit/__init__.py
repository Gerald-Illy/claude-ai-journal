"""pptxkit — Generic PPTX presentation builder from markdown slides.

Usage:
    import sys
    from pathlib import Path

    def _repo_root():
        d = Path(__file__).resolve().parent
        while d != d.parent:
            if (d / "CLAUDE.md").exists():
                return d
            d = d.parent
        return Path(__file__).resolve().parent.parent

    sys.path.insert(0, str(_repo_root() / ".claude" / "skills" / "slides" / "pptxkit"))
    from pptxkit import build

    build(slides_dir=..., output_file=..., template_pptx=..., title=...)
"""
