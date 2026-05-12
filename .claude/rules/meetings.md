# Meeting Log Rules

## File Organization

**Single meeting:** `/meetings/YYYY-MM-DD-[title].md`

**Recurring meeting (auto-detected):**
When a second meeting with same title/attendees appears:
1. Create folder: `/meetings/YYYY-MM-DD-[title] ([frequency] [day] [HHMM])/`
2. Move existing file into folder as `YYYY-MM-DD.md`
3. Add new meeting as `YYYY-MM-DD.md` in folder
4. Create `INDEX.md` with tiered tables

**Folder naming:**
- `YYYY-MM-DD-[title]/` — one-off or unclear
- `YYYY-MM-DD-[title] (weekly mo 0900)/` — known recurring
- Day abbreviations: mo, tu, we, th, fr, sa, su; Time: HHMM (24-hour)

## File Format

```
# [Title]

**When:** [Date/Day Time or "Recurring: Weekly, Monday 9:00"]
**Attendees:** [Names]
**CC:** [Names, if applicable]

**Agenda:**
- [item or "to be defined"]

**Outcome:**
[key decisions/outcomes or "to be defined"]

---

## :top: Current Focus

### Follow-ups
[open tasks with assignees]

### Open Questions
[unresolved items]

### Watch (Risks)
[active risks]

---

## YYYY-MM-DD (Day of Week)

### Raw (Tagged)

[tagged raw notes with section headings, bullets, clear breaks]
```

## Rules

- **Numbered lists** — always number Follow-ups (T1, T2...), Open Questions (Q1, Q2...), Watch/Risks (R1, R2...) so items can be referenced directly
- **Newest entries first** — most recent at the top
- **Include speaker names inline** in raw notes
- **Structure for readability** — section headings, bullets, blank lines
- **Current Focus** — live tracking, remove items only when resolved
- **No assumptions** — only explicit information
- **Raw notes stay raw** — preserve full context
- **Include creator info** — `**Created by:** <user-name> powered by <model-name> — YYYY-MM-DD` at end; on modification add `**Modified last by:** <user-name> powered by <model-name> — YYYY-MM-DD` directly after

## After Every New Meeting

1. Update `CHANGELOG.md` with `/log-changes` command
2. If folder: update `INDEX.md`
3. Check compression rules

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-04-28 (corrected path: meetings/ is at root, not journal/meetings/)
