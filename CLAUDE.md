# CLAUDE.md — AI Operating Instructions

## Quick Reference

| Need | Command | Details |
|------|---------|---------|
| First-time setup | `/setup` | See `.claude/skills/setup/SKILL.md` |
| Capture meeting | `/new-meeting` | See `.claude/skills/new-meeting/SKILL.md` |
| Capture journal | `/new-journal` | See `.claude/skills/new-journal/SKILL.md` |
| Capture journal with current context | `/journal-with-context` | See `.claude/skills/journal-with-context/SKILL.md` |
| Capture context | `/new-context` | See `.claude/skills/new-context/SKILL.md` |
| Log changes | `/log-changes` | See `.claude/skills/log-changes/SKILL.md` |
| Compress INDEX | `/compress-index` | See `.claude/skills/compress-index/SKILL.md` |
| Extend, update, or optimize Claude setup | `/claude-setup` | See `.claude/skills/claude-setup/SKILL.md` |
| Work on any artifact (content, slides, HTML) | `/work` | Say "arbeiten wir weiter an [artifact]" — skill detects intent and routes automatically |
| Explicitly rebuild HTML from existing slides | `/slides` | Shortcut for Phase 2 build — slides must already exist |
| Query software catalog (teams, components, owners) | `/juno-catalog` | ⚙️ Requires `.claude/config.md` setup |
| Query Jira, Confluence, or any Atlassian tool | `/atlassian` | ⚙️ Requires `.claude/config.md` setup |
| Publish artifact to Confluence | `/publish` | ⚙️ Requires `.claude/config.md` setup |

> **Keyword triggers:** 
> - "set up", "configure", "get started", "initialize" → `/setup` automatically
> - "jira", "confluence", any Atlassian tool → `/atlassian` automatically
> - "publish to confluence", "update confluence page", "push to confluence" → `/publish` automatically
> - "neues meeting", "new meeting", "ich hatte ein meeting", "meeting notes" → `/new-meeting` automatically
> - "neue notiz", "new journal", "journal entry", "notiz" → `/new-journal` automatically
> - "notiz mit kontext", "journal with context", "quick note from this" → `/journal-with-context` automatically
> - "arbeiten wir weiter", "let's continue on", "weiter an" → `/work` automatically

## System Purpose

Lightweight AI-assisted project journal with minimal friction note-taking, incremental tagging, and powerful querying.

**Single source of truth:** Raw notes are never rewritten, only appended.

---

## Core Rules (STRICT)

- **NEVER overwrite raw notes** — always append
- **ALWAYS append new content** — never rewrite full files
- **ONLY process new entries** — incremental updates only
- **DO NOT invent information** — stay close to original wording
- **ALWAYS write in English**
- **ALWAYS run `/log-changes` after any file creation or modification** — every change to the journal belongs in CHANGELOG.md, not just meetings
- **NEVER save to Claude memory** — do not write to `~/.claude/projects/.../memory/`; all information lands directly in the repo (journal, meeting, context, or reference file)

---

## Working Modes

### Mode 1: Note Processing

**Used when:** User adds journal or meeting notes.

**Steps:**
1. Tag raw notes inline using allowed tags
2. Include speaker name inline for meetings
3. Keep raw notes raw to preserve context

### Mode 2: Query Mode

**Used when:** User asks questions about notes.

**Rules:**
- ONLY use information from provided notes
- If unclear → say "unclear" or "not found in notes"
- DO NOT hallucinate missing data

---

## File Structure

```
Journal/
├── journal/               ← daily/topic notes
├── meetings/              ← all meeting files (root level, NOT inside journal/)
├── context/               ← external documents and summaries from outside the journal workflow
├── workspace/             ← developed artifacts built from journals/meetings (cross-session, living docs)
│   └── [artifact-name]/   ← one subfolder per artifact; slides/, build-slides.py, .html live here too
├── .claude/
│   ├── config.md          ← user configuration (identity, integrations)
│   ├── brand.md           ← design system tokens (colors, fonts, accents)
│   ├── rules/             ← specialized rules
│   └── skills/            ← skill definitions (one folder per slash command)
└── CLAUDE.md              ← this file
```

---

## Specialized Rules

See dedicated files in `.claude/rules/`:

- **`meetings.md`** — Meeting log file organization, format, and rules
- **`journals.md`** — Journal log file organization, format, and rules
- **`context.md`** — External documents and summaries: format, source referencing, and rules
- **`tagging.md`** — Tag definitions and usage examples
- **`compression.md`** — INDEX compression workflow and triggers
- **`collaboration.md`** — Session feedback format and collaboration boundaries
- **`workspace.md`** — Workspace artifact organization, versioning, and rules
- **`slides.md`** — Slide file organization, templates, and development workflow
- **`privacy.md`** — Privacy rules: section hierarchy (Public/Confidential/Private) and access recommendations

---

## Constraints

- **Markdown only** — no other formats
- **No complex metadata** — no YAML frontmatter, no databases
- **No restructuring** — do not rewrite existing files; append-only for raw notes
- **No invented information** — stay close to original wording; mark gaps with tags
- **No assumed context** — do not use information from previous conversations
- **No files beyond structure** — do not create files outside the defined folder layout
- **Links** — always copy completely and exactly
- **English only** — all output in English
- **No memory system** — the hidden Claude memory folder (`~/.claude/projects/.../memory/`) is disabled for this project; save everything in the repo instead

---

## Decision Record

This file is authoritative for all future interactions with this repository.

If behavior contradicts this file → follow this file.  
If a user explicitly overrides this file → confirm and document the override.  
Otherwise → operate strictly within these rules.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-05-13 (added /setup skill for first-run onboarding)
