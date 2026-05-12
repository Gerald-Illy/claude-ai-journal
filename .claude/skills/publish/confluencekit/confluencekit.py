"""confluencekit.py — Publish markdown artifacts to Confluence pages.

Token is stored in the system keyring. On first run or when the token
expires, the user is guided through setup automatically — no manual
commands needed.
"""

import getpass
import os
import sys
from pathlib import Path

from api import (
    get_page_version,
    publish_page,
    upload_attachment,
)
from converter import autogen_banner, md_to_storage

KEYRING_SERVICE = "confluencekit"
TOKEN_URL = "https://id.atlassian.com/manage-profile/security/api-tokens"


def _get_keyring():
    """Import keyring or return None with a helpful message."""
    try:
        import keyring
        return keyring
    except ImportError:
        print("NOTE: 'keyring' package not installed. Install with: pip install keyring")
        print("      Without it, you'll need to enter your token every time.\n")
        return None


def _resolve_token(email: str) -> str:
    """Resolve API token: keyring -> env var -> interactive prompt."""
    # 1. System keyring
    kr = _get_keyring()
    if kr:
        token = kr.get_password(KEYRING_SERVICE, email)
        if token:
            return token

    # 2. Environment variable
    token = os.environ.get("ATLASSIAN_API_TOKEN")
    if token:
        return token

    # 3. First-time setup — guide the user
    return _interactive_token_setup(email)


def _interactive_token_setup(email: str) -> str:
    """Walk the user through token setup with clear instructions."""
    print()
    print("=" * 60)
    print("  Confluence API Token Setup")
    print("=" * 60)
    print()
    print("  To publish pages, you need an Atlassian API token.")
    print()
    print("  1. Open: " + TOKEN_URL)
    print("  2. Click 'Create API token'")
    print("  3. Name it 'Journal' (or anything you like)")
    print("  4. Copy the token and paste it below")
    print()
    token = getpass.getpass("  Paste your token here: ").strip()

    if not token:
        print("\n  No token entered. Exiting.")
        sys.exit(1)

    # Save to keyring if available
    kr = _get_keyring()
    if kr:
        kr.set_password(KEYRING_SERVICE, email, token)
        print("\n  Token saved to system keyring. You won't need to enter it again.")
    else:
        print("\n  Token accepted (not saved — install 'keyring' to persist).")

    print()
    return token


def _handle_auth_failure(email: str) -> str:
    """Handle 401/403: explain what happened, get a new token."""
    print()
    print("=" * 60)
    print("  Token expired or invalid")
    print("=" * 60)
    print()
    print("  Your API token no longer works. This usually means")
    print("  it expired (tokens expire after 1 year).")
    print()
    print("  1. Open: " + TOKEN_URL)
    print("  2. Revoke the old token (if listed)")
    print("  3. Create a new one")
    print("  4. Paste it below")
    print()
    token = getpass.getpass("  Paste your new token here: ").strip()

    if not token:
        print("\n  No token entered. Exiting.")
        sys.exit(1)

    kr = _get_keyring()
    if kr:
        kr.set_password(KEYRING_SERVICE, email, token)
        print("\n  New token saved to system keyring.")
    else:
        print("\n  New token accepted (not saved — install 'keyring' to persist).")

    print()
    return token


def set_token(email: str) -> None:
    """Manually store or replace an API token in the system keyring."""
    _interactive_token_setup(email)


