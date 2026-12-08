# Accessibility audit — original generated gallery

**Scope:** audit only; no source/theme remediation performed.  
**Browser evidence:** GitHub Actions run 48110072816, artifact ID 16188639122. The later Revision 2 run also rechecked the updated keyboard-navigation harness.  
**Fixture:** four-image synthetic gallery using the historical upstream gallery.xml element structure and the original, unmodified XSLT.  
**Browser toolchain:** Playwright 1.65.2, axe-core 4.14.1, Chromium headless on Ubuntu 24.04.

## Test results

### Accessibility automation and semantics

| Criterion | Result | Evidence |
|---|---|---|
| Document title | PASS | Non-empty title rendered: “Baseline Gallery — album” |
| Heading hierarchy | PASS, limited | One H1 (“Album”); no additional headings in the tested index |
| Document language | FAIL | html root has no lang attribute |
| Main landmark | FAIL / absent | No main or role=main |
| Navigation landmark | FAIL / absent | No nav or role=navigation |
| Header/footer landmarks | Absent | No header/banner or footer/contentinfo landmark |
| Image alt attribute | PASS, attribute-only | 4/4 images have an alt attribute |
| Useful image alternative text | FAIL | 0/4 alt values are non-empty |
| Accessible thumbnail links | FAIL | 4 image links have no discernible accessible name |
| Collection link name | PASS | “Album” is a discernible link name |
| axe index audit | FAIL | html-has-lang (serious) and link-name (serious, 4 nodes) |
| axe image-detail audit | FAIL | html-has-lang and color-contrast (serious, 2 navigation links) |
| axe incomplete checks | 0 | No incomplete rules were reported by this run |

The empty alt values are consistent with the historical sample XML at upstream gh-pages/gallery.xml: its description element is a sibling of full, while the XSLT obtains thumbnail alt text from full/description. The source therefore emits alt="" for the tested exporter-shaped metadata, even when a separate description field exists. An alt attribute alone does not satisfy the requirement for a meaningful text alternative.

### Keyboard interaction

| Criterion | Result | Evidence |
|---|---|---|
| Tab traversal | PASS | All 5 links in the test index were reached |
| Visible focus | PASS | Chromium user-agent outline observed (auto, 1px) on focused links |
| Shift+Tab | PASS | Reverse traversal moved from the final link to the prior link |
| Keyboard trap | Not observed | Repeated Tab traversal reached every link |
| Enter activation | Rechecked | The initial browser report did not observe the route change because the navigation wait was registered after activation; the corrected harness registers the navigation wait before pressing Enter. Use the latest run's artifact for the final result. |
| Previous/next activation | Not fully tested | No manual end-to-end sequence across all image pages in a real host |
| Browser-native back/forward | Not separately tested | Not asserted as passed |

The keyboard tests are automated browser input simulation, not a human manual assistive-technology evaluation.

### Responsive layout and zoom

The headless browser tested 320, 375, 768, 1024 and 1440 CSS-pixel viewport widths.

| Width | Index horizontal overflow | Image-detail horizontal overflow |
|---:|---|---|
| 320px | No | FAIL |
| 375px | No | FAIL |
| 768px | No | No |
| 1024px | No | No |
| 1440px | No | No |

The detail-page image renders at a fixed 640px width (synthetic SVG intrinsic width is 64px) and causes horizontal overflow at 320px and 375px. The original CSS does not constrain the image to the available viewport.

The 200% and 400% browser-zoom simulations on a 1280px viewport also produced horizontal overflow. At 200% document scroll width was 1420px; at 400% it was 2840px. This is a confirmed reflow/zoom issue in the tested output.

### Screen-reader evaluation

**BLOCKED / not executed.** The Ubuntu headless Chromium runner did not have a human-operated screen reader (NVDA, JAWS, or VoiceOver) connected. axe-core and the DOM accessible-name inspection are automated checks only. No screen-reader compliance claim is made. A manual screen-reader pass remains required before a production accessibility claim.

## Color contrast

The baseline colors were extracted from the generated CSS using the original desktop defaults. Ratios were calculated from sRGB relative luminance using the WCAG formula.

| Text foreground | Background | Ratio | Applicable target | Result |
|---|---|---:|---:|---|
| #000000 | #3e674c body | 3.249:1 | 4.5:1 normal text | FAIL |
| #000000 | #d8ffd3 content | 19.164:1 | 4.5:1 normal text | PASS |
| #000000 | #78ca97 thumbnail list | 10.694:1 | 4.5:1 normal text | PASS |
| #000000 | #a7dccf navigation | 13.781:1 | 4.5:1 normal text | PASS |
| #000000 | #41696d thumbnail card | 3.466:1 | 4.5:1 normal text | FAIL |
| #519e64 link | #a7dccf navigation | 2.145:1 | 3:1 (20px bold large text) | FAIL |
| #519e64 link | #41696d thumbnail card | 1.853:1 | 4.5:1 normal text | FAIL |
| #519e64 link | #78ca97 list | 1.664:1 | 4.5:1 normal text | FAIL |

The actual generated image-detail browser audit independently reported 2.14:1 for the “Album” and “Next” navigation links. WCAG 2.2 SC 1.4.3 requires 4.5:1 for normal text and 3:1 for large text. The 20px bold navigation links still fail the 3:1 large-text threshold. See W3C: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html

### Proposed replacement values (not applied)

The current single urlColor value cannot provide adequate contrast for both the pale navigation background and dark thumbnail cards. Later CSS modernization should define separate semantic text tokens and retain the existing background palette only if contrast tests pass.

| Context | Proposed foreground | Existing background | Calculated ratio |
|---|---|---|---:|
| Body text | #ffffff | #3e674c | 6.463:1 |
| Content text | #000000 | #d8ffd3 | 19.164:1 |
| Thumbnail-list text | #173b27 | #78ca97 | 6.323:1 |
| Navigation links | #164a36 | #a7dccf | 6.668:1 |
| Thumbnail-card links | #ffffff | #41696d | 6.058:1 |

These are proposed tokens for the Phase 5 CSS work and Phase 4 semantic/link treatment; they are not changes to the frozen original theme.

## Remediation mapping

- **Phase 4 — HTML5 and accessibility:** add an explicit document language, semantic main/navigation landmarks, meaningful thumbnail alternative text and link names, consistent accessible captions, and accessible empty-state content. Keep image descriptions sourced from the actual exporter XML path.
- **Phase 5 — CSS and responsive design:** use fluid max-width image sizing, responsive gallery layout, and separate contrast-safe foreground tokens for body, navigation and thumbnail cards. Verify 200% and 400% zoom and all required viewports.
- **Phase 7 — Navigation, pagination, and gallery features:** verify previous/next behavior and keyboard activation through all gallery page boundaries.
- Manual screen-reader testing must be scheduled in a supported desktop environment; automated axe output does not substitute for it.

## Limitations

- One Chromium version/browser engine was tested; no Firefox, Safari/WebKit or Edge cross-browser run was completed.
- The gallery is synthetic, based on the historical upstream gh-pages XML shape, and does not prove a real digiKam/KIPI exporter session.
- No human screen-reader assessment was performed.
- This audit characterizes the baseline; it does not claim WCAG 2.2 AA conformance.
