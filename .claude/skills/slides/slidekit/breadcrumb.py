"""breadcrumb.py — breadcrumb navigation builder."""

import json

# Hand-drawn SVG icons (inline, no external dependencies)
_ICON_EDIT = (
    '<svg class="bc-action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"'
    ' stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M15.5 4.5l4 4M7 13l-2.5 6.5L11 17l10-10c.6-.6.6-1.5 0-2.1l-1.9-1.9'
    'c-.6-.6-1.5-.6-2.1 0L7 13z"/>'
    '<path d="M5.5 18.5l.7-2.8" opacity=".5"/>'
    '<path d="M14 6l4 4" opacity=".4" stroke-dasharray="2 2"/>'
    '</svg>'
)

_ICON_ISSUE = (
    '<svg class="bc-action-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"'
    ' stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M3.5 3.5c0-1 .9-1.5 1.8-1.5h13.4c.9 0 1.8.5 1.8 1.5v13'
    'c0 1-.9 1.5-1.8 1.5H8.5l-5 4.5V3.5z"/>'
    '<line x1="12" y1="7.5" x2="12" y2="12.5" stroke-width="2.4"/>'
    '<circle cx="12" cy="15.5" r="1.3" fill="currentColor" stroke="none"/>'
    '</svg>'
)


def _build_breadcrumb(nodes: list[dict], slide_files: list[str] | None = None,
                      repo_url: str | None = None,
                      slides_path: str | None = None) -> str:
    html = '<nav class="breadcrumb" id="breadcrumb" aria-label="Presentation navigation">'
    # Hamburger menu (left side)
    html += (
        '<div class="bc-menu">'
        '<button class="bc-menu-btn" id="bcMenuBtn" onclick="toggleSlidePicker(event)" title="Show/hide slides">'
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"'
        ' stroke-width="2" stroke-linecap="round">'
        '<line x1="3" y1="6" x2="21" y2="6"/>'
        '<line x1="3" y1="12" x2="21" y2="12"/>'
        '<line x1="3" y1="18" x2="21" y2="18"/>'
        '</svg>'
        '</button>'
        '<div class="slide-picker" id="slidePicker"></div>'
        '</div>'
    )
    html += '<div class="breadcrumb-nav">'
    html += '<span class="bc-arrow" onclick="handlePrev()" title="Previous">‹</span>'
    for ni, node in enumerate(nodes):
        si = node['index']
        if ni > 0:
            html += '<span class="bc-sep">·</span>'
        state = 'active' if si == 0 else 'future'
        html += (
            f'<span class="bc-slide {state}" data-slide="{si}" '
            f'title="{node["full_title"]}" onclick="bcNav({si},0)">{node["label"]}</span>'
        )
        if node['steps']:
            html += '<span class="bc-step-group">'
            for step in node['steps']:
                html += (
                    f'<span class="bc-step future" data-slide="{si}" data-step="{step["step"]}" '
                    f'onclick="bcNav({si},{step["step"]})">{step["label"]}</span>'
                )
            html += '</span>'
    html += '<span class="bc-arrow" onclick="handleNext()" title="Next">›</span>'
    html += '</div>'

    # GitHub action icons (right-aligned)
    if repo_url and slide_files:
        files_json = json.dumps(slide_files)
        # Normalise repo URL (strip trailing slash and .git)
        base = repo_url.rstrip('/')
        if base.endswith('.git'):
            base = base[:-4]
        html += '<span class="bc-actions" id="bcActions">'
        html += (
            f'<a class="bc-action" id="bcEditLink" href="#" target="_blank" '
            f'title="Edit this slide on GitHub">{_ICON_EDIT}</a>'
        )
        html += (
            f'<a class="bc-action" id="bcIssueLink" href="#" target="_blank" '
            f'title="Open issue for this slide">{_ICON_ISSUE}</a>'
        )
        html += '</span>'
        # Inject data for runtime.js
        sp = slides_path or ''
        html += (
            f'<script>window.__slidekit={{'
            f'repoUrl:{json.dumps(base)},'
            f'slidesPath:{json.dumps(sp)},'
            f'slideFiles:{files_json}'
            f'}}</script>'
        )

    html += '</nav>'
    return html
