# Journal Log Rules

## File Organization

**Single journal:** `/journal/YYYY-MM-DD-[title].md`

**Recurring journal (auto-detected):**
When a second journal with same title appears:
1. Create folder: `/journal/YYYY-MM-DD-[title]/`
2. Move existing file into folder as `YYYY-MM-DD.md`
3. Add new journal as `YYYY-MM-DD.md` in folder
4. Create `INDEX.md` with table: Date | Highlights | Link

## File Format

```
# YYYY-MM-DD — [Title]

[tagged raw notes with section headings, bullet points, clear breaks]
```

## Rules

- **Newest entries first**
- **File naming:** `YYYY-MM-DD-[Title].md`
- **Inline tags** — `[decision]`, `[task]`, `[owner]`/`[responsibility]`, `[question]`, `[risk]`, `[requirement]`/`[support]`
- **Structure for readability** — section headings, bullets, paragraph breaks
- **No assumptions** — only explicit information
- **Include creator info** — `**Created by:** <user-name> powered by <model-name> — YYYY-MM-DD` at end; on modification add `**Modified last by:** <user-name> powered by <model-name> — YYYY-MM-DD` directly after

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-04-24
