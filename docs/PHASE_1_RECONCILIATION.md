# Phase 1 reconciliation — Revision 2

**Assessment date:** 2026-12-08  
**Revision:** 2 of 3  
**Repository:** KappaKorn1111/SimpleRounded-HTML-Export-2.0  
**Upstream reference:** enaut/Kipi-SimpleRounded-HTMLexport  
**Development branch preserved:** modernization-v2  
**Revision branch:** compatibility-baseline-import  
**PR #1:** open, draft, unmerged, target modernization-v2.

## Repository integrity and source preservation

The upstream repository was not modified. The modernization repository is the only writable target. The default branch main and development branch modernization-v2 remain unchanged. Revision work is isolated on compatibility-baseline-import and PR #1 remains unmerged.

Five compatibility-critical blobs were re-fetched and compared with upstream master; all SHA-1 Git blob values match exactly:

| File | Blob SHA |
|---|---|
| SimpleRounded/template.xsl | af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a |
| SimpleRounded/SimpleRounded.desktop | f0d29bd62768a085c85c11c43f0243378866d8a2 |
| SimpleRounded/niftyCorners.css | 6570f60ee5e61f6fcee78df0dca39840e33a8444 |
| SimpleRounded/niftycube.js | 5722ea0584ad3d023235a936899554d2b43e5eed |
| LICENSE | 9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc |

No original application XSLT, desktop metadata, theme CSS, legacy JavaScript, or license file was changed.

## Reconciliation table

| Requirement | Previous result | Revision 2 verification | Remaining work |
|---|---|---|---|
| CI repair | PASS — Bash invocation replaced direct execution | Workflow invokes bash scripts/validate.sh; Revision 2 workflow run 48116763184 completed all 19 steps successfully | Keep workflow and artifact checks operating in later phases |
| XML/XSLT execution | PASS | Original XSLT parsed; 50/50 synthetic transformations succeeded | Actual KIPI-produced XML remains blocked by host availability |
| EXSLT execution | PASS | Independent exsl:document capability probe passed with libexslt 0.8.21 | Retain processor compatibility test |
| KIPI parameter metadata | PASS for file assertions | Ten desktop parameter identifiers/types/defaults and thumbnail range asserted | Real host parameter injection not executed |
| Ten fixture suite | PARTIAL | 10 synthetic fixtures × 5 repetitions; 45/50 output assertions pass, 5 exact XFAIL, 0 unexpected failures | Empty-gallery behavior assigned to Phase 4/7 |
| Empty-gallery behavior | Five failures unclassified | Dedicated regression document and exact XFAIL classifier; index generated; no empty-state text; dangling CollectionsPage2.html; no broken thumbnail refs; no unexpected files | Correct in Phase 4/7, not by changing the baseline |
| Performance baseline | PASS, synthetic | Repeated wall time/RSS, output size and file count measurements; stress cases at 1k/5k bounded; raw per-run samples are retained in the report | Browser rendering and real-host performance in later phase |
| Security verification | NEEDS REVISION | Local general/parameter entity, network entity, relative/absolute EXSLT paths, output overwrite, image filename traversal, URL schemes, metadata injection, read-only and --nowrite controls, bounded stress, Trivy FS/rootfs and npm audit executed | Confirmed app findings are assigned Phase 3/8; runner toolchain CVEs remain environment risks |
| Accessibility | NEEDS REVISION | axe index/detail audits; semantics, link names, alt values, focus/keyboard, hover/focus states, 5 viewport widths and CSS zoom simulation captured | Remediation in Phases 4/5/7; human screen-reader and native zoom remain external/manual |
| KIPI/digiKam integration | BLOCKED / unverified | Runner package inventory executed; no installed legacy host; APT digiKam candidate 8.2.0, outside the KIPI 5.9.0 boundary | Actual integration requires an isolated legacy digiKam 5.9.0 + KIPI host |
| License | PASS | Original LICENSE blob unchanged | Preserve notice in future releases |
| 12-phase roadmap | Incomplete | docs/MODERNIZATION_ROADMAP.md contains exactly the approved 12 phases, explicitly marked faithful reconstruction | No missing phases; original exact wording not claimed |
| 58% improvement target | Not measured | Formula, weights, baseline method and comparison rules documented | Claim only after candidate comparison across all weighted metrics |

## Baseline results and acceptance classification

Revision 2 CI run 48116763184 (run number 151) completed with success across all 19 job steps. Its evidence artifact is 16191928274.

The recorded baseline report states:
- 50/50 transformations completed (100% execution success).
- 45/50 required output assertion runs passed (90%).
- Five empty-gallery outputs were classified XFAIL for the exact missing CollectionsPage2.html link.
- Zero unexpected output assertion failures.
- Independent EXSLT secondary-document probe passed.
- Generated XHTML/CSS parser checks passed.
- Pooled median transform time: 4.965 ms; pooled median peak RSS: 7,618 KiB.
- Bounded stress tests completed: 1,000 images in 0.38740 s / 12,656 KiB; 5,000 images in 7.07622 s / 34,056 KiB.
- Trivy filesystem scan found no application dependency targets; npm audit reported zero browser-test dependency vulnerabilities.
- Trivy Ubuntu 24.04 rootfs scan reported 25,192 OS-package matches across 1,227 packages; toolchain-specific risks are documented separately.
- The KIPI package inventory confirmed no installed legacy digiKam/KIPI host; APT offered digiKam 8.2.0 and KIPI package candidates only.