def publish(
    page_id: str,
    title: str,
    md_file: Path,
    base_url: str,
    email: str,
    html_file: Path | None = None,
    github_repo: str | None = None,
    source_path: str | None = None,
) -> None:
    """Publish a markdown artifact to a Confluence page.

    Args:
        page_id: Confluence page ID (from the page URL).
        title: Page title in Confluence.
        md_file: Path to the source markdown file.
        base_url: Atlassian site URL (e.g. https://mysite.atlassian.net).
        email: Atlassian account email.
        html_file: Optional HTML presentation to upload as attachment.
        github_repo: Optional GitHub repo URL for the auto-generated banner.
        source_path: Optional relative path to source file (for banner link).
    """
    if not md_file.exists():
        print(f"ERROR: Cannot find source file:\n  {md_file}")
        return

    print(f"Reading {md_file.name} ...")
    md = md_file.read_text(encoding="utf-8")

    print(f"\nTarget page : {base_url}/wiki (ID {page_id})")
    print(f"Account     : {email}")

    token = _resolve_token(email)
    auth = {"base_url": base_url, "email": email, "token": token}

    # Step 1: resolve current version (also validates token)
    print("\nLooking up page ...")
    version, current_status = get_page_version(auth, page_id)

    # Auth failed? Get new token and retry
    if version is None:
        # Quick check: is it actually an auth problem?
        from api import api, _headers
        code, _ = api(
            f"{base_url}/wiki/rest/api/content/{page_id}",
            _headers(auth),
        )
        if code in (401, 403):
            token = _handle_auth_failure(email)
            auth["token"] = token
            version, current_status = get_page_version(auth, page_id)

    if version is None:
        print("ERROR: Page not found. Check page_id and credentials.")
        return

    print(f"  Found: status={current_status}, version={version}")
    new_version = version if current_status == "draft" else version + 1

    # Step 2: upload HTML attachment (optional)
    embed_macro = ""
    if html_file and html_file.exists():
        print(
            f"\nUploading {html_file.name} ({html_file.stat().st_size // 1024} KB) ..."
        )
        code, resp = upload_attachment(auth, page_id, html_file)
        att_url = f"{base_url}/wiki/download/attachments/{page_id}/{html_file.name}"
        if code in (200, 201):
            embed_macro = (
                '<ac:structured-macro ac:name="panel" ac:schema-version="1">'
                '<ac:parameter ac:name="title">Presentation</ac:parameter>'
                '<ac:parameter ac:name="borderStyle">solid</ac:parameter>'
                '<ac:parameter ac:name="borderColor">#0073e6</ac:parameter>'
                '<ac:parameter ac:name="titleBGColor">#0073e6</ac:parameter>'
                '<ac:parameter ac:name="titleColor">#ffffff</ac:parameter>'
                "<ac:rich-text-body>"
                f'<p><a href="{att_url}">&#9654; Open slideshow</a> '
                "&nbsp;&nbsp; The interactive HTML presentation opens directly in your browser.</p>"
                "</ac:rich-text-body>"
                "</ac:structured-macro>"
            )
            print(f"  Uploaded OK -> {att_url}")
        else:
            print(f"  Upload failed ({code}) — adding link only")
            embed_macro = f'<p><strong>Presentation:</strong> <a href="{att_url}">Open slideshow</a></p>'
    elif html_file:
        print(f"  {html_file.name} not found — skipping embed")

    # Step 3: build storage body
    banner = ""
    if github_repo and source_path:
        banner = autogen_banner(github_repo, source_path) + "\n"

    storage = banner + embed_macro + "\n" + md_to_storage(md)
    print(f"Storage format: {len(storage)} chars")

    # Step 4: publish
    print(f"\nPublishing version {new_version} ...")
    code, resp = publish_page(auth, page_id, title, storage, new_version)

    if code == 200:
        webui = resp.get("_links", {}).get("webui", "")
        print(f"\nDone! Page live at:")
        print(f"  {base_url}/wiki{webui}")
    elif code in (401, 403):
        # Token worked for lookup but not for write? Try once more
        token = _handle_auth_failure(email)
        auth["token"] = token
        code, resp = publish_page(auth, page_id, title, storage, new_version)
        if code == 200:
            webui = resp.get("_links", {}).get("webui", "")
            print(f"\nDone! Page live at:")
            print(f"  {base_url}/wiki{webui}")
        else:
            _print_error(code, resp)
    else:
        _print_error(code, resp)


def _print_error(code, resp):
    """Print a formatted error message."""
    print(f"\nERROR ({code}):")
    if isinstance(resp, dict):
        import json
        print(json.dumps(resp, indent=2))
    else:
        print(resp)


# CLI entry point
if __name__ == "__main__":
    if "--set-token" in sys.argv:
        email_arg = None
        for i, arg in enumerate(sys.argv):
            if arg == "--email" and i + 1 < len(sys.argv):
                email_arg = sys.argv[i + 1]
        if not email_arg:
            email_arg = input("Email: ")
        set_token(email_arg)
    else:
        print("Usage: python confluencekit.py --set-token --email you@example.com")
        print("       (normally called via update-confluence.py in your artifact folder)")
