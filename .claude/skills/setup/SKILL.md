---
description: First-run onboarding wizard for Claude Journal. Use when user says "/setup", "set up", "configure", "get started", or "initialize".
---

# Setup Wizard

## Purpose

Welcome new users to Claude Journal and walk them through initial configuration. Handles identity, brand customization, integrations, and folder structure in a guided, conversational flow.

**Idempotent:** Safe to run multiple times. Detects already-configured state and offers to reconfigure.

---

## First-Run Detection

Check if setup has already been completed:

```bash
grep -q '<your-name>' .claude/config.md 2>/dev/null
```

- **Exit code 0** (placeholder found) → first run, proceed with full wizard
- **Exit code 1** (no placeholder) → already configured. Read current values from `.claude/config.md` and show:
  ```
  Your journal is already configured:
    Name:  [current name]
    Email: [current email]
  
  What would you like to change?
  ```
  Offer individual options: change name/email, customize brand, set up integrations, or re-run full wizard.

---

## Workflow

### Step 0 — Repository Setup

Detect how the user got here and guide them to their own repo:

```bash
# Check if git repo exists at all
git rev-parse --is-inside-work-tree 2>/dev/null
```

**Case A — No git repo** (downloaded as ZIP):
```bash
git init
git add -A
git commit -m "Initial commit from claude-ai-journal template"
```
Show: `Initialized your own git repository.`

**Case B — Cloned from template repo** (origin points to `claude-ai-journal`):
```bash
git remote get-url origin 2>/dev/null
```
If the origin URL contains `claude-ai-journal`, the user is still inside the template repo. Show:

```
You cloned the template repo directly. To keep your journal
private and separate from the template, you have two options:

  1. Create your own repo (recommended)
     → Removes origin, optionally creates a new GitHub repo
     → Your content stays private, you own the repo

  2. Keep as-is
     → You stay connected to the template remote
     → You can pull engine updates, but pushing requires fork rights
```

Ask via `AskUserQuestion`: **"Create your own repo or keep as-is?"**

**If "Create your own repo":**
1. Ask: "What should your repo be called?" (suggest: `journal`)
2. Ask: "Private GitHub repo? (yes/no/skip — skip means just local for now)"
3. Rename the current remote:
   ```bash
   git remote rename origin template
   ```
   Show: `Template remote kept as 'template' — you can pull engine updates later with: git pull template main`
4. If user wants a GitHub repo:
   ```bash
   gh repo create [name] --private --source=. --remote=origin --push
   ```
   If `gh` is not installed, show manual instructions:
   ```
   Create a private repo on GitHub, then run:
     git remote add origin https://github.com/[you]/[name].git
     git push -u origin main
   ```

**If "Keep as-is":**
Skip — proceed to Step 1. User stays connected to template remote.

**Case C — Already own repo** (origin points somewhere else, or no `claude-ai-journal` in URL):
Skip — proceed to Step 1. User already has their own setup.

---

### Step 1 — Welcome

Display this welcome message:

```
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     ░█▀▀░█░░░█▀█░█░█░█▀▄░█▀▀                               ║
║     ░█░░░█░░░█▀█░█░█░█░█░█▀▀                               ║
║     ░▀▀▀░▀▀▀░▀░▀░▀▀▀░▀▀░░▀▀▀                               ║
║              ╒╤══════════╤╕                                  ║
║              ││ JOURNAL  ││                                  ║
║              ╘╧══════════╧╛                                  ║
║                                                              ║
║     AI-powered project journal with zero-friction            ║
║     note-taking, smart tagging, and workspace tools.         ║
║                                                              ║
║     Let's get you set up. This takes about 2 minutes.        ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

Then explain:

> **What is this?** A markdown-based project journal powered by Claude. You capture meetings, journal notes, and context documents — Claude handles formatting, tagging, and organization.
>
> **What we'll set up now:**
> 1. Your identity (name and email)
> 2. Brand theme (optional — defaults work great)
> 3. Integrations (optional — Atlassian, catalog tools)
> 4. Folder structure

---

### Step 2 — Identity (required)

Ask the user using `AskUserQuestion`:
1. "What's your name?" → store as `USER_NAME`
2. "What's your email?" → store as `USER_EMAIL`

Auto-detect `MODEL_NAME` from the current Claude session. Format as lowercase with hyphens for the attribution string (e.g., "claude - opus 4").

**Preview before applying:**

```
Identity configuration:

  Name:  Jane Smith
  Email: jane.smith@example.com
  Model: claude - opus 4

This will update:
  - .claude/config.md (identity section)
  - Footer attributions across all engine files

