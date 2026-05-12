---
description: Publish workspace artifacts to Confluence via REST API. Use when user says "publish to confluence", "update confluence page", or "push to confluence".
---

# Publish

> **⚙️ Requires setup** — store Atlassian API token in system keyring (one-time):
> ```
> python update-confluence.py --set-token
> ```

## Purpose

Publishes workspace artifacts (markdown + HTML) to Confluence pages via the Confluence REST API.

Use when the user wants to:
- Push a workspace artifact to a Confluence page
- Update an existing Confluence page with new content
- Upload and link an HTML presentation to a Confluence page

> **Non-negotiable:** Always run `python update-confluence.py` — never
> hand-edit Confluence content or use the Atlassian CLI (read-only for Confluence).

---

## Build Kit: confluencekit

Reusable Confluence publishing engine at `.claude/skills/publish/confluencekit/`:

| Module | Purpose |
|--------|---------|
| `confluencekit.py` | Main entry point: `publish()` + `set_token()` |
| `converter.py` | Markdown → Confluence storage format (pure functions) |
| `api.py` | REST API helpers: publish, upload, create/delete pages |

**Token resolution order:** system keyring → `ATLASSIAN_API_TOKEN` env var → interactive prompt

**Token management:**
```bash
# Store token (one-time, or when token expires)
python update-confluence.py --set-token

# Or directly via Python
python -c "import keyring; keyring.set_password('confluencekit', 'you@example.com', 'TOKEN')"
```

Get tokens at: https://id.atlassian.com/manage-profile/security/api-tokens

---

## Constraints

| Constraint | Detail |
|-----------|--------|
| HTML macro | **May be blocked** by Confluence org policy — use `panel` macro for links instead |
| Atlassian CLI | Read-only (list/view only) — cannot write pages |
| MCP Atlassian | Blocked by org policy (admin allowlist required) |
| Attachment access | Controlled by Confluence page permissions |

---

## Workflow

1. **Identify artifact** — from user input or current context
2. **Check script** — verify `workspace/[artifact]/update-confluence.py` exists; if not, offer to create it from the template below
3. **Run script:**
   ```bash
   cd "$(git rev-parse --show-toplevel)/workspace/[artifact]"
   python update-confluence.py
   ```
4. **Report** — print the live page URL on success; diagnose errors if any
5. **Log** — run `/log-changes` after a successful publish

---

## Adding Confluence Publishing to a New Artifact

Create `workspace/[artifact]/update-confluence.py` with this template:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path

def _repo_root():
    d = Path(__file__).resolve().parent
    while d != d.parent:
        if (d / "CLAUDE.md").exists():
            return d
        d = d.parent

sys.path.insert(0, str(_repo_root() / ".claude" / "skills" / "publish" / "confluencekit"))
from confluencekit import publish, set_token

EMAIL       = "you@example.com"
PAGE_ID     = "123456"                    # from the Confluence page URL
BASE_URL    = "https://mysite.atlassian.net"
TITLE       = "Page Title"
GITHUB_REPO = "https://github.com/org/repo"
SOURCE_FILE = "workspace/[artifact]/[artifact].md"

if __name__ == "__main__":
    if "--set-token" in sys.argv:
        set_token(EMAIL)
    else:
        publish(
            page_id=PAGE_ID,
            title=TITLE,
            md_file=Path(__file__).parent / "[artifact].md",
            html_file=Path(__file__).parent / "[artifact].html",  # optional
            base_url=BASE_URL,
            email=EMAIL,
            github_repo=GITHUB_REPO,
            source_path=SOURCE_FILE,
        )
```

---

**Created by:** <user-name> powered by <model-name> — 2026-04-27
**Modified last by:** <user-name> powered by <model-name> — 2026-05-12 (created confluencekit; switched from .env to system keyring for token storage)
