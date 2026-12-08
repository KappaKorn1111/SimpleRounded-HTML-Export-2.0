# Frontend dependency audit

## CSS

- SimpleRounded/niftyCorners.css: 1,107 bytes; legacy helper selectors for dynamically generated NiftyCorners elements.
- SimpleRounded/template.xsl emits SimpleRounded/layout.css; generated sample sizes are approximately 1.49 KiB.
- Layout uses floats, fixed pixel dimensions, legacy IE width hacks and fixed image sizing.
- No external CSS framework is present.
- Browser checks found detail-page horizontal overflow at 320px and 375px; gallery index pages did not overflow at the five tested viewport widths.

## JavaScript

- SimpleRounded/niftycube.js: 9,179 bytes; legacy Nifty Corners Cube implementation.
- Uses global functions/state, DOM insertion, computed-style access, prototype extension and window.onload assignment.
- The generated inline script also assigns window.onload, creating a possible handler replacement/ordering risk.
- Source contains document.open() in an assignment to oldonload; runtime impact remains unverified.
- Node syntax validation passes. Browser execution is now performed through the Playwright gallery harness; no exhaustive legacy behavior validation is claimed.

## Browser accessibility observations

- Keyboard Tab reached all five gallery index links; Shift+Tab moved to the previous link; Enter activated the focused first image link.
- Visible focus was observed using Chromium's user-agent outline.
- axe found missing document language, empty thumbnail link accessible names and a color-contrast failure on detail navigation.
- The detail image renders at fixed 640px width and overflows at narrow viewports.
- No human screen-reader evaluation or cross-browser test was performed.

## Runtime and build dependencies

The output requires generated layout.css, niftyCorners.css and niftycube.js under SimpleRounded/. Normal gallery navigation is local; a user-provided homepage URL may be external. The stylesheet emits an XHTML Strict doctype reference.

The application repository has no package/dependency manifest. The CI browser test dependencies Playwright 1.65.2 and axe-core 4.14.1 are pinned and npm-audited; operating-system package dependencies require the Trivy root filesystem scan added to CI.

No JavaScript/CSS application modernization occurred in Phase 1.
