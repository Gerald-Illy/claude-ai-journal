---
description: Capture an external document or summary as a context note. Use when processing external documents, presentations, reports, or briefs.
---

# Context Note Formatter

Format external documents and summaries into structured context notes following Journal rules.

For full agent capabilities and behavior, see the shared reference: `.claude/skills/_shared/note-formatter.md`

---

## Workflow

Follow the **Standard Workflow** from `.claude/skills/_shared/note-formatter.md`:
1. Open editor for raw input (Step 1)
2. Format the context note (Step 2 — details below)
3. Preview formatted file in editor before finishing (Step 3)

### Context-specific fields to extract:

1. **Date** — YYYY-MM-DD
2. **Title** — topic or source name
3. **Type** — presentation / report / brief / document / ...
4. **Source** — exact link or file path (copied completely)
5. **Content** — the document text or summary

Then apply folder logic:
- If no document with this title exists yet → create `context/YYYY-MM-DD-[title].md`
- If a document with this title already exists → create folder `context/[title]/`, move existing file as `YYYY-MM-DD.md`, add new file as `YYYY-MM-DD.md`, create `INDEX.md`

Produce the context file in this format:

```
# YYYY-MM-DD — [Title]

**Source:** [exact link or file reference]
**Type:** [presentation / report / brief / document / ...]

---

[Content or summary — structured with headings, bullets, clear breaks]

[Optional inline tags where clearly applicable: [decision], [risk], [task], etc.]

---

**Created by:** <user-name> powered by <model-name> — YYYY-MM-DD
```

INDEX.md format (when folder is created):

```
# [Title]

| Date | Type | Highlights | Source | Link |
|------|------|------------|--------|------|
| YYYY-MM-DD | [type] | [1-line summary] | [source name] | [YYYY-MM-DD.md] |
```

Refer to `.claude/rules/context.md` for full rules.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-24
**Modified last by:** <user-name> powered by <model-name> — 2026-05-10 (added standard editor workflow reference)
