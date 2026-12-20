"""README marker-block replacement (<!-- X:START --> ... <!-- X:END -->)."""

import re


def replace_block(text, start_marker, end_marker, new_body):
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker), re.DOTALL
    )
    replacement = f"{start_marker}\n{new_body}\n{end_marker}"
    new_text, n = pattern.subn(replacement, text, count=1)
    if n == 0:
        raise SystemExit(f"markers not found: {start_marker} ... {end_marker}")
    return new_text
