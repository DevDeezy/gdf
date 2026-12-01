#!/usr/bin/env python3
"""Point index.html at script.js?v=<sha256 prefix> so deploys bypass cached JS."""

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script.js"
HTML = ROOT / "index.html"
TOKEN_LEN = 12


def token_for(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:TOKEN_LEN]


def apply(html: str, token: str) -> str:
    updated, count = re.subn(
        r'src="script\.js(?:\?v=[^"]*)?"',
        f'src="script.js?v={token}"',
        html,
        count=1,
    )
    if count != 1:
        sys.exit("cache_bust.py: index.html has no script.js reference to update")
    return updated


def main() -> None:
    token = token_for(SCRIPT)
    original = HTML.read_text(encoding="utf-8")
    updated = apply(original, token)
    if updated != original:
        HTML.write_text(updated, encoding="utf-8")
        print(f"cache-bust updated script.js?v={token}")
    else:
        print(f"cache-bust unchanged script.js?v={token}")


if __name__ == "__main__":
    main()
