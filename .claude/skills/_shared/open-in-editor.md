# Shared Helper: Open File in Editor

Use this pattern whenever a skill needs to open a file for user input or review.

## Environment Detection

VS Code sets `TERM_PROGRAM=vscode` in its integrated terminal.

**Two different patterns depending on the step:**

### Input / temp file (Step 1)
```bash
if [ "$TERM_PROGRAM" = "vscode" ]; then
    code "$TMPFILE"
else
    ${EDITOR:-micro} "$TMPFILE"
fi
```
- **VS Code**: opens tab, returns immediately → Claude tells user "File is open in VS Code — let me know when you're done."
- **CLI**: opens terminal editor, blocks until closed → Claude reads content automatically

### Preview / final file (last step)
Same pattern. In VS Code the file is already visible after writing — `code "$FILEPATH"` just brings it to focus.

**Why not `code --wait` in VS Code?**  
`--wait` blocks until the tab is closed, not just saved. Users would need to `Ctrl+W` to continue — unintuitive. The conversational "say ok when done" step is more natural.

## Usage in Skills

Replace every `${EDITOR:-micro} "$FILE"` with the detection block above.

Apply to both input steps (temp file) and preview steps (final file path).

---

**Created by:** <user-name> powered by <model-name> — 2026-05-10
