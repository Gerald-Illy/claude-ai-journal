# Workspace Rules

## Purpose

The `workspace/` folder holds **developed artifacts** built iteratively from journals, meetings, and external inputs. These are living documents — not raw notes, not fixed snapshots.

Unlike journals and meeting notes (which preserve raw input), workspace artifacts are actively synthesised, structured, and refined across multiple sessions.

---

## File Organization

Each artifact gets its own named subfolder:

```
workspace/
└── [artifact-name]/
    ├── [artifact-name].md         ← main artifact (always present)
    ├── build-slides.py            ← optional: build script for HTML presentation
    ├── [presentation-name].html   ← optional: generated HTML output
    └── slides/                    ← optional: slide source files
        ├── 01-title.md
        ├── 02-content.md
        ├── 03-details.md
        └── ...
```

Examples:
- `workspace/stakeholder-map/stakeholder-map.md`
- `workspace/risk-register/risk-register.md`
- `workspace/project-organization/project-organization.md` + `slides/` subfolder

**Main artifact file:** Updated in-place across sessions, never replaced.

**Slides subfolder:** Created on-demand via `/work [artifact]` when user requests presentation slides. See `.claude/rules/slides.md` for file format and `.claude/skills/slides/slide-content.md` for development workflow.

---

## File Format (Main Artifact)

```
# [Artifact Title]

## Context

[purpose and scope of the artifact]
[list of source journals/meetings/context files used as input, with links]

---

## Change Log

- YYYY-MM-DD — [what changed, one line per update, newest first]

---

## [Content sections — current state only]

[structured content: tables, lists, sections]

---

**Created by:** <user-name> powered by claude - sonnet 4.6 — YYYY-MM-DD
**Modified last by:** <user-name> powered by claude - sonnet 4.6 — YYYY-MM-DD
```

## Rules

- **Single current version** — the file always shows only the current state; no v1/v2/v3 blocks
- **Edit in-place** — update content directly; do not append duplicate sections
- **Change Log required** — one brief dated line per update, newest first; Git history is the full version control
- **Source references required** — Context section must list all journals, meetings, or context files used as input, with relative links
- **Inline tags** — `[decision]`, `[task]`, `[owner]`/`[responsibility]`, `[question]`, `[risk]`, `[requirement]`/`[support]`
- **No raw notes** — workspace is structured output only; raw input stays in `journal/` or `meetings/`
- **Include creator info** — `**Created by:** <user-name> powered by claude - sonnet 4.6 — YYYY-MM-DD` at end; on modification add `**Modified last by:** ...` directly after

---

## Slides Subdirectory (On-Demand)

When developing presentation slides for an artifact via `/work [artifact]`:

1. Develop Agent coordinates with **Slides sub-skill** (Phase 1)
2. Creates `[artifact]/slides/` subfolder with markdown slide files
3. Each slide: `NN-[slug].md` with frontmatter + content
4. Slides follow template rules in `.claude/rules/slides.md`
5. After slides complete → user moves to **Phase 2** via `/slides` (build HTML)

---

**Created by:** <user-name> powered by <model-name> — 2026-04-24
**Modified last by:** <user-name> powered by <model-name> — 2026-04-27 (removed build script section — detail lives in present.md + presentation-builder-agent)
