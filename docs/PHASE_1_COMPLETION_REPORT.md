# Phase 1 completion report — Revision 2

**Verdict:** PASS  
**Phase:** 1 — Repository audit and engineering assessment  
**Revision:** 2 of 3  
**Repository:** KappaKorn1111/SimpleRounded-HTML-Export-2.0  
**Upstream reference:** enaut/Kipi-SimpleRounded-HTMLexport  
**Working branch:** compatibility-baseline-import  
**Development branch preserved:** modernization-v2  
**Draft PR:** #1, open and unmerged; target modernization-v2  
**Evidence run:** GitHub Actions run 48116763184, artifact 16191928274  
**Completion meaning:** The Phase 1 audit and baseline work is complete. This report does not claim that the original exporter is secure, accessible, defect-free, or verified in a real KIPI host.

## Executive result

Phase 1 is complete because the original implementation has been preserved, its behavior is reproducibly tested, and all confirmed defects, vulnerabilities, accessibility failures, performance observations, compatibility boundaries and environmental limitations are documented with evidence.

The original XSLT is deliberately unchanged. Confirmed vulnerabilities and accessibility defects remain open and are assigned to later modernization phases. The original empty-gallery defect remains an explicitly reported expected failure. Real digiKam/KIPI integration is environment-blocked and is not represented as a successful test.

## Repository and compatibility integrity

Five compatibility-critical source blobs were directly compared with upstream master and retained byte-for-byte:

| File | Upstream Git blob SHA |
|---|---|
| SimpleRounded/template.xsl | af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a |
| SimpleRounded/SimpleRounded.desktop | f0d29bd62768a085c85c11c43f0243378866d8a2 |
| SimpleRounded/niftyCorners.css | 6570f60ee5e61f6fcee78df0dca39840e33a8444 |
| SimpleRounded/niftycube.js | 5722ea0584ad3d023235a936899554d2b43e5eed |
| LICENSE | 9cecc1d4669ee8af2ca727a5d8cde10cd8b2d7cc |

main and modernization-v2 were preserved. Upstream was not modified. PR #1 remains a draft and was not merged.

## Executed baseline

The final Revision 2 workflow run completed all 19 job steps successfully and uploaded the evidence artifact.

| Metric | Result |
|---|---:|
| XSLT transformation runs | 50/50 successful |
| Required output assertion groups | 45/50 passed (90%) |
| Expected failures | 5 — exact empty-gallery dangling page reference |
| Unexpected assertion failures | 0 |
| EXSLT secondary-document probe | Pass |
| Generated XHTML/CSS parser checks | Pass |
| Ten fixture cases | Executed, five repetitions each |
| 1,000-image stress transform | 0.38740 s, 12,656 KiB peak RSS |
| 5,000-image stress transform | 7.07622 s, 34,056 KiB peak RSS |

Pooled baseline metrics and per-fixture measurements are in PERFORMANCE_BASELINE.md and baseline-report.json. Transformation execution success is not conflated with output assertion success.

## Empty-gallery regression

The original zero-collection transformation emits a link to CollectionsPage2.html but does not generate that page. It also lacks an appropriate empty-gallery state. The regression suite reproduces this in all five repetitions and records it as XFAIL. No invalid thumbnail references or unexpected output files are generated for the fixture. Only this exact documented issue is eligible for XFAIL; any different assertion failure remains a hard failure.

Root cause and the phase-assigned correction are documented in EMPTY_GALLERY_REGRESSION.md. No source change was made to make the baseline appear to pass.

## Security audit result

Eight application-baseline findings were reproduced in isolated temporary test roots:

| ID | Finding | Severity |
|---|---|---|
| SEC-01 | Local external general entity expansion (XXE) | High |
| SEC-02 | Local external parameter entity / external DTD loading | High |
| SEC-03 | External network entity retrieval without restrictions | High |
| SEC-04 | Relative EXSLT output path traversal via collection filename | High |
| SEC-05 | XML-controlled absolute EXSLT output destination | High |
| SEC-06 | Existing generated CSS output overwritten | Medium |
| SEC-07 | Unsafe homepage URL schemes emitted without allowlist | High |
| SEC-08 | Image full/@fileName traversal and out-of-root thumbnail reference | High |

Mitigation boundaries were also tested:
- --nonet stopped the tested loopback network entity request, but did not prevent local file entity expansion.
- --novalid blocked the tested external parameter-entity DTD load, but did not block local general entities.
- --nowrite blocked stylesheet secondary writes and preserved an overwrite sentinel, but also blocked required generated CSS/image-page writes and caused the transform to fail. It is not a compatible drop-in fix.
- Read-only output directories blocked writes in the tested runner context.
- Synthetic HTML/JavaScript payloads were escaped in image description, collection-name and titlebar text contexts; the inline JavaScript is static and no injected script or onerror handler was observed.
- 1k/5k resource stress completed under explicit CPU, address-space, output-file-size and wall-clock limits.

