---
description: Create a journal entry that captures the current conversation context. Use when user says "/journal-with-context", "notiz mit kontext", or wants to note something from an active briefing, analysis, or discussion.
---

# Journal with Context

Same as `/new-journal` but pre-fills the editor with a summary of the current conversation so the user can annotate it directly.

Useful when reading a briefing, analysis, or any active discussion and wanting to capture a quick note without losing the thread.

---

## Workflow

### Step 1 — Summarize current context

Before opening the editor, extract the key points from the current conversation:

- **Topic / artifact being discussed** — what is this about?
- **Key facts, decisions, risks, tasks** mentioned so far — max 5 bullets, keep it tight
- **Source reference** — which file, meeting, or artifact is being discussed (with relative path if known)

Do NOT invent. If context is sparse, write less.

### Step 2 — Open editor with context pre-filled

Write a temp file with the context summary as a reference block, then open it (see `.claude/skills/_shared/open-in-editor.md`):

```bash
TMPFILE=$(mktemp /tmp/journal-XXXX.md)
cat > "$TMPFILE" << 'TEMPLATE'
# Title: 

## Context (from current session — edit or delete)

**Source:** [file or topic]

- [key point]
- [key point]

---

## My Notes

<!-- Write your notes here. Save and close when done. -->

TEMPLATE
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code "$TMPFILE"
else
    ${EDITOR:-micro} "$TMPFILE"
fi
cat "$TMPFILE"
```

Replace the placeholder content with the actual context summary before opening.

**VS Code:** tab opens immediately → tell the user: "File is open in VS Code — add your notes, save with Ctrl+S, and let me know when you're done." Wait for confirmation before reading.

**CLI:** command blocks until editor closed → read output directly.

If the file is empty or unchanged → ask the user if they want to try again.

### Step 3 — Extract details and format

1. **Date** — YYYY-MM-DD (today if not specified)
2. **Title** — from `# Title:` line or first heading; ask if missing
3. **Context block** — keep as-is under `## Context`, clean up template comments
4. **Notes** — content under `## My Notes`

Format following journal rules (see `.claude/rules/journals.md` and `.claude/rules/tagging.md`):

```
# YYYY-MM-DD — [Title]

## Context

**Source:** [reference]

- [key point]

## Notes

[tagged raw notes with bullets]

---

**Created by:** <user-name> powered by <model-name> — YYYY-MM-DD
```

Determine the correct file path per journal rules.

### Step 4 — Preview and edit in editor

Write the formatted content to the target file path, then open it for review:

```bash
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code --wait "$FILEPATH"
else
    ${EDITOR:-micro} "$FILEPATH"
fi
```

**VS Code:** tell the user: "File is open in VS Code — review and adjust if needed, save with Ctrl+S, and let me know when you're done."

**CLI:** command blocks until editor closed → continue automatically.

After the editor closes, run `/log-changes`.

---

**Created by:** <user-name> powered by <model-name> — 2026-05-10
**Modified last by:** <user-name> powered by <model-name> — 2026-05-10 (VS Code/CLI detection: opens VS Code tab when TERM_PROGRAM=vscode, otherwise terminal editor)
