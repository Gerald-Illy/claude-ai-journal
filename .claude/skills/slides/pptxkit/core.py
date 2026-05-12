"""pptxkit.core — Markdown parsing for PPTX slide generation.

Parses the same markdown slide format as slidekit (HTML builder),
producing Python data structures that template renderers consume.
"""

import re


# ── Role colors (PPTX RGBColor values, matching slidekit/core.py) ────────────

ROLE_COLORS = {
    "product":      (0x00, 0xB4, 0xBF),   # teal
    "engineering":  (0x00, 0x8C, 0xDB),   # blue
    "architecture": (0x61, 0x2C, 0x85),   # purple
    "management":   (0x14, 0xA8, 0x73),   # green
    "lead":         (0xF5, 0xA6, 0x23),   # gold
    "support":      (0xF5, 0x7C, 0x00),   # orange
    "customer":     (0xDB, 0x2E, 0x78),   # pink
    "compliance":   (0x14, 0xA8, 0x73),   # green
    "partner":      (0xF5, 0x7C, 0x00),   # orange
    "sales":        (0x14, 0xA8, 0x73),   # green
    "legal":        (0x14, 0xA8, 0x73),   # green
}
DEFAULT_ROLE_COLOR = (0x6B, 0x72, 0x80)   # slate gray


# ── Frontmatter ──────────────────────────────────────────────────────────────

def parse_frontmatter(text):
    """Parse YAML-like frontmatter. Returns (meta_dict, body_str)."""
    if not text.startswith("---"):
        return {}, text
    end = text.index("---", 3)
    raw = text[3:end].strip()
    body = text[end + 3:].strip()
    meta = {}
    for line in raw.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
    return meta, body


# ── Comment stripping ────────────────────────────────────────────────────────

def strip_comments(body):
    """Remove HTML comments (<!-- ... -->) from body text."""
    return re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).strip()


# ── Clean markdown inline formatting ─────────────────────────────────────────

def clean_markdown(text):
    """Strip markdown bold/italic/code markers for plain-text PPTX output."""
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`(.+?)`", r"\1", text)
    return text.strip()


def extract_bold(text):
    """Extract bold text (**text**) and return (bold_part, rest)."""
    m = re.match(r"\*\*(.+?)\*\*\s*(.*)", text, re.DOTALL)
    if m:
        return m.group(1), m.group(2).strip()
    return None, text


# ── Bullet parsing ───────────────────────────────────────────────────────────

def parse_bullets(body):
    """Extract top-level bullet lines (- ...) from body text."""
    lines = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("- "):
            lines.append(stripped[2:].strip())
    return lines


# ── Section parsing (## Heading + child bullets) ─────────────────────────────

def parse_sections(body):
    """Parse ## headings with child bullets and blockquotes.
    Returns [(heading, quote_or_None, [bullet_lines])].
    """
    sections = []
    current_heading = None
    current_quote = None
    current_bullets = []

    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if current_heading is not None:
                sections.append((current_heading, current_quote, current_bullets))
            current_heading = stripped[3:].strip()
            current_quote = None
            current_bullets = []
        elif stripped.startswith("> ") and current_heading is not None:
            current_quote = stripped[2:].strip()
        elif stripped.startswith("- ") and current_heading is not None:
            current_bullets.append(stripped[2:].strip())
        elif stripped.startswith("### ") and current_heading is not None:
            # Sub-heading treated as a labeled group within a section
            current_bullets.append(("subheading", stripped[4:].strip()))

    if current_heading is not None:
        sections.append((current_heading, current_quote, current_bullets))

    return sections


# ── Table parsing ────────────────────────────────────────────────────────────

