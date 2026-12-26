"""Repair confirmed dead reference links in staged HTML, including generated pages."""

import html
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
REPLACEMENTS = json.loads((ROOT / 'source-link-redirects.json').read_text())
HREF = re.compile(r'(<a\b[^>]*?\s+href\s*=\s*)(["\'])(.*?)\2', re.IGNORECASE)


def repair(match):
    opening, quote, href = match.groups()
    replacement = REPLACEMENTS.get(html.unescape(href))
    if replacement is None:
        return match.group()
    return opening + quote + html.escape(replacement, quote=True) + quote


if __name__ == '__main__':
    changed = 0
    for page in Path(sys.argv[1]).rglob('*.html'):
        original = page.read_text()
        updated = HREF.sub(repair, original)
        if updated != original:
            page.write_text(updated)
            changed += 1
    print(f'Repaired external reference links across {changed} staged pages.')