Trivy filesystem scanning found no application dependency targets. npm audit reported zero vulnerabilities in the pinned browser test dependencies. Trivy rootfs scanning identified 25,192 package-level OS vulnerability matches across the Ubuntu 24.04 runner's package inventory (397 Critical, 4,916 High, 8,943 Medium, 10,936 Low). These are runner/toolchain findings, not application vulnerability counts. The Ubuntu tracker confirms CVE-2025-10911 and CVE-2025-7425 as Vulnerable for Ubuntu 24.04 libxslt; CVE-2025-11731 is marked Needs evaluation. These environment risks remain open and documented.

All confirmed security findings remain unfixed; remediation is assigned to Phases 3 and 8.

## Accessibility audit result

Chromium/Playwright/axe-core checked the generated index and image detail pages.

Confirmed failures and limitations:
- Missing document language.
- Missing main/navigation landmarks; no header/footer landmarks.
- Four thumbnail links have empty accessible names; all four images have an alt attribute but none has a non-empty alternative.
- axe reports html-has-lang and four link-name violations on the index, and html-has-lang plus two color-contrast violations on the detail page.
- The detail page has an incomplete serious bypass/repeated-block check.
- Body text, thumbnail-card text and URL foreground color combinations fail relevant contrast thresholds.
- The fixed-width image causes detail-page horizontal overflow at 320px and 375px; no overflow was observed at 768px, 1024px or 1440px.
- CSS zoom simulations at 200% and 400% show overflow; native browser zoom was not tested.
- Tab/Shift+Tab, visible focus, Enter on a thumbnail, and Enter on Next/Previous between the first two image pages passed; no keyboard trap was observed.
- Human screen-reader testing was not available in the headless runner; no screen-reader compliance or full WCAG conformance claim is made.

Candidate contrast values and remediation mapping are documented in ACCESSIBILITY_AUDIT.md. Remediation is assigned to Phases 4, 5 and 7.

## KIPI/digiKam compatibility boundary

The Ubuntu 24.04 runner inventory found no installed digiKam or KIPI packages. APT offered digiKam 8.2.0 and generic KIPI plugin/library packages, but no verified digiKam 5.9.0 + KIPI HTML-export host. Historical digiKam release notes identify 5.9.0 as the last KIPI-capable digiKam release and 6.0 as the migration away from KIPI.

Standalone XSLT 1.0 and EXSLT execution is verified. Theme discovery, real plugin parameter injection, exporter XML, host-created directories and an end-to-end KIPI export remain BLOCKED. This limitation is explicit in KIPI_INTEGRATION_STATUS.md.

## Roadmap and documentation

docs/MODERNIZATION_ROADMAP.md contains exactly the twelve approved phases, each with objectives, scope, expected changes, files potentially affected, compatibility requirements, security considerations, testing, acceptance criteria and dependencies. It is explicitly labelled a faithful reconstruction because the earlier exact verbatim prompt wording was not recovered.

The repository inventory, architecture, parameter, dependency, output, compatibility, security, accessibility, integration, performance, improvement-metric, QA, empty-gallery, roadmap and development documentation are updated in place.

## Acceptance gate

| Acceptance requirement | Result |
|---|---|
| Repository integrity | PASS |
| Original compatibility-critical source preservation | PASS |
| Repository inventory | PASS |
| XSLT architecture documented and executed | PASS |
| EXSLT verified under tested processor | PASS |
| KIPI parameters documented and asserted | PASS — metadata level; actual host injection blocked |
| Gallery output against fixtures | PASS WITH KNOWN DEFECT — 45/50 assertions; five exact XFAILs |
| Empty-gallery defect reproduced and classified | PASS |
| Regression suite and CI honest failure semantics | PASS |
| Performance baseline reproducible and documented | PASS — synthetic baseline |
| Security findings characterized with evidence and remediation phases | PASS — findings remain open |
| Accessibility criteria assessed with explicit outcomes/remediation | PASS — failures and manual limits documented |
| KIPI host integration tested or explicitly blocked | PASS — environment block confirmed and documented |
| License preserved | PASS |
| Exactly 12 roadmap phases restored | PASS |
| 58% target methodology documented without unsupported claims | PASS |

## Judge verdict

**PASS — Phase 1 audit is complete and Phase 2 is authorized.**

The acceptance gate was met because audit work and evidence collection are complete, not because the legacy vulnerabilities or accessibility defects have been repaired. No unresolved critical audit requirement is hidden or misrepresented. The host integration and human screen-reader tests remain explicitly environment/manual-blocked.

## Manager action

Proceed to Phase 2 — Development Infrastructure on an isolated branch created from the Phase 1 completion head. Preserve main and modernization-v2. Keep PR #1 open, draft and unmerged. Stop after the Phase 2 Judge verdict; do not begin Phase 3.
