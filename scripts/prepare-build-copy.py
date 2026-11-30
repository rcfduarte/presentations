"""Prepare a Slidev slides.md in a BUILD COPY for public hosting on GitHub Pages.

Removes the headmatter info: block and every HTML comment outside fenced code (speaker notes and
production comments), and sets routerMode: hash and preloadImages: false. Never run it on the
deck's own source.

Usage: python3 prepare-build-copy.py <copy>/slides.md
"""

import re
import sys

p = sys.argv[1]
lines = open(p, encoding="utf-8").read().split("\n")
assert lines[0].strip() == "---", "slides.md must start with headmatter"
end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
head, skip = [], False
for ln in lines[1:end]:
    if re.match(r"^info:", ln):
        skip = True
        continue
    if skip and (ln.startswith((" ", "\t")) or ln == ""):
        continue
    skip = False
    if not ln.startswith(("routerMode:", "preloadImages:")):
        head.append(ln)
head += ["routerMode: hash", "preloadImages: false"]
body = "\n".join(lines[end + 1 :])
parts = re.split(r"(^\s*```.*?^\s*```[^\n]*$)", body, flags=re.S | re.M)
removed = 0
for i in range(0, len(parts), 2):
    parts[i], k = re.subn(r"<!--.*?-->\n?", "", parts[i], flags=re.S)
    removed += k
body = "".join(parts)
open(p, "w", encoding="utf-8").write("\n".join(["---", *head, "---"]) + "\n" + body)
print(f"{p}: info block dropped, {removed} comments removed, {body.count('<!--')} left")