The test status PASS_WITH_KNOWN_DEFECT means the harness completed and all failures match the single documented original behavior. It is not a claim that the empty-gallery output is correct, and the five XFAILs are not counted as passing assertions.

## Empty-gallery defect

The zero-collection input produces numberOfListPages=0. The original XSLT enters the pagination branch when numberOfListPages != 1 and emits a link to CollectionsPage2.html. The recursive generation condition is false for the zero-page case, so the referenced page is not written. The generated index contains no appropriate empty-state text. The dedicated report verifies that no invalid thumbnail links or unexpected output files are generated.

The original XSLT remains byte-for-byte unchanged. See EMPTY_GALLERY_REGRESSION.md.

## Security findings and mitigations

Eight application-baseline findings are characterized:
- SEC-01 local external general entity expansion (High).
- SEC-02 local external parameter entity / DTD loading (High).
- SEC-03 external network entity retrieval when network access is allowed (High).
- SEC-04 relative EXSLT output path traversal using collection filename (High).
- SEC-05 absolute EXSLT destination controlled by collection filename (High).
- SEC-06 overwrite of an existing generated CSS output (Medium).
- SEC-07 unsafe homepage URL schemes emitted without policy (High).
- SEC-08 image full/@fileName path traversal and emitted untrusted thumbnail reference (High).

Mitigation boundaries:
- xsltproc --nonet blocked the tested loopback network entity request (zero requests), but does not block local file entities.
- --novalid blocked the tested external parameter-entity DTD load but did not block local general entity expansion.
- --nowrite blocked EXSLT secondary writes and preserved a disposable overwrite sentinel, but also prevented required layout.css/image-page writes and failed the transform; it is not a compatible drop-in solution.
- Read-only output directories caused writes to fail.
- The HTML/JavaScript payload remained escaped in image description, collection name and titlebar text contexts; the inline script is static and no injected script/onerror handler was observed.

Trivy filesystem scanning found no application dependency targets/manifests. npm audit reported zero vulnerabilities in the pinned browser test packages. The separate Ubuntu 24.04 rootfs scan reported 25,192 package-level matches across 1,227 OS packages (397 Critical, 4,916 High, 8,943 Medium, 10,936 Low). These are runner OS inventory matches, not 25,192 application vulnerabilities. The report distinguishes scanner matches from Ubuntu release-specific confirmation. Ubuntu's CVE tracker lists CVE-2025-10911 and CVE-2025-7425 as Vulnerable on 24.04; CVE-2025-11731 is marked Needs evaluation. The CI toolchain exposure remains open and documented.

All original XSLT/security findings remain unfixed by design; Phase 1 is an audit, and remediation is assigned to Phases 3 and 8.

## Accessibility findings and coverage

The generated gallery was tested with Chromium, Playwright 1.65.2 and axe-core 4.14.1.

Confirmed baseline issues:
- html root has no lang attribute.
- Main and navigation landmarks are absent; header/footer landmarks are absent.
- Four thumbnail image links have empty accessible names; 4/4 images have alt attributes but 0/4 have useful non-empty text.
- axe index reports html-has-lang and link-name (four nodes).
- axe detail reports html-has-lang and color-contrast (two navigation links).
- axe reports an incomplete serious bypass check on the detail page.
- Detail image page overflows horizontally at 320px and 375px; index page does not overflow at tested widths.
- CSS zoom simulations at 200% and 400% overflow; native desktop browser zoom was not tested.
- Body, thumbnail card and URL foreground combinations fail the relevant WCAG text contrast thresholds; proposed candidate values are recorded but not applied.
- Tab reached all five gallery links; Shift+Tab reversed focus; visible Chromium focus was observed; Enter navigated to image 1; Enter activated Next to image 2 and Previous back to image 1; no keyboard trap was observed.
- Pointer hover/focus color states were captured for index navigation and detail Next link.
- Human screen-reader evaluation was not available; no screen-reader or full WCAG conformance claim is made.

All issues are explicitly mapped to Phases 4, 5 and 7. The accessibility audit distinguishes failures, successful checks and limitations.

## KIPI/digiKam boundary

The CI package inventory found no installed digiKam or KIPI packages. APT offered digiKam 8.2.0 and KIPI package candidates, but not the historical digiKam 5.9.0 host combination. Official digiKam release history identifies 5.9.0 as the last KIPI-capable release and 6.0 as the transition away from KIPI. Therefore actual host theme discovery, parameter injection, exporter XML and end-to-end export remain explicitly blocked. Standalone XSLT/EXSLT execution is the only verified compatibility boundary.

## Roadmap and performance

The roadmap contains exactly twelve approved phases and records objective, scope, expected files, compatibility/security considerations, testing, acceptance and dependencies. Because exact historical prompt wording was not recovered, it is labelled a faithful reconstruction.

The performance baseline keeps transformation success (50/50) separate from output assertion success (45/50). The 58% improvement remains a target; no unsupported improvement claim is made.

## Phase 1 Judge verdict

**PASS — Phase 1 audit is complete and Phase 2 is authorized.**

This verdict means the original source, its known functional defect, security risks, accessibility failures, performance baseline, host integration boundary and remaining limitations are characterized with reproducible evidence. It does not mean the legacy exporter is secure, accessible, defect-free, or proven in a live KIPI host. The application fixes are assigned to the appropriate later modernization phases. No high-severity finding has been represented as fixed.

Phase 2 work must remain on an isolated branch; do not merge PR #1 or overwrite main / modernization-v2.
