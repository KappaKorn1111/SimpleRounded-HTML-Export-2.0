# Accessibility audit — original generated gallery

**Scope:** baseline audit only; no theme/XSLT remediation performed.  
**Final browser evidence:** GitHub Actions run 48116763184, artifact ID 16191928274.  
**Fixture:** four-image synthetic gallery shaped from historical upstream gh-pages/gallery.xml; original unmodified XSLT.  
**Toolchain:** Playwright 1.65.2, axe-core 4.14.1, Chromium headless, Ubuntu 24.04.

## Test results

| Criterion | Result | Evidence |
|---|---|---|
| Document title | PASS | Non-empty title: “Baseline Gallery — album” |
| Heading hierarchy | PASS, limited | One H1 (“Album”); no other headings in the tested index |
| Document language | FAIL | html root lacks lang |
| Main landmark | FAIL / absent | No main or role=main |
| Navigation landmark | FAIL / absent | No nav or role=navigation |
| Header/footer landmarks | Absent | No banner/header or contentinfo/footer landmark |
| Image alt attribute | PASS, attribute-only | 4/4 images have an alt attribute |
| Useful image alternative text | FAIL | 0/4 alt values are non-empty |
| Thumbnail link accessible names | FAIL | 4 image links have empty accessible names |
| Collection link name | PASS | “Album” is an accessible name |
| Index axe audit | FAIL | html-has-lang (serious) + link-name (serious, 4 elements) |
| Detail axe audit | FAIL | html-has-lang (serious) + color-contrast (serious, 2 navigation links) |
| Index axe incomplete checks | 0 | No incomplete rules |
| Detail axe incomplete checks | 1 | bypass (serious): page requires a means to bypass repeated blocks; automated check incomplete |
| Tab traversal | PASS | All 5 links reached |
| Visible focus | PASS | Chromium user-agent outline auto/1px visibly present on focused links |
| Shift+Tab | PASS | Reverse traversal reached the preceding link |
| Enter activation | PASS | Initial focused image link navigated to album/image-001.svg.html |
| Keyboard trap | Not observed | All five links could be traversed |
| Previous/next navigation activation | PASS for tested pair | Enter on Next moved image 1 to image 2; Enter on Previous returned image 2 to image 1 |
| Native back/forward navigation | Not separately tested | Not claimed |
| Screen-reader interaction | BLOCKED / not executed | No human-operated NVDA, JAWS or VoiceOver in headless runner |

The final browser run also verified that all five index links were reachable by Tab, Shift+Tab returned focus to the preceding link, Enter activated the first thumbnail, and Enter activated Next/Previous between the first two image pages. No keyboard trap was observed. These are automated browser-input checks, not a human assistive-technology evaluation.

Playwright exercised pointer hover and focus on the index navigation and detail-page Next link. The detail Next link retained foreground rgb(81,158,100) in hover and focus; focus used Chromium's visible outline auto/1px in rgb(16,16,16). The focus indicator was visible, but the foreground link contrast remained insufficient in those states.

Historical source explains the empty alternatives: in upstream gh-pages/gallery.xml, description is a sibling of full, while the XSLT reads full/description when constructing thumbnail alt. The produced alt value is empty for the tested exporter-shaped structure. An empty alt attribute is not a meaningful text alternative and leaves the linked thumbnail without a discernible name.

## Responsive layout

Chromium tested 320, 375, 768, 1024 and 1440 CSS-pixel viewports.

| Width | Gallery index overflow | Image detail overflow |
|---:|---|---|
| 320px | No | FAIL |
| 375px | No | FAIL |
| 768px | No | No |
| 1024px | No | No |
| 1440px | No | No |

On the tested image detail page, the image is forced to 640px width while the document horizontal scroll width becomes 710px at 320px and 375px. The original CSS does not bound image width by the available viewport.

### Zoom test qualification

The harness applied CSS zoom: 200% and CSS zoom: 400% to the document at a 1280px viewport. This is a CSS zoom/reflow stress simulation, not native desktop browser zoom and not a substitute for full browser zoom conformance testing. The simulation showed horizontal overflow:
- 200% CSS zoom: document scroll width 1420px.
- 400% CSS zoom: document scroll width 2840px.

Native browser page zoom remains unverified. The CSS simulation is retained as a diagnostic signal only.

## Color contrast

Ratios were calculated from generated CSS using sRGB relative luminance and the WCAG contrast formula. The detail-page axe audit independently found 2.14:1 for the 20px bold navigation links; because this qualifies as large text, the 3:1 threshold applies and the current pair fails.

| Foreground | Background | Ratio | Target | Result |
|---|---|---:|---:|---|
| #000000 | #3e674c (body) | 3.249:1 | 4.5:1 | FAIL |
| #000000 | #d8ffd3 (content) | 19.164:1 | 4.5:1 | PASS |
| #000000 | #78ca97 (thumbnail list) | 10.694:1 | 4.5:1 | PASS |
| #000000 | #a7dccf (navigation) | 13.781:1 | 4.5:1 | PASS |
| #000000 | #41696d (thumbnail card) | 3.466:1 | 4.5:1 | FAIL |
| #519e64 | #a7dccf (navigation links) | 2.145:1 | 3:1 large text | FAIL |
| #519e64 | #41696d (thumbnail cards) | 1.853:1 | 4.5:1 | FAIL |
| #519e64 | #78ca97 (thumbnail list) | 1.664:1 | 4.5:1 | FAIL |

WCAG 2.2 SC 1.4.3 requires 4.5:1 normal text and 3:1 large text; applicable non-text UI components also require review against SC 1.4.11:
https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html

### Proposed replacement values — not applied

| Context | Proposed foreground | Existing background | Contrast |
|---|---|---|---:|
| Body text | #ffffff | #3e674c | 6.463:1 |
| Content text | #000000 | #d8ffd3 | 19.164:1 |
| Thumbnail-list text | #173b27 | #78ca97 | 6.323:1 |
| Navigation links | #164a36 | #a7dccf | 6.668:1 |
| Thumbnail-card links | #ffffff | #41696d | 6.058:1 |

These proposed colors are candidate tokens for Phase 5. They are not applied changes and must be checked for all states, hover/focus treatments and relevant non-text controls.

## Remediation assignment

- **Phase 4 — HTML5 and accessibility:** add document language; semantic landmarks; meaningful thumbnail alternative text and link names from the actual input metadata path; accessible empty state; skip/bypass repeated navigation; ensure headings and captions are coherent.
- **Phase 5 — CSS and responsive design:** fluid image sizing; responsive content bounds; separate high-contrast text tokens for body/navigation/cards; verify all required widths and native 200%/400% zoom.
- **Phase 7 — Navigation, pagination, and gallery features:** complete previous/next interaction tests at page boundaries.
- Manual screen-reader tests must be performed in a supported desktop environment. Automated axe/DOM results do not substitute for that evaluation.

## Limitations

- One Chromium engine/version only; Firefox, Safari/WebKit and Edge were not tested.
- No manual screen-reader evaluation was performed.
- No native browser zoom test was performed; only CSS zoom simulation was run.
- The output gallery is synthetic and does not demonstrate a real KIPI exporter session.
- This is a baseline audit, not a WCAG 2.2 AA conformance claim.
