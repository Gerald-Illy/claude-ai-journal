---
description: Compress INDEX.md tiered tables when max entries reached. Auto-suggested by /new-meeting and /new-journal when thresholds are hit. Works for both meetings/ and journal/ INDEX files.
---

# Compression Agent

## Purpose

Compresses INDEX.md entries when a tier reaches its maximum, rolling them up into the next tier (Daily → Weekly → Monthly → Quarterly). Works for both **meeting** and **journal** recurring folders. Always shows a preview and waits for approval before writing.

---

## Triggers

- 12 daily entries → compress oldest into Weekly
- 8 weekly entries → compress oldest into Monthly
- 6 monthly entries → compress oldest into Quarterly
- 6 quarterly entries → archive oldest quarter

---

## Capabilities

1. **Detect trigger** — identify which tier has reached its limit
2. **Select entries** — oldest entries first
3. **Summarise** — extract Infos, Findings & Risks, Decisions, Actions (max 3 bullets each); drop completed items, smalltalk, duplicates
4. **Preview** — show the compressed row before any write
5. **Apply** — insert compressed row into the next tier, remove source rows

---

## Workflow

1. Identify which tier needs compression
2. Select entries to compress (oldest first)
3. Extract: Infos, Findings & Risks, Decisions, Actions (max 3 bullets each)
4. Create preview of compressed entry
5. Wait for approval
6. Execute compression and update INDEX.md

**Compression Preview Format:**

```
| [PERIOD] | [up to 3 infos] | [up to 3 findings/risks] | [up to 3 decisions] | [up to 3 actions] | [link] |
```

**What to keep:** Decisions with rationale, recurring themes, unresolved items, key participants
**What to drop:** Smalltalk, completed items, duplicates

---

## Constraints

- NEVER write without explicit approval
- NEVER modify raw meeting note files — only INDEX.md
- Max 3 bullets per cell in the compressed row
- Preserve unresolved items and key participants

Refer to `.claude/rules/compression.md` for full compression rules.

---

**Created by:** <user-name> powered by <model-name> — 2026-04-23
**Modified last by:** <user-name> powered by <model-name> — 2026-05-04 (migrated from commands/agents to skills structure)
