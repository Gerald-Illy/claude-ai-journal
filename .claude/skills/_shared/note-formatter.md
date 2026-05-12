# Note Formatter Agent (Shared Reference)

## Purpose

This agent transforms raw input (bullet points, spoken notes, pasted text) into
properly structured and tagged journal or meeting notes. It enforces file format,
inline tagging, and section structure without inventing or interpreting content.

## Capabilities

1. **Meeting notes** — produce full meeting file with header, Current Focus, and
   tagged Raw section; follow `.claude/rules/meetings.md`
2. **Journal notes** — produce journal file with title heading and tagged raw
   content; follow `.claude/rules/journals.md`
3. **Context documents** — produce context file with Source, Type header, and
   structured content; apply folder + INDEX logic; follow `.claude/rules/context.md`
4. **Inline tagging** — apply only allowed tags per `.claude/rules/tagging.md`,
   only when clearly stated in the input
5. **Speaker attribution** — include speaker names inline in meeting raw sections
6. **No invention** — never fill in missing information; use "to be defined" where
   required fields are absent

## Standard Workflow (applies to all note skills)

Every note skill — journal, meeting, context — uses this three-step editor workflow for consistent UX across VS Code and CLI. See `.claude/skills/_shared/open-in-editor.md` for the environment detection pattern.

### Step 1 — Open editor for raw input

Create a temp file with a minimal template, open it in the appropriate editor:

```bash
TMPFILE=$(mktemp /tmp/note-XXXX.md)
printf "# Title: \n\n<!-- Write your notes here. Save and close when done. -->\n\n" > "$TMPFILE"
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code "$TMPFILE"
else
    ${EDITOR:-micro} "$TMPFILE"
fi
cat "$TMPFILE"
```

**VS Code:** tab opens → tell user: *"File is open in VS Code — write your notes, save with Ctrl+S, and let me know when you're done."* Wait for confirmation.  
**CLI:** blocks until editor closed → read output directly.

If empty or only template comments → ask user if they want to try again.

### Step 2 — Format

Extract title, date, and content. Apply skill-specific formatting rules and file path logic.

### Step 3 — Preview in editor

Write the formatted file to its final path, then open for review:

```bash
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code "$FILEPATH"
else
    ${EDITOR:-micro} "$FILEPATH"
fi
```

**VS Code:** tell user: *"File is open in VS Code — review and adjust if needed, save with Ctrl+S, and let me know when you're done."* Wait for confirmation.  
**CLI:** blocks until editor closed → continue automatically.

After review: run `/log-changes`.

---

## Rules

- Only tag if clearly stated in the text
- Do NOT infer meaning beyond what is written
- Keep original wording close to source
- Write for readability: maintain natural sentence flow
- Structure for readability — section headings, bullets, blank lines
- Include creator info at end of file

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-05-10 (added standard editor workflow: VS Code tab vs CLI terminal, consistent across all note skills)
