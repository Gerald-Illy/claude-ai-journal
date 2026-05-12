# SlideKit — Developer Spec

Quick-reference for AI-assisted development. Read this first; only open individual files when making targeted changes.

---

## Package Layout

```
.slidekit/
├── slidekit.py          ← orchestrator: glob slides, call renderers, embed CSS+JS, write HTML
├── core.py              ← shared helpers (see API below)
├── breadcrumb.py        ← _build_breadcrumb(nodes) → HTML string
├── styles.css           ← all CSS, embedded at build time
├── runtime.js           ← all navigation JS, embedded at build time
└── templates/
    ├── title.py         ← template: title
    ├── content.py       ← template: content  (+ card-grid pattern)
    ├── orgchart.py      ← template: orgchart (+ step animation, flat, card-grid, table)
    ├── table.py         ← template: table
    ├── gaps.py          ← template: gaps
    └── milestone.py     ← template: milestone
```

**To add a new template:** create `templates/foo.py` with `render_foo(meta, body) -> str`, register it in `slidekit.py` `RENDERERS` dict.

**To change layout/animation:** edit `styles.css` and/or `runtime.js` — they are read at build time and embedded inline.

---

## core.py API

| Symbol | What it does |
|--------|-------------|
| `ROLE_COLORS` | dict: role name → hex color (`product`, `engineering`, `architecture`, `management`, `support`, `customer`, `compliance`) |
| `_DEFAULT_COLOR` | fallback color `#6B7280` |
| `parse_frontmatter(text)` | → `(meta: dict, body: str)` — splits `---` YAML header from body |
| `md_inline(text)` | `**bold**`, `*em*`, `` `code` ``, `[tag]` → HTML; use on any user-visible string |
| `render_bullets(lines)` | list of raw markdown lines → `<ul><li>…</li></ul>` |
| `parse_table(lines)` | list of `|…|` lines → `<table>…</table>` |
| `_render_pill(raw)` | `"Name [role] / Role Title {extra}"` → `.person-pill` div with color border |
| `_short_title(stem)` | `"03-org-structure"` → `"Org Structure"` (breadcrumb label) |

---

## Template Input Syntax

### `title`
```markdown
---
template: title
slide_title: Deck Title (fallback if no # heading)
subtitle: Tagline (fallback if no > quote)
---

# Big Heading
> Tagline sentence shown below heading
- chip one
- chip two
```

### `content`
```markdown
---
template: content
slide_title: Declarative Headline
subtitle: Optional legend
---

## Section Label
- bullet one **bold** *em* `code` [tag]
- bullet two

## Another Section
- ...

{{card-grid cols=3}}
- Card Title
  Detail line one
  Detail line two
- Another Card
  Detail line
{{/card-grid}}
```
Two modes: `## sections` with bullets, OR a single `{{card-grid}}` block (mutually exclusive per slide).

### `orgchart`
```markdown
---
template: orgchart
slide_title: Headline
subtitle: Legend
---

{{step 1 label="Step Label" col=1 cols=1 group="Group Name" root="Root Label" flex=1 format=flat|card-grid|table layout=flat compact-on-step=2 hide-cols="2:ColA,ColB"}}
# Section Header
- Name [role] / Role Title
- Name [role] / Role Title {extra}

| Col A | Col B |
|-------|-------|
| val   | val   |
{{/step}}

{{step 2 label="Step 2" col=2 cols=1}}
...
{{/step}}
```

**Step attrs:**
- `label=""` — breadcrumb label
- `col=N` — horizontal position (1-based)
- `cols=N` — column span width
- `flex=N` — flex-grow weight (default 1)
- `group=""` — wraps adjacent columns under a group header
- `root=""` — shows a root card at top of column
- `format=flat|card-grid|table` — alternate render modes
- `layout=flat` — flat pill rows (`::` separates pills on same row)
- `compact-on-step=N` — column compacts when step N is revealed
- `hide-cols="N:Col,Col"` — hides named grid columns at step N

**Pill syntax (inside `#` sections):**
```
- Name [role] / Role Title         ← standard pill
- Name [role] / Role Title {extra} ← hidden in compact mode
- Name A :: Name B [role] / Role   ← two pills side by side (flat layout)
```

### `table`
```markdown
---
template: table
slide_title: Headline
---

| Header A | Header B | Header C |
|----------|----------|----------|
| cell     | cell     | cell     |
```

### `gaps`
```markdown
---
template: gaps
slide_title: Headline
---

| Item | Owner | Status | Due |
|------|-------|--------|-----|
| name | name  | [open] | Q3  |
```
Status badges: `[open]`, `[task]`, `[confirm]`, `[resolved]`

### `milestone`
```markdown
---
template: milestone
slide_title: Headline
---

{{timeline}}
| Milestone | Date | color |
|-----------|------|-------|
| Name      | Q1   | #hex  |

## Milestone Name · Q1 2026
> One-line outcome statement
- deliverable one
- deliverable two

## Next Milestone · Q2 2026
> ...

{{bottomline}}
Key takeaway shown full-width at bottom.
```

---

## CSS Sections (styles.css)

| Section | What lives there |
|---------|-----------------|
| `:root` | Design tokens (colors, fonts, radius) |
| `body`, `.deck-wrapper`, `.deck` | Layout: height-driven 16:9, inline-flex wrapper |
| `.slide`, `.slide.active` | Slide visibility + sequential transition (exit 0.15s → enter 0.4s delay) |
| `.slide--title` | Title slide specific styles |
| `.content-*` | Content template: sections, card-grid |
| `.col-group*` | Orgchart grouped columns |
| `.deck--wide`, cinema keyframes | Wide mode + curtain animation |
| `.step-track`, `.step-pip` | Step progress indicator pills |
| `.org-canvas`, `.org-step-col` | Orgchart columns — flex-collapse transition for step reveals |
| `.org-card-grid`, `.gcg-*` | Orgchart card-grid format |
| `.org-table` | Orgchart table format |
| `.slide--orgchart` | Orgchart slide chrome |
| `.slide--table`, `.slide--gaps` | Table/gaps slide chrome |
| `.timeline-*`, `.milestone-*` | Milestone template |
| `table`, `th`, `td` | Global table styles |
| `.breadcrumb`, `.bc-*` | Bottom navigation bar |
| `.progress`, `.progress-bar` | Top progress strip |

---

## runtime.js — Key Functions

| Function | What it does |
|----------|-------------|
| `show(n, forward)` | Navigate to slide n; triggers cinema-opening for wide slides |
| `handleNext()` | Advance step on wide slide, else next slide |
| `handlePrev()` | Retreat step on wide slide, else prev slide |
| `advanceStep(slide)` | Reveal next `.org-step-col`, call `updateCardGridCols` |
| `retreatStep(slide)` | Hide last `.org-step-col`, call `updateCardGridCols` |
| `resetSteps(slide)` | Reset to step 1 (all hidden except col[data-step=1]) |
| `updateCardGridCols(slide)` | Apply `hide-cols` rules to card-grid based on current step |
| `updateTrack(slide, step)` | Update step-pip done/active states |
| `updateBreadcrumb()` | Sync bc-slide / bc-step classes to current position |
| `bcNav(slideIdx, stepNum)` | Jump to slide+step from breadcrumb click |

---

## Build Command

```bash
python workspace/[artifact]/build-slides.py
```

All output is a single self-contained `.html` file with CSS and JS inlined.
