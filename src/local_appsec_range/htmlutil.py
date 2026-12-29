"""HTML helpers."""

from __future__ import annotations

import html


def escape(value: str) -> str:
    return html.escape(value, quote=True)


def page(title: str, body: str) -> bytes:
    document = f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>{escape(title)}</title></head>
<body>
<p><a href="/">Exercise index</a></p>
{body}
</body>
</html>
"""
    return document.encode("utf-8")
