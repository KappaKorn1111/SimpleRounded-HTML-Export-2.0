# Repository inventory

**Assessment date:** 2026-12-08  
**Upstream:** `enaut/Kipi-SimpleRounded-HTMLexport`  
**Modernization repository:** `KappaKorn1111/SimpleRounded-HTML-Export-2.0`

## Upstream master inventory

The upstream `master` tree at commit `8a3be940e156e0d5e42a26fa39f03163d18dc00d` contains nine tracked files:

| Path | Role |
|---|---|
| `README.md` | Original installation and theme description |
| `LICENSE` | GPL license text |
| `SimpleRounded/.gitignore` | Original theme-local ignore rules |
| `SimpleRounded/SimpleRounded.desktop` | KIPI theme metadata and ten configuration declarations |
| `SimpleRounded/template.xsl` | XSLT 1.0 transformation and EXSLT multi-file output |
| `SimpleRounded/niftyCorners.css` | Legacy NiftyCorners helper styles |
| `SimpleRounded/niftycube.js` | Legacy dynamic rounded-corner implementation |
| `SimpleRounded/preview.png` | Theme preview |
| `SimpleRounded/previewBig.png` | Large theme preview |

The binary preview assets were inventoried but not visually or internally analyzed during this revision.

## Historical output sample

The upstream `gh-pages` branch contains a generated sample gallery with `gallery.xml`, root and collection HTML, image pages, generated `SimpleRounded/layout.css`, legacy assets, and image/thumbnail files. It is historical output evidence, not a captured current-host integration fixture.

## Modernization branch state

- Default branch `main` remains unchanged.
- `modernization-v2` remains the target development branch and PR base.
- `compatibility-baseline-import` contains the frozen source import and Phase 1 revision work.
- Draft PR #1 targets `modernization-v2`; it has not been merged.
- Upstream repository history and branches were not modified.

The imported source files retain their original content. The baseline import includes the source assets, GPL license, compatibility and benchmark documents, executable test harness, and synthetic fixture seed.

## Inspection boundary

GitHub remote trees, file contents, branch refs, PR metadata, CI logs, and workflow artifacts were inspected. A separate local developer checkout and local uncommitted working tree were not available to inspect.
