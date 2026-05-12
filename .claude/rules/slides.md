# Slides Rules

## Purpose

Slides live in `workspace/[artifact]/slides/` and are developed during **Phase 1 of presentations**. They are markdown files with frontmatter + content, version-controlled and ready for HTML/PPTX build via Phase 2.

See `.claude/skills/slides/slide-content.md` for full templates, visual patterns, and development workflow.

---

## File Organization

```
workspace/
└── [artifact-name]/
    └── slides/
        ├── 01-title.md
        ├── 02-overview.md
        └── ...
```

**Naming:** `NN-[slug].md` — two-digit prefix, lowercase hyphenated slug.

---

## File Format

```markdown
---
template: title | content | orgchart | table | gaps | milestone | screensaver
slide_title: Declarative Headline (Required)
subtitle: Optional legend or context
---

[body content]

<!--
context:
[Intent, story, key decisions, what was left out and why, open questions.]
-->
```

**Context block:** Required whenever user provides verbal or written reasoning. Update in place across sessions — never duplicate.

---

## Templates (quick reference — full details in slides.md)

| Template | Use for | Key constraint |
|----------|---------|---------------|
| `title` | Cover, section separators | `# heading`, `> subtitle`, `- chips` |
| `content` | Most slides | ≤5 bullets, ≤8 words each |
| `orgchart` | Team / hierarchy | Max 12–15 people; `{{step N}}` for animated reveals |
| `table` | Data matrices | 3–5 columns max |
| `gaps` | Status tracking | `[open]` `[task]` `[confirm]` `[resolved]` badges |
| `milestone` | Roadmap / timeline | `{{timeline}}` node list + `## Name · Date` sections |
| `screensaver` | Closing / ambient | Full-bleed dark, CSS animation, text centered |

---

## Content Rules

- **Headline-first** — declarative headline (verb + outcome), never a label
- **≤5 bullets** per slide or section; **≤8 words** per bullet
- **Active voice** — "We deliver X" not "X is delivered"
- **Never invent data** — mark gaps with `[question]` and ask

---

## Build Output Rules

- **Never edit generated files** — `*.html` and `*.pptx` files in `workspace/` are build outputs; any direct edit will be overwritten on the next rebuild
- **Changes go into slidekit sources** — modify `.claude/skills/slides/slidekit/styles.css`, `.claude/skills/slides/slidekit/runtime.js`, `.claude/skills/slides/slidekit/breadcrumb.py`, or `.claude/skills/slides/slidekit/templates/*.py` instead

---

## Workflow

1. `/work [artifact]` → Slides sub-skill builds slides (Phase 1)
2. Edit markdown files directly between rounds
3. `/slides [artifact]` → build HTML + PPTX (Phase 2)

---

**Created by:** <user-name> powered by <model-name> — 2026-04-25
**Modified last by:** <user-name> powered by <model-name> — 2026-04-28 (added Build Output Rules: never edit generated HTML/PPTX directly)
