---
description: Create a new meeting note entry. Use when user says "neues meeting", "new meeting", "ich hatte ein meeting", or "meeting notes".
---

# Meeting Note Formatter

Format raw input into structured meeting notes following Journal rules.

For full agent capabilities and behavior, see the shared reference: `.claude/skills/_shared/note-formatter.md`

---

## Workflow

Follow the **Standard Workflow** from `.claude/skills/_shared/note-formatter.md`:
1. Open editor for raw input (Step 1)
2. Format the meeting note (Step 2 — details below)
3. Preview formatted file in editor before finishing (Step 3)

### Meeting-specific fields to extract:

1. **Title** — from `# Title:` line or first heading
2. **When** — date, day, time
3. **Attendees** — who was there
4. **CC** — optional copied parties
5. **Agenda** — items discussed (or "to be defined")
6. **Outcome** — key decisions/results
7. **Raw Notes** — tagged meeting content (date as YYYY-MM-DD with day of week)

Then produce the meeting file in this format:

```
# [Title]

**When:** [Date/Day Time]
**Attendees:** [Names]
**CC:** [Names]

**Agenda:**
- [item]

**Outcome:**
[decisions/results]

---

## :top: Current Focus

### Follow-ups
- [ ] [task with owner]

### Open Questions
- [unresolved item]

### Watch (Risks)
- [active risk]

---

## YYYY-MM-DD (Day)

### Raw (Tagged)

[tagged raw notes]
```

Refer to `.claude/rules/meetings.md` for full meeting log rules.

### After saving

1. Run `/log-changes`
2. If this is a recurring meeting with an INDEX.md → check tier limits per `.claude/rules/compression.md` and suggest `/compress-index` if any threshold is reached

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-05-10 (added standard editor workflow reference)
