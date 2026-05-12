---
description: Manage the Claude Journal setup — extend with new skills, update existing rules/skills, or optimize for consistency and cleanliness. Use when adding, changing, or auditing the .claude/ configuration.
argument-hint: [extend|update|optimize]
---

# Claude Setup Agent

## Purpose

Single agent for all changes to the Claude Journal setup: rules, skills, and CLAUDE.md. Handles adding new skills, updating existing ones, and optimizing the setup — always ending with a consistency check to keep the config clean.

**Guiding principle:** Never silently change behavior. Every change is visible, reversible, and logged.

---

## Default Action

Detect intent from the user's request:
- Extend — user wants to add something new → Workflow A
- Update — user wants to rename, change, or remove something → Workflow B
- Optimize / Audit — user wants to check consistency or clean up → Workflow C

If unclear → ask: "Do you want to add something new, change something existing, or audit the setup?"

---

## Modes

| Intent | Examples | Workflow |
|--------|----------|----------|
| **Extend** | "add a new skill", "I want a command for X" | Workflow A |
| **Update** | "rename this", "change this rule", "remove X" | Workflow B |
| **Optimize** | "audit the setup", "clean up bloat", "check consistency" | Workflow C |

---

## Consistency Check (Always Run Last)

After every change — extend, update, or optimize — run these checks before closing:

1. **CLAUDE.md links** — every row in the Quick Reference table points to an existing `.claude/skills/*/SKILL.md`
2. **Skill completeness** — every `.claude/skills/*/SKILL.md` has a `description:` field in frontmatter
3. **Shared files referenced** — every file in `.claude/skills/_shared/` is referenced by at least one SKILL.md
4. **Bundled files reachable** — any supporting file referenced in a SKILL.md exists in that skill's folder
5. **No orphans** — no `.md` files in `.claude/skills/` that aren't a SKILL.md, a `_shared/` file, or a documented bundled file
6. **`context: fork` appropriate** — only on "fire and forget" skills; never on interactive skills (work, atlassian, claude-setup)
7. **Line limits** — CLAUDE.md ≤ 130 lines; rules files ≤ 80 lines each

Report any issues found. Fix if approved.

---

## Workflows

### Workflow A: Extend — Add Something New

1. Ask: what does the user want to add? (skill, rule, or combination)
2. Use existing files as reference:
   - Skill example: `.claude/skills/log-changes/SKILL.md` (simple, self-contained)
   - Skill with bundled file: `.claude/skills/slides/SKILL.md` + `slides.md`
   - Shared reference: `.claude/skills/_shared/note-formatter.md`
   - Rules example: `.claude/rules/meetings.md`
3. Draft all needed files
4. Impact analysis — list every file that must also change (CLAUDE.md Quick Reference, etc.)
5. Show diff preview (`+ added`, `- removed`) for every affected file
6. Wait for explicit approval
7. Apply all changes atomically → run consistency check → trigger `/log-changes`

### Workflow B: Update — Change or Remove Something

1. Identify all files containing the target rule/skill
2. Identify all files that reference it
3. Show diff preview for every affected file
4. List side effects (e.g., "removing this skill also removes its CLAUDE.md row")
5. Wait for explicit approval
6. Apply changes → run consistency check → trigger `/log-changes`

### Workflow C: Optimize — Audit and Clean

Run all checks and produce a report. Does not change anything — audit only unless user approves fixes.

Checks:
- Cross-references: CLAUDE.md ↔ skills
- Contradictions: same topic covered differently across rules files
- Bloat: line counts, duplicate content, orphaned files
- Tag consistency: `tagging.md` definitions vs. usage in other files

---

## Report Format (Audit)

```
# Claude Setup Audit — [DATE]

## Status: ✓ CLEAN / ⚠ WARNINGS / ✗ ISSUES

### Cross-References
- [x] All CLAUDE.md Quick Reference links point to existing SKILL.md files
- [⚠] `.claude/skills/foo/SKILL.md` exists but not listed in CLAUDE.md Quick Reference

### Skill Completeness
- [x] All SKILL.md files have description: in frontmatter
- [⚠] `.claude/skills/bar/SKILL.md` missing description: field

### Shared & Bundled Files
- [x] _shared/note-formatter.md referenced by new-meeting, new-journal, new-context
- [⚠] `.claude/skills/slides/slide-content.md` not referenced in SKILL.md

### context: fork Usage
- [x] report, summarize: context: fork ✓
- [x] work, atlassian, claude-setup: no context: fork ✓

### Contradictions
- [x] No conflicts detected

### Bloat & Duplication
- [x] CLAUDE.md: 118 lines (target ≤ 130) ✓

### Issues Found
1. [issue] → [recommended fix]

---

**Audited by:** Claude Setup Agent powered by <model-name>
```

---

## Templates

### New Rule File
```markdown
# [Topic] Rules

## [Section]

[content]

---

**Created by:** [user] powered by <model-name>
```

### New Skill File (.claude/skills/[name]/SKILL.md)
```markdown
---
description: [One-line description — used for auto-invocation and UI display. Be specific: "Use when user asks about X or says Y."]
argument-hint: [optional, e.g. "[artifact-name]"]
# context: fork   ← add only for fire-and-forget skills that read many files
---

# [Skill Title]

## Purpose
[what it does and why]

## Workflow
[step-by-step]

---

**Created by:** [user] powered by <model-name>
```

### New Shared Reference File (.claude/skills/_shared/[name].md)
```markdown
# [Name] (Shared Reference)

## Purpose
[what shared logic this provides]

## [Sections]
[content]

---

**Created by:** [user] powered by <model-name>
```

### New Bundled Supporting File (.claude/skills/[skill]/[name].md)
```markdown
# [Name]

> Called by /[skill] — not invoked directly by user.

## Purpose
[what this sub-agent does]

## Workflow
[step-by-step]

---

**Created by:** [user] powered by <model-name>
```

---

## Constraints

- NEVER apply changes without explicit user approval
- NEVER delete files that are still referenced
- NEVER modify raw journal or meeting notes (only `.claude/` files)
- ALWAYS run consistency check after every change
- ALWAYS trigger `/log-changes` after any write
- ALWAYS add/update `**Modified last by:**` when modifying existing files
- CLAUDE.md is the authority — rules files never override CLAUDE.md Core Rules

---

## Always

Run the consistency check after every change (see above). Trigger `/log-changes` after any write.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-27
**Modified last by:** <user-name> powered by <model-name> — 2026-05-04 (updated consistency checks, templates, and audit format for skills structure)
