# Repository inventory — Phase 1 Revision 2

**Assessment date:** 2026-12-08  
**Upstream:** enaut/Kipi-SimpleRounded-HTMLexport  
**Modernization repository:** KappaKorn1111/SimpleRounded-HTML-Export-2.0  
**Working branch:** compatibility-baseline-import

## Upstream master inventory

Upstream master at commit 8a3be940e156e0d5e42a26fa39f03163d18dc00 contains nine tracked files:

| Path | Role |
|---|---|
| README.md | Original installation and theme description |
| LICENSE | GPL license text |
| SimpleRounded/.gitignore | Original theme-local ignore rules |
| SimpleRounded/SimpleRounded.desktop | KIPI theme metadata and ten configuration declarations |
| SimpleRounded/template.xsl | XSLT 1.0 transformation and EXSLT multi-file output |
| SimpleRounded/niftyCorners.css | Legacy NiftyCorners helper styles |
| SimpleRounded/niftycube.js | Legacy dynamic rounded-corner implementation |
| SimpleRounded/preview.png | Theme preview |
| SimpleRounded/previewBig.png | Large theme preview |

Binary previews were inventoried but not subjected to forensic/image-metadata inspection.

## Historical output sample

Upstream gh-pages contains gallery.xml, generated root/collection/image HTML, generated SimpleRounded/layout.css, legacy CSS/JS and image/thumbnail resources. The sample is evidence of historical exporter-shaped XML, not a current real-host integration fixture. The historical XML structure was used to inform synthetic fixtures; synthetic status is explicit.

## Modernization repository and branch integrity

- main remains at commit 2724dd66a8e596d063cf025b910b76a272b4475e.
- modernization-v2 remains at commit fbe02c5979a4876be348da20e3801668c42b8d28 and remains the PR target.
- compatibility-baseline-import is the isolated working branch for Revision 2.
- PR #1 remains open, draft, unmerged, and targets modernization-v2.
- Upstream repository content was not modified.
- The working state was inspected through GitHub remote API metadata, file contents, branch refs, commit history, PR metadata, Actions logs and artifacts. A local developer checkout/uncommitted local tree was not available to inspect.

## Compatibility-critical blobs

The five source blobs were re-fetched from upstream master and their Git blob hashes remained exactly equal to the imported branch:

| File | Git blob SHA |
|---|---|
| SimpleRounded/template.xsl | af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a |
| SimpleRounded/SimpleRounded.desktop | f0d29bd62768a085c85c11c43f0243378866d8a2 |
| SimpleRounded/niftyCorners.css | 6570f60ee5e61f6fcee78df0dca39840e33a8444 |
| SimpleRounded/niftycube.js | 5722ea0584ad3d023235a936899554d2b43e5eed |
| LICENSE | 9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc |

No compatibility-critical original source file was modified.

## Revision 2 additions and updates

New files:
- tests/check_kipi_environment.py — records installed/available digiKam and KIPI packages; explicitly does not claim host integration.
- tests/security_audit.py — controlled parser/EXSLT/URL/injection/overwrite/stress probes.
- tests/prepare_browser_gallery.py — builds isolated synthetic gallery output for headless browser checks.
- tests/browser_accessibility.cjs — Playwright/axe semantic, accessibility, keyboard and responsive inspection.
- docs/EMPTY_GALLERY_REGRESSION.md
- docs/KIPI_INTEGRATION_STATUS.md
- docs/ACCESSIBILITY_AUDIT.md
- docs/MODERNIZATION_ROADMAP.md

Updated:
- .github/workflows/validate.yml — pinned browser tooling, accessibility checks, Trivy filesystem and rootfs scans, JSON/screenshot artifact upload.
- scripts/validate.sh — run the controlled security suite.
- tests/run_baseline.py — explicit empty-gallery XFAIL classification and output-contract report fields.
- docs/SECURITY_AUDIT.md
- docs/PHASE_1_RECONCILIATION.md
- docs/XSLT_ARCHITECTURE_AUDIT.md
- docs/KIPI_CONFIGURATION_REFERENCE.md
- docs/FRONTEND_DEPENDENCY_AUDIT.md
- docs/GALLERY_OUTPUT_SPECIFICATION.md
- docs/COMPATIBILITY_ASSESSMENT.md
- docs/PERFORMANCE_BASELINE.md
- docs/IMPROVEMENT_METRICS.md
- docs/QA_TEST_STRATEGY.md
- docs/ROADMAP_RECOVERY.md

Existing Phase 1 documents were updated in place, not duplicated.

## Scope boundary

The original XSLT, KIPI metadata, legacy CSS/JavaScript and GPL license remain frozen compatibility references. Changes in Revision 2 are limited to validation, test harness, CI and audit documentation. The five compatibility-critical hashes are the source preservation check.
