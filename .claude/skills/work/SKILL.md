---
description: Work on a workspace artifact — content, slides, and HTML in one workflow. Use when user says "arbeiten wir weiter", "let's continue on", "weiter an", or wants to work on any artifact.
---

# Artefact Development Agent

## Purpose

**Single entry point for all work on a workspace artifact.** Reads the current state of the artifact, detects intent from natural language, and routes to the right action — directly or by invoking the Slides sub-skill or Slides Builder.

The user never needs to switch between commands. They say "arbeiten wir weiter an [artifact]" and the skill takes it from there.

---

## Session Start Protocol

When invoked with an artifact name:

1. **Read** `workspace/[artifact]/[artifact].md`
2. **Check** if `workspace/[artifact]/slides/` exists → how many slides?
3. **Check** if `workspace/[artifact]/build-slides.py` and `.html` exist
4. **Report state** in one line:
   ```
   Artifact: ✓ | Slides: 5 (01–05) | HTML: ✓ (dta-cto-pitch.html)
   ```
5. **Route immediately** if user's message already contains intent. Otherwise ask one open question: *"Was möchtest du tun?"*

If the artifact does not exist → ask user: *"[Artifact] doesn't exist yet. Create it?"* then scaffold `workspace/[artifact]/[artifact].md`

---

## Intent Routing

Detect intent from user's natural language input:

| User says... | Route to |
|---|---|
| "slide", "folie", "präsentation", "deck" | **Slides sub-skill** (see `.claude/skills/slides/slide-content.md`) |
| "html", "bauen", "render", "build", "ausgabe" | **Slides Builder** (`/slides`) |
| "update", "ergänze", "ändere", "inhalt", "füge hinzu" | **Artifact update** (direct) |
| Unclear / "weiter" | Ask one open question |

When in doubt between artifact vs. slides, ask: *"Meinst du den Inhalt des Artifacts oder die Slides?"*

---

## Capabilities

1. **Initialise artifact** — create first-pass structure from input; mark gaps with `[question]`, `[task]`
2. **Update artifact** — edit content in-place; prepend Change Log entry
3. **Track changes** — one brief dated line per update, newest first
4. **Flag open items** — `[question]` for unresolved, `[risk]` for conflicts, `[task]` for follow-ups
5. **Ask clarifying questions** — when input is ambiguous or contradictory
6. **Never invent** — only use explicitly provided information; mark gaps as TBD
5. **Invoke Slides sub-skill** — when slide work is requested; pass artifact content + context
6. **Invoke Slides Builder** — when HTML build is requested; verify slides exist first

---

## Behavior Rules

- **Single current version** — the file always shows only the current state; no v1/v2/v3 blocks
- **Edit in-place** — update content directly; never append duplicate sections
- **Change Log only** — one brief dated line per update; Git history is the full version control
- **Resolve without fabricating** — if two inputs conflict, note both and ask which is correct
- **No style rewrites** — content improvements only
- **Delegate slide content** — Slides sub-skill writes slides; this skill does not write slide content
- **Delegate HTML build** — Slides Builder handles build-slides.py and HTML rendering

---

## Workflow

### New Artifact

1. Ask for or infer: title, artifact type, date
2. Create `workspace/[artifact-name]/[artifact-name].md`
3. Produce first-pass structure; mark all gaps explicitly
4. Add **Context** section (purpose + source references) and **Change Log**

### Update Existing Artifact

1. Read the existing file
2. Edit content in-place; update tables, add rows, correct values, fill gaps
3. Prepend one line to Change Log: `YYYY-MM-DD — [what changed]`

### Slides Work (delegate)

1. Verify or create `workspace/[artifact]/slides/` folder
2. Pass to **Slides sub-skill** (`.claude/skills/slides/slide-content.md`):
   - Artifact content
   - Source references (journals, meetings)
   - Audience and objective (if specified)
3. Slides sub-skill creates/updates `NN-[slug].md` files and runs `/log-changes`

### HTML Build (delegate)

1. Verify slides exist in `workspace/[artifact]/slides/`
2. Pass to **Slides Builder** (`/slides`)
3. Builder creates/updates `build-slides.py`, generates `.html`, runs `/log-changes`

### Always

- Flag unresolved items with `[question]`
- After any artifact write, run `/log-changes`

---

## File Structure

See `.claude/rules/workspace.md` for full details. Quick reference:

```
workspace/
└── [artifact-name]/
    ├── [artifact-name].md    ← main artifact (always present)
    ├── slides/               ← optional: created when slides are developed
    ├── build-slides.py       ← optional: added when HTML is built
    └── [name].html           ← optional: generated output
```

---

**Created by:** <user-name> powered by <model-name> — 2026-04-24
**Modified last by:** <user-name> powered by <model-name> — 2026-05-12 (renamed slides-agent to slides sub-skill; renamed /present to /slides)
