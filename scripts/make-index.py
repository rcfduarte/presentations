"""Write index.html and 404.html for the GitHub Pages site.

index.html lists every deck directory that has an index.html. 404.html is served by GitHub Pages for
any missing path; it sends history-style links (/<prefix>/<slug>/<route>) to the hash route the decks
use (/<prefix>/<slug>/#/<route>), so old bookmarks and embeds keep working.

Usage: python3 make-index.py <site-dir> <base-prefix>
"""

import html
import json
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

slugs = json.dumps([slug for slug, _ in decks])
redirect = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<title>Presentations · Renato Duarte</title>
<script>
(function () {{
  var prefix = {json.dumps(prefix)}, slugs = {slugs};
  var rest = location.pathname.slice(prefix.length).replace(/^\\/+/, "");
  var m = rest.match(/^([a-z0-9-]+)\\/(.+?)\\/?$/);
  if (m && slugs.indexOf(m[1]) >= 0 && m[2] !== "index.html") {{
    location.replace(prefix + "/" + m[1] + "/" + location.search + "#/" + m[2]);
  }}
}})();
</script>
<style>body {{ font-family: system-ui, sans-serif; max-width: 640px; margin: 80px auto; padding: 0 24px; color: #1A1A1A; }} a {{ color: #2A5FAC; }}</style>
</head><body>
<h1>Page not found</h1>
<p>See the <a href="{prefix}/">list of presentations</a>.</p>
</body></html>
"""
(site / "404.html").write_text(redirect, encoding="utf-8")
print("404.html: redirects history-style links for", len(decks), "deck(s)")
