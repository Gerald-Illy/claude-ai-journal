# Compression Rules

## Scope

Applies to **all INDEX.md files** — in `meetings/` and `journal/` recurring folders. Any folder with an INDEX.md that has tiered tables follows these rules.

## INDEX Structure

Each recurring folder includes `INDEX.md` with tiered tables:

```
## Daily View (max 12 entries)
| Date | Infos | Findings & Risks | Decisions | Actions (owner, due date) | Link |
|------|-------|------------------|-----------|--------------------------|------|

## Weekly View (max 8 entries)
| Week | Infos | Findings & Risks | Decisions | Actions (owner, due date) | Link |
|------|-------|------------------|-----------|--------------------------|------|

## Monthly View (max 6 entries)
| Month | Infos | Findings & Risks | Decisions | Actions (owner, due date) | Link |
|-------|-------|------------------|-----------|--------------------------|------|

## Quarterly View (max 6 entries)
| Quarter | Infos | Findings & Risks | Decisions | Actions (owner, due date) | Link |
|---------|-------|------------------|-----------|--------------------------|------|
```

## Compression Triggers

- **Daily → Weekly:** When 12 daily entries reached
- **Weekly → Monthly:** When 8 weekly entries reached
- **Monthly → Quarterly:** When 6 monthly entries reached
- **Quarterly → Archive:** When 6 quarterly entries reached

## Cell Formatting

All table cells use bullet points with `<br>` line breaks (no semicolons):

```
• first item<br>• second item<br>• third item
```

Example row:
```
| 2026-04-20 | • POC status | • [risk] Day 2 Ops not solved<br>• [risk] Storage issue | • [decision] Multi-account mandatory | • Ticket to platform team (Owner, ASAP) | [link](file.md) |
```

## Workflow

1. Show preview of compressed entry
2. Wait for approval before execution
3. Extract: Infos, Findings & Risks, Decisions, Actions (max 3 bullets each), formatted as `• item<br>• item`
4. Preserve key participants and unresolved items
5. Drop: completed items, smalltalk, duplicates

**Tables do NOT overlap:** Each tier stays in its own table.

---

## Proactive Compression Check

After every `/new-meeting` or `/new-journal` that updates or creates an INDEX.md:

1. Count entries in each tier of that INDEX.md
2. If any tier has reached its limit → suggest compression:
   ```
   ⚠️ INDEX.md has [N] daily entries (limit: 12). Run `/compress-index` to roll up oldest entries into Weekly View.
   ```
3. Do NOT auto-compress — always suggest and wait for the user

This check is built into the meeting and journal skills, not a separate step.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-04-24
