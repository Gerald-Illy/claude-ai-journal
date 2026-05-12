"""Template registry — maps template names to render functions."""

from templates.title import render as render_title
from templates.content import render as render_content
from templates.milestone import render as render_milestone
from templates.orgchart import render as render_orgchart
from templates.table import render as render_table
from templates.gaps import render as render_gaps
from templates.screensaver import render as render_screensaver
from templates.tree import render as render_tree

RENDERERS = {
    "title":       render_title,
    "content":     render_content,
    "milestone":   render_milestone,
    "orgchart":    render_orgchart,
    "table":       render_table,
    "gaps":        render_gaps,
    "screensaver": render_screensaver,
    "tree":        render_tree,
}
