# User Configuration

Customize these values for your setup. Skills read from this file instead of hardcoding values.

---

## Identity

- **Name:** <your-name>
- **Email:** <your-email>

---

## Integrations

### Atlassian (optional — required for `/atlassian` and `/publish`)

- **CLI:** `<your-atlassian-cli>` (must be in PATH and authenticated)

### Software Catalog (optional — required for `/juno-catalog`)

- **Tool:** `<your-catalog-cli>` (e.g. Backstage-based)
- **API base URL:** <your-catalog-api-url>

---

## Notes

- `/publish` stores Atlassian API tokens in the system keyring via `confluencekit` — no `.env` needed
- Skills marked "requires setup" will prompt you to fill in values here before first use
- Brand/design system config lives in `.claude/brand.md`

---

**Created by:** <user-name> powered by <model-name> — 2026-05-12
