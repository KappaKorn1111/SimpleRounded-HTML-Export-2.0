# Frontend dependency audit

## CSS

- `SimpleRounded/niftyCorners.css`: 1,107 bytes, legacy helper selectors for dynamically generated NiftyCorners elements.
- `SimpleRounded/template.xsl`: emits `SimpleRounded/layout.css` during transformation; measured generated size is 1,493 bytes for populated fixtures and 1,490 bytes for the empty fixture.
- Layout uses floats, fixed pixel dimensions, legacy IE width hacks, and fixed image sizing.
- No external CSS framework or runtime package manager is present.

## JavaScript

- `SimpleRounded/niftycube.js`: 9,179 bytes; legacy Nifty Corners Cube implementation.
- Uses global functions/state, DOM insertion, computed-style access, prototype extension, and `window.onload` assignment.
- The XSLT-generated inline script also assigns `window.onload`, creating a handler replacement/ordering risk.
- The source contains `document.open()` in an assignment to `oldonload`; this is a defect candidate requiring browser reproduction before claiming runtime impact.
- Node.js syntax check passes. Browser execution and behavior were not tested.

## Runtime dependencies

The generated gallery expects `layout.css`, `niftyCorners.css`, and `niftycube.js` under `SimpleRounded/`. No network service is needed for ordinary local gallery navigation, but the stylesheet emits an external XHTML Strict doctype reference and the gallery may include a user-provided homepage URL.

No JavaScript or CSS application modernization was performed in Phase 1.
