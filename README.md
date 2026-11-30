# Presentations

Monorepo of Slidev presentation decks by Renato Duarte.

Each subdirectory `<YYYY-MM>-<slug>/` is a complete Slidev project. The `theme/` symlink points to the canonical CNC-Editorial theme (in the Obsidian vault at `~/Desktop/Assets/slidev-themes/cnc-editorial/`).

## Build

```bash
cd <deck-slug>
pnpm install
pnpm dev       # local preview on http://localhost:3030
pnpm build     # static HTML build in dist/
pnpm export    # PDF export
pnpm validate  # check figure manifest
```

## Deploy (GitHub Pages)

Decks are built locally and only the built output is published, to the `gh-pages` branch, as one orphan commit that replaces the previous one (the branch never accumulates history). Deck source does not need to be in this repo to be published. Live at `https://rcfduarte.github.io/presentations/<slug>/`, with an index at `https://rcfduarte.github.io/presentations/`.

```bash
cd <deck-dir>
pnpm exec slidev build --base /presentations/<slug>/ --out dist
~/repos/presentations/scripts/publish-pages.sh <slug> <deck-dir>/dist
```

Build with Slidev 52.19.0 or later: older releases prepend the base to hash routes, so arrow-key navigation lands on `#/presentations/<slug>/2` and shows Slidev's not-found page. The site-root `404.html` (written by `make-index.py`) sends history-style links such as `/<slug>/5` to `/<slug>/#/5`. Before building, set `routerMode: hash` and `preloadImages: false` in the deck's headmatter (in a build copy if the source must stay unchanged). GitHub Pages has no per-deck SPA fallback, so history-mode deep links such as `/<slug>/5` return 404. Slidev's image preloading requests unhashed source paths, which 404 on the built site. Strip speaker notes (HTML comments) and the `info:` block from a build copy before publishing, since both are readable in the built bundle: `python3 scripts/prepare-build-copy.py <copy>/slides.md` does all of this.

`scripts/publish-pages.sh --remove <slug>` takes a deck off the site; `--index-only` regenerates the index page. The script merges the build into the current site tree, re-encodes any video over 50 MB, refuses files over 95 MB or a site over 900 MB, regenerates `index.html` and force-pushes. Pages serves from `gh-pages` at `/`. The old Actions build-and-deploy workflow was removed on 2026-11-30.

## New deck

```bash
cp -r _template/ 2026-05-my-new-talk/
cd 2026-05-my-new-talk
# edit slides.md, add figures to public/figures/, update _manifest.yaml
```

Or invoke via Claude: `claude "Start a research talk on <topic>"`.
