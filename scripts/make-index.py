"""Write index.html for the GitHub Pages site: one entry per deck directory that has an index.html.

Usage: python3 make-index.py <site-dir> <base-prefix>
"""

import html
import re
import sys
from pathlib import Path

site = Path(sys.argv[1])
prefix = sys.argv[2].rstrip("/")

decks = []
for d in sorted((p for p in site.iterdir() if p.is_dir() and (p / "index.html").is_file()), reverse=True):
    text = (d / "index.html").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    title = html.unescape(m.group(1)).strip() if m else d.name
    title = re.sub(r"\s*-\s*Slidev\s*$", "", title) or d.name
    decks.append((d.name, title))

items = "\n".join(
    f'  <li><a href="{prefix}/{html.escape(slug)}/">{html.escape(title)}</a>'
    f'<span class="slug">{html.escape(slug)}</span></li>'
    for slug, title in decks
) or "  <li>No decks published yet.</li>"

page = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Presentations · Renato Duarte</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 760px; margin: 60px auto; padding: 0 24px; color: #1A1A1A; }}
  h1 {{ font-size: 34px; font-weight: 500; border-left: 3px solid #7A2A3D; padding-left: 14px; }}
  ul {{ list-style: none; padding: 0; }}
  li {{ margin-bottom: 14px; }}
  a {{ color: #2A5FAC; text-decoration: none; font-size: 18px; }}
  a:hover {{ text-decoration: underline; }}
  .slug {{ display: block; color: #777; font-size: 13px; font-family: ui-monospace, monospace; }}
</style>
</head><body>
<h1>Presentations</h1>
<p>Talks, lectures and teaching decks by Renato Duarte.</p>
<ul>
{items}
</ul>
</body></html>
"""
(site / "index.html").write_text(page, encoding="utf-8")
print(f"index.html: {len(decks)} deck(s)")
