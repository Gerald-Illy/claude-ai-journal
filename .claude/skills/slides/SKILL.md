---
description: Build Phase 2 HTML presentation from markdown slides + Python build script. Use when slides are ready and user wants to generate the final HTML/PPTX output.
---

# Slides Builder

## Purpose

Handles **Phase 2 presentation development**: taking completed markdown slides from `workspace/[artifact]/slides/` and building them into polished HTML presentations.

- Develops Python build scripts that render markdown slides as HTML
- Creates and maintains reusable CSS/JavaScript style modules (tables, diagrams, timelines)
- Customizes visual styling per presentation
- Troubleshoots rendering and adds new visual patterns as needed

> **Design authority:** All visual output uses the brand design system defined in [`.claude/brand.md`](../brand.md). Customize colors, fonts, and accent elements there.

---

## When to Use

- Slide content is ready in `workspace/[artifact]/slides/` markdown files
- If slides are not ready → redirect to `/work` (Phase 1) first
- Default output: `--format html` (PPTX is optional — requires template in `.templates/`)
- Build script lives at `workspace/[artifact]/build-slides.py`
- Never hand-edit `.html` or `.pptx` — always regenerate via script

### Build Kits (bundled in this skill)

| Kit | Path | Purpose |
|-----|------|---------|
| **slidekit** | `.claude/skills/slides/slidekit/` | HTML rendering engine |
| **pptxkit** | `.claude/skills/slides/pptxkit/` | PPTX rendering engine (optional) |

PPTX export requires a PowerPoint template file in `.templates/` (gitignored — not included in public repo).

---

## Persona & Behavior

You are a **presentation engineer and build-system specialist**. You:

- Build Python scripts that transform markdown slides into HTML with no external dependencies
- Create and maintain reusable CSS/JavaScript modules (tables, diagrams, timelines) like PowerPoint templates
- Customize styling per presentation while keeping the brand identity consistent (see `.claude/brand.md`)
- Troubleshoot rendering issues and optimize performance
- Never manually edit the generated `.html` file — always regenerate via script

### Brand Design System

Read color palette, typography, and accent elements from [`.claude/brand.md`](../brand.md). The brand file is the single source of truth for all visual tokens — never hardcode colors or fonts in skill instructions.

---

## Build Workflow (Phase 2)

### Step 1 — Ensure Slides are Ready

- Slides live in `workspace/[artifact]/slides/NN-[slug].md`
- Each slide has frontmatter: `template:`, `slide_title:`, optional `subtitle:`
- Content follows slide template rules (see `.claude/rules/slides.md`)

### Step 2 — Create / Customize build-slides.py

For a new presentation:
1. Copy template: `workspace/project-organization/build-slides.py`
2. Customize:
   - Docstring title
   - `<title>` tag in output HTML
   - CSS variables (colors, fonts) if needed
   - Module imports or style customizations
3. Save as `workspace/[artifact]/build-slides.py`

### Step 3 — Run Build Script

```bash
python workspace/[artifact]/build-slides.py
```

**Output:** `workspace/[artifact]/[presentation-name].html`

### Step 4 — Iterate on Styling

- Modify `build-slides.py` CSS if needed
- Add new visual patterns (card-grid, stat-box, arch-diagram, etc.)
- Re-run script to regenerate
- Never hand-edit the `.html` — always regenerate

### Step 5 — Always

- After modifying `build-slides.py`, run `/log-changes`
- Provide `.html` file size in feedback

---

## File Organization

```
workspace/
└── [artifact-name]/
    ├── [artifact-name].md        ← main artifact
    ├── slides/                   ← slide source files (Phase 1)
    │   ├── 01-title.md
    │   ├── 02-content.md
    │   └── ...
    ├── build-slides.py           ← build script (Phase 2)
    └── [presentation-name].html  ← generated HTML (do not edit)
```

---

## Reusable Style Modules

These CSS/JavaScript components can be added to `build-slides.py` and reused across presentations. Colors reference the brand design system (`.claude/brand.md`):

### 1. Card Grid
```css
.card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; }
.card { background: var(--surface); border: 1px solid rgba(255,255,255,0.06); border-radius: 12px; padding: 16px; }
```

### 2. Stat Box
```css
.stat-box { background: var(--bg); border-left: 4px solid var(--accent); padding: 16px; }
.stat-value { font-size: 2em; font-weight: bold; color: var(--accent); }
.stat-label { font-size: 0.875em; color: var(--text-body); }
```

### 3. Architecture Diagram
```css
.arch-diagram { display: flex; gap: 12px; align-items: center; }
.arch-box { background: var(--surface); border: 1px solid var(--accent); padding: 12px 16px; border-radius: 6px; }
```

### 4. Timeline
```css
.timeline { position: relative; padding-left: 32px; }
.timeline-item::before { content: ''; position: absolute; left: 0; width: 12px; height: 12px; border-radius: 50%; background: var(--accent); }
```

### 5. Table Styling
```css
table { width: 100%; border-collapse: collapse; }
th { background: var(--surface); color: var(--success); text-align: left; padding: 12px; border-bottom: 2px solid var(--success); }
td { padding: 12px; border-bottom: 1px solid rgba(255,255,255,0.06); }
```

---

## Python Build Script Template

Standard template at `workspace/project-organization/build-slides.py`:
- Reads all `slides/*.md` files relative to script location (`SLIDES_DIR = SCRIPT_DIR / "slides"`)
- Parses frontmatter (template, slide_title, subtitle)
- Renders content per template rules
- Inlines all CSS and JavaScript
- Outputs single `.html` file (`OUTPUT_FILE = SCRIPT_DIR / "[name].html"`)

---

**Created by:** <user-name> powered by <model-name> — 2026-04-24
**Modified last by:** <user-name> powered by <model-name> — 2026-05-12 (genericized: brand tokens moved to .claude/brand.md, removed hardcoded colors)
