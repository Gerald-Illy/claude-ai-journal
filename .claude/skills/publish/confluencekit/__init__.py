"""confluencekit — Publish markdown artifacts to Confluence pages.

Uses system keyring for API token storage (no .env needed).

Usage from a per-artifact update-confluence.py::

    import sys
    from pathlib import Path

    def _repo_root():
        d = Path(__file__).resolve().parent
        while d != d.parent:
            if (d / "CLAUDE.md").exists():
                return d
            d = d.parent

    sys.path.insert(0, str(_repo_root() / ".claude" / "skills" / "publish" / "confluencekit"))
    from confluencekit import publish

    publish(
        page_id="123456",
        title="My Page Title",
        md_file=Path(__file__).parent / "artifact.md",
        html_file=Path(__file__).parent / "artifact.html",  # optional
        base_url="https://mysite.atlassian.net",
        email="user@example.com",
        github_repo="https://github.com/org/repo",
        source_path="workspace/artifact/artifact.md",
    )

Token setup (one-time)::

    python -c "import keyring; keyring.set_password('confluencekit', 'you@example.com', 'YOUR_TOKEN')"
"""
