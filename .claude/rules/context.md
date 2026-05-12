# Context Rules

## Purpose

The `context/` folder holds **external documents and summaries brought in for reference** — presentations, briefs, reports, or any finished artifact from outside the journal workflow.

These are **not journal entries.** They are fixed artifacts captured at a point in time.

## File Types

- **Full document** — the external content added directly as markdown
- **Summary with source reference** — a condensed version with a `**Source:**` line pointing to the original

## File Organization

**Single document:** `context/YYYY-MM-DD-[title].md`

**Recurring topic (auto-detected):**
When a second document with the same title appears:
1. Create folder: `context/[title]/`
2. Move existing file into folder as `YYYY-MM-DD.md`
3. Add new document as `YYYY-MM-DD.md` in folder
4. Create `INDEX.md` with table: `Date | Type | Highlights | Source | Link`

## File Format

```
# YYYY-MM-DD — [Title]

**Source:** [exact link or file reference, copied completely]  
**Type:** [presentation / report / brief / document / ...]

---

[Content or summary — structured with headings, bullets, clear breaks]

[Optional inline tags where clearly applicable: [decision], [risk], [task], etc.]
```

## Rules

- **File naming:** `YYYY-MM-DD-[title].md`
- **Not append-only** — these are fixed artifacts, not growing logs
- **Source required** — always include a `**Source:**` line, even if it's an internal path or SharePoint link
- **Tags optional** — only use if clearly applicable; do not force tags
- **Include creator info** — `**Created by:** <user-name> powered by claude - sonnet 4.6 — YYYY-MM-DD` at end; on modification add `**Modified last by:** <user-name> powered by claude - sonnet 4.6 — YYYY-MM-DD` directly after

---

**Created by:** <user-name> powered by <model-name> — 2026-04-24
**Modified last by:** <user-name> powered by <model-name> — 2026-04-24
