---
description: Create a new journal entry. Use when user says "neue notiz", "new journal", "journal entry", or "notiz".
---

# Journal Note Formatter

Format raw input into structured journal notes following Journal rules.

For full agent capabilities and behavior, see the shared reference: `.claude/skills/_shared/note-formatter.md`

---

## Workflow

### Step 1 — Open editor for input

Create a temp file, open it in the appropriate editor (see `.claude/skills/_shared/open-in-editor.md`), then read it:

```bash
TMPFILE=$(mktemp /tmp/journal-XXXX.md)
printf "# Title: \n\n<!-- Write your notes below. Save and close when done. -->\n\n" > "$TMPFILE"
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code "$TMPFILE"
else
    ${EDITOR:-micro} "$TMPFILE"
fi
cat "$TMPFILE"
```

**VS Code:** tab opens immediately → tell the user: "File is open in VS Code — write your notes, save with Ctrl+S, and let me know when you're done." Wait for confirmation before reading.

**CLI:** command blocks until editor is closed → read output directly.

If the file is empty or only contains the template comment → ask the user if they want to try again.

### Step 2 — Extract details and format

1. **Date** — YYYY-MM-DD (today if not specified)
2. **Title** — from `# Title:` line or first heading; ask if missing
3. **Content** — everything below the title line

Format following journal rules (see `.claude/rules/journals.md` and `.claude/rules/tagging.md`):

```
# YYYY-MM-DD — [Title]

## Section Name

[tagged raw notes with bullets]

---

**Created by:** <user-name> powered by <model-name> — YYYY-MM-DD
```

Determine the correct file path per journal rules (`journal/YYYY-MM-DD-[title].md` or folder if recurring).

### Step 3 — Preview and edit in editor

Write the formatted content to the target file path, then open it in the editor for review:

```bash
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code --wait "$FILEPATH"
else
    ${EDITOR:-micro} "$FILEPATH"
fi
```

**VS Code:** tell the user: "File is open in VS Code — review and adjust if needed, save with Ctrl+S, and let me know when you're done."

**CLI:** command blocks until editor closed → continue automatically.

After the editor closes, the file is saved as-is. Then run `/log-changes`.

If this is a recurring journal with an INDEX.md → check tier limits per `.claude/rules/compression.md` and suggest `/compress-index` if any threshold is reached.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-05-10 (VS Code/CLI detection: opens VS Code tab when TERM_PROGRAM=vscode, otherwise terminal editor)