def parse_table_block(body):
    """Parse a markdown table. Returns (headers_list, [row_lists]) or (None, None)."""
    lines = [l.strip() for l in body.splitlines()
             if l.strip().startswith("|") and not re.match(r"^\|[-| :]+\|$", l.strip())]
    if len(lines) < 2:
        return None, None
    headers = [c.strip() for c in lines[0].strip("|").split("|")]
    rows = []
    for line in lines[1:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        rows.append(cells)
    return headers, rows


# ── Card-grid parsing ({{card-grid cols=N}} ... {{/card-grid}}) ──────────────

def parse_card_grid(body):
    """Parse {{card-grid cols=N}} block.
    Returns (cols_int, [card_dicts]) where each card has keys:
    name, job, outcome, lead, team (all strings).
    """
    m = re.search(r"\{\{card-grid\s+cols=(\d+)\}\}(.*?)\{\{/card-grid\}\}", body, re.DOTALL)
    if not m:
        return None, []
    cols = int(m.group(1))
    content = m.group(2).strip()

    cards = []
    current_card = None
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("- **"):
            # New card: - **Name**
            name_m = re.match(r"-\s+\*\*(.+?)\*\*", stripped)
            if name_m:
                if current_card:
                    cards.append(current_card)
                current_card = {"name": name_m.group(1), "job": "", "outcome": "",
                                "lead": "", "team": ""}
        elif current_card and ":" in stripped:
            key, _, val = stripped.partition(":")
            key = key.strip().lower()
            if key in current_card:
                current_card[key] = val.strip()

    if current_card:
        cards.append(current_card)
    return cols, cards


# ── Timeline parsing ({{timeline}} ... {{/timeline}}) ────────────────────────

def parse_timeline(body):
    """Parse {{timeline}} block. Returns [(label, date_str)].
    Format: - Label · Date
    """
    m = re.search(r"\{\{timeline\}\}(.*?)\{\{/timeline\}\}", body, re.DOTALL)
    if not m:
        return []
    nodes = []
    for line in m.group(1).strip().splitlines():
        stripped = line.strip()
        if stripped.startswith("- "):
            parts = stripped[2:].split("·", 1)
            label = parts[0].strip()
            date = parts[1].strip() if len(parts) > 1 else ""
            nodes.append((label, date))
    return nodes


# ── Bottomline parsing ({{bottomline}} ... {{/bottomline}}) ──────────────────

def parse_bottomline(body):
    """Parse {{bottomline}} block. Returns the text content or None."""
    m = re.search(r"\{\{bottomline\}\}\s*(.*?)\s*\{\{/bottomline\}\}", body, re.DOTALL)
    if m:
        return m.group(1).strip()
    return None


# ── Milestone sections (## Title · Date + > Goal + ### Groups) ───────────────

def parse_milestone_sections(body):
    """Parse milestone-style sections.
    Returns [(title, goal, [(group_label, [items])])] where items may include
    backtick codes like `16788`.
    """
    # Strip timeline and bottomline blocks first
    cleaned = re.sub(r"\{\{timeline\}\}.*?\{\{/timeline\}\}", "", body, flags=re.DOTALL)
    cleaned = re.sub(r"\{\{bottomline\}\}.*?\{\{/bottomline\}\}", "", cleaned, flags=re.DOTALL)

    sections = []
    current_title = None
    current_goal = None
    current_groups = []
    current_group_label = None
    current_group_items = []

    for line in cleaned.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            # Save previous section
            if current_title is not None:
                if current_group_label is not None:
                    current_groups.append((current_group_label, current_group_items))
                sections.append((current_title, current_goal, current_groups))
            current_title = stripped[3:].strip()
            current_goal = None
            current_groups = []
            current_group_label = None
            current_group_items = []
        elif stripped.startswith("> ") and current_title is not None:
            # Goal line: strip "Goal: " prefix if present
            goal_text = stripped[2:].strip()
            if goal_text.lower().startswith("goal:"):
                goal_text = goal_text[5:].strip()
            current_goal = goal_text
        elif stripped.startswith("### ") and current_title is not None:
            if current_group_label is not None:
                current_groups.append((current_group_label, current_group_items))
            current_group_label = stripped[4:].strip()
            current_group_items = []
        elif stripped.startswith("- ") and current_title is not None:
            # Bullet line — may contain · separators for multiple items
            raw_items = stripped[2:].strip()
            # Split on · (middle dot) to get individual items
            for item in raw_items.split(" · "):
                item = item.strip()
                if item:
                    current_group_items.append(item)

    # Save last section
    if current_title is not None:
        if current_group_label is not None:
            current_groups.append((current_group_label, current_group_items))
        sections.append((current_title, current_goal, current_groups))

    return sections


# ── Orgchart step parsing ({{step N ...}} ... {{/step}}) ─────────────────────

def parse_step_attrs(attr_str):
    """Parse step attributes like: 1 label="MVP TEAM" col=2 layout=flat root="..." """
    attrs = {}
    # Step number
    m = re.match(r"(\d+)", attr_str)
    if m:
        attrs["step"] = int(m.group(1))
        attr_str = attr_str[m.end():]

    # Key=value pairs (quoted or unquoted)
    for m in re.finditer(r'(\w[\w-]*)="([^"]*)"', attr_str):
        attrs[m.group(1)] = m.group(2)
    for m in re.finditer(r'(\w[\w-]*)=(\S+)', attr_str):
        key = m.group(1)
        if key not in attrs:  # Don't overwrite quoted values
            attrs[key] = m.group(2)

    return attrs


def parse_steps(body):
    """Parse all {{step N ...}} blocks.
    Returns [{"attrs": dict, "content": str}] sorted by step number.
    """
    steps = []
    for m in re.finditer(r"\{\{step\s+(.*?)\}\}(.*?)\{\{/step\}\}", body, re.DOTALL):
        attrs = parse_step_attrs(m.group(1))
        content = m.group(2).strip()
        steps.append({"attrs": attrs, "content": content})
    steps.sort(key=lambda s: s["attrs"].get("step", 0))
    return steps


def parse_org_people(content):
    """Parse orgchart people from step content.
    Format: - Name [role] / Title :: Name [role] / Title {+N}
    Returns [(section_name, [(name, role_tag, title)])].
    """
    sections = []
    current_section = None
    current_people = []

    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if current_section is not None:
                sections.append((current_section, current_people))
            current_section = stripped[3:].strip()
            current_people = []
        elif stripped.startswith("- ") and current_section is not None:
            # Split on :: for multiple people per line
            raw = stripped[2:].strip()
            # Remove {extra} and {+N} markers
            raw = re.sub(r"\{[^}]*\}", "", raw).strip()
            for person_str in raw.split("::"):
                person_str = person_str.strip()
                if not person_str:
                    continue
                # Extract role tag [role]
                role_m = re.search(r"\[(\w+)\]", person_str)
                role_tag = role_m.group(1).lower() if role_m else ""
                # Remove all [...] tags
                cleaned = re.sub(r"\[\w+\]", "", person_str).strip()
                # Split name / title
                if "/" in cleaned:
                    name, _, title = cleaned.partition("/")
                    name = name.strip()
                    title = title.strip()
                else:
                    name = cleaned
                    title = ""
                if name:
                    current_people.append((name, role_tag, title))

    if current_section is not None:
        sections.append((current_section, current_people))

    return sections


def parse_org_table(content):
    """Parse a markdown table from inside a step block.
    Returns (headers, rows) or (None, None).
    """
    table_lines = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("|"):
            table_lines.append(stripped)
    if not table_lines:
        return None, None
    return parse_table_block("\n".join(table_lines))


# ── Title-slide chip parsing ─────────────────────────────────────────────────

def parse_title_chips(body):
    """Parse chip lines from title slide: - [Text inside brackets]
    Returns list of chip text strings.
    """
    chips = []
    for line in body.splitlines():
        stripped = line.strip()
        m = re.match(r"-\s+\[(.+)\]$", stripped)
        if m:
            chips.append(m.group(1))
    return chips


# ── Gaps table parsing ───────────────────────────────────────────────────────

def parse_gaps_table(body):
    """Parse gaps-template table.
    Expected columns: Item | Owner | Status | Due
    Returns [(title, description, owner, status, due)].
    Item column may have **Title** — Description format.
    """
    headers, rows = parse_table_block(body)
    if not headers or not rows:
        return []
    gaps = []
    for row in rows:
        item = row[0] if len(row) > 0 else ""
        owner = row[1] if len(row) > 1 else ""
        status = row[2] if len(row) > 2 else ""
        due = row[3] if len(row) > 3 else ""
        # Split item into title and description
        title_m = re.match(r"\*\*(.+?)\*\*\s*[—–-]\s*(.*)", item, re.DOTALL)
        if title_m:
            title = title_m.group(1)
            desc = title_m.group(2).strip()
        else:
            title = clean_markdown(item)
            desc = ""
        # Clean badge markers from status
        status_clean = re.sub(r"[\[\]]", "", status).strip()
        gaps.append((title, desc, owner, status_clean, due))
    return gaps
