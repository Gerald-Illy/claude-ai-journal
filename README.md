# Claude Journal

AI-powered project journal with zero-friction note-taking, smart tagging, and workspace tools — built for [Claude Code](https://docs.anthropic.com/en/docs/claude-code).

> **This is a template repo.** Copy it, run `/setup`, and start capturing.

## Getting Started

1. **Copy this repo** — click "Use this template" on GitHub or download as ZIP
2. **Open with Claude Code** — `cd my-journal && claude`
3. **Run `/setup`** — the wizard handles everything: identity, git init, folders, and optional integrations

That's it. Start with `/new-journal` or `/new-meeting`.

## What You Get

- **Meeting notes** — structured capture with follow-ups, risks, and speaker attribution
- **Journal entries** — quick notes with inline tagging (`[decision]`, `[task]`, `[risk]`, ...)
- **Context documents** — archive external briefs, reports, and presentations
- **Workspace artifacts** — living documents built iteratively from your notes
- **Slide engine** — markdown-to-HTML presentations with dark theme and animations
- **Confluence publishing** — push artifacts to Confluence via REST API
- **Privacy sections** — Public / Confidential / Private separation per file
- **INDEX compression** — automatic rollup (daily → weekly → monthly → quarterly)

## Commands

| Command | Purpose |
|---------|---------|
| `/setup` | First-run onboarding wizard |
| `/new-meeting` | Capture meeting notes |
| `/new-journal` | Capture a journal entry |
| `/journal-with-context` | Journal entry from active conversation |
| `/new-context` | Archive an external document |
| `/work [name]` | Work on a workspace artifact |
| `/slides [name]` | Build HTML presentation from slides |
| `/publish` | Publish to Confluence |
| `/compress-index` | Roll up INDEX.md entries |
| `/log-changes` | Record work in CHANGELOG.md |
| `/claude-setup` | Modify engine configuration |
| `/atlassian` | Query Jira/Confluence via CLI |
| `/juno-catalog` | Query software catalog |

**Keyword triggers** — say "neues meeting", "new journal", or "let's continue on the risk register" and the right skill activates automatically.

## Project Structure

```
my-journal/
├── journal/               ← daily/topic notes
├── meetings/              ← meeting logs
├── context/               ← external documents
├── workspace/             ← developed artifacts (decks, briefs, registers)
├── .claude/
│   ├── config.md          ← your identity and integrations
│   ├── brand.md           ← design tokens (colors, fonts)
│   ├── rules/             ← behavioral rules
│   └── skills/            ← slash command definitions
├── CLAUDE.md              ← engine instructions
└── CHANGELOG.md           ← audit trail
```

## License

MIT
