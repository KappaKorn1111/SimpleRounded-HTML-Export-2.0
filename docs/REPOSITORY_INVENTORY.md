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

The five imported compatibility-critical blobs were compared directly with upstream `master`; all five Git blob SHAs matched exactly:

| File | Git blob SHA |
|---|---|
| `SimpleRounded/template.xsl` | `af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a` |
| `SimpleRounded/SimpleRounded.desktop` | `f0d29bd62768a085c85c11c43f0243378866d8a2` |
| `SimpleRounded/niftyCorners.css` | `6570f60ee5e61f6fcee78df0dca39840e33a8444` |
| `SimpleRounded/niftycube.js` | `5722ea0584ad3d023235a936899554d2b43e5eed` |
| `LICENSE` | `9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc` |

The baseline import includes the source assets, GPL license, compatibility and benchmark documents, executable test harness, ten checked-in synthetic XML fixtures, and a valid SVG test media asset.

## Inspection boundary

GitHub remote trees, file contents, branch refs, PR metadata, CI logs, and workflow artifacts were inspected. A separate local developer checkout and local uncommitted working tree were not available to inspect.