Proceed?
```

**On approval — apply changes:**

1. **In `.claude/config.md`:**
   - Replace `<your-name>` with `USER_NAME`
   - Replace `<your-email>` with `USER_EMAIL`

2. **In all files with footer attributions** (see Placeholder Inventory below):
   - Replace `<user-name>` with `USER_NAME`
   - Replace `<model-name>` with `MODEL_NAME`
   - **ONLY on lines outside code fences** (see Code-Fence Safety below)

---

### Step 3 — Brand Customization (optional)

Read `.claude/brand.md` and show the current defaults:

```
Brand theme (used for /slides and /work presentations):

  Background:     Navy #14191F (dark mode)
  Primary accent:  Blue #1496FF
  Success green:   #73BE28
  Font:           DM Sans / DM Mono

These defaults look great for most users.
```

Ask: **Keep defaults or customize?**

- **Keep** → skip to Step 4
- **Customize** → walk through each section (colors, fonts, accents), preview each change, confirm before writing

Most users will keep defaults. This step should feel skippable, not obligatory.

---

### Step 4 — Integrations (optional)

```
Optional integrations:

  1. Atlassian (Jira/Confluence) — for /atlassian and /publish skills
  2. Software Catalog — for /juno-catalog skill
  3. Skip all (recommended — set up later when needed)
```

- **Skip (default)** → move to Step 5
- **Atlassian** → check if Atlassian CLI is in PATH, guide auth setup, mention keyring token storage for `/publish`
- **Software Catalog** → ask for catalog API base URL, replace `<your-catalog-api-url>` in `.claude/config.md`

---

### Step 5 — Folder Structure

Check which folders exist and create missing ones:

```bash
for dir in journal meetings context workspace; do
  [ -d "$dir" ] || { mkdir -p "$dir"; touch "$dir/.gitkeep"; }
done
```

Show result:

```
Folder structure:
  journal/    ✓ exists (or: created)
  meetings/   ✓ exists (or: created)
  context/    ✓ exists (or: created)
  workspace/  ✓ exists (or: created)
```

---

### Step 6 — Summary & Next Steps

```
╔══════════════════════════════════════════════════════════════╗
║  Setup complete!                                             ║
╚══════════════════════════════════════════════════════════════╝

  Identity:     Jane Smith (jane.smith@example.com)
  Brand:        Default dark theme
  Integrations: None (set up later with /setup)
  Folders:      All present

Getting started:

  /new-journal     — capture a quick note or thought
  /new-meeting     — record meeting notes
  /new-context     — save an external document
  /work [name]     — start a workspace artifact (deck, brief, register)

  Try: "neue notiz" or "new journal" to create your first entry.
```

Then run `/log-changes` to record the setup in CHANGELOG.md.

---

## Placeholder Inventory

Files containing `<user-name>` / `<model-name>` in footer attributions:

```
CLAUDE.md
.claude/config.md
.claude/brand.md
.claude/rules/collaboration.md
.claude/rules/compression.md
.claude/rules/context.md
.claude/rules/journals.md
.claude/rules/meetings.md
.claude/rules/privacy.md
.claude/rules/slides.md
.claude/rules/tagging.md
.claude/rules/workspace.md
.claude/skills/atlassian/SKILL.md
.claude/skills/claude-setup/SKILL.md
.claude/skills/compress-index/SKILL.md
.claude/skills/journal-with-context/SKILL.md
.claude/skills/juno-catalog/SKILL.md
.claude/skills/log-changes/SKILL.md
.claude/skills/new-context/SKILL.md
.claude/skills/new-journal/SKILL.md
.claude/skills/new-meeting/SKILL.md
.claude/skills/publish/SKILL.md
.claude/skills/setup/SKILL.md
.claude/skills/slides/SKILL.md
.claude/skills/slides/slide-content.md
.claude/skills/work/SKILL.md
.claude/skills/_shared/note-formatter.md
.claude/skills/_shared/open-in-editor.md
```

---

## Code-Fence Safety

Some files contain `<user-name>` or `<model-name>` inside code-fenced blocks (``` ... ```). These are **format templates** showing what future entries should look like — they must NOT be replaced.

**Known cases:**
- `CHANGELOG.md` line 8: `**Changed by:** <user-name>` inside format template
- `.claude/skills/log-changes/SKILL.md` lines 44-50: entry format template

**Rule:** When replacing placeholders, read each file and **skip any occurrence that falls inside a code-fenced block**. Track fence state: toggle on each line starting with ``` .

Only replace `<user-name>` and `<model-name>` on lines that are **outside** code fences.

---

## Constraints

- **NEVER** proceed without explicit user approval at each step
- **NEVER** overwrite user content (journals, meetings, context, workspace files)
- **ALWAYS** preview changes before applying
- **ALWAYS** respect code-fence boundaries when replacing placeholders
- **ALWAYS** run `/log-changes` after completing setup
- **Idempotent** — running twice produces the same result; no data loss

---

**Created by:** <user-name> powered by <model-name>
