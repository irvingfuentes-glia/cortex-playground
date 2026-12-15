#!/usr/bin/env python3
"""Make every HTML page load the Glia integration script exactly once.

Run from the root of your cortex-playground repo:
    python3 embed_glia.py            # dry run, shows what would change
    python3 embed_glia.py --apply    # writes the changes
"""
import re
import sys
from pathlib import Path

# The one script URL every page should use. Change it if you need the other one.
NEW_SRC = "https://api.beta.glia.com/salemove_integration.js"
TAG = f'<script src="{NEW_SRC}"></script>'

# Matches any existing Glia/SaleMove integration include (any host, any attributes)
EXISTING = re.compile(
    r'<script\b[^>]*\bsrc=["\'][^"\']*salemove_integration\.js[^"\']*["\'][^>]*>\s*</script>[ \t]*',
    re.IGNORECASE,
)

apply = "--apply" in sys.argv

for path in sorted(Path(".").rglob("*.html")):
    if any(part in {"node_modules", ".git"} for part in path.parts):
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    matches = EXISTING.findall(text)

    if matches:
        # Keep ONE include, in the position of the LAST one (the template's spot,
        # right before the sm.getApi code), and drop any earlier duplicates.
        last = list(EXISTING.finditer(text))[-1]
        before = EXISTING.sub("", text[: last.start()])
        new = before + TAG + text[last.end():]
        action = f"replaced {len(matches)} existing include(s) with 1"
    elif "</body>" in text:
        new = text.replace("</body>", f"    {TAG}\n</body>", 1)
        action = "added include before </body>"
    else:
        print(f"SKIP   {path}  (no existing include and no </body>)")
        continue

    if new == text:
        print(f"OK     {path}  (already correct)")
        continue
    print(f"{'WRITE ' if apply else 'WOULD '} {path}  -> {action}")
    if apply:
        path.write_text(new, encoding="utf-8")

if not apply:
    print("\nDry run only. Re-run with --apply to write changes.")

