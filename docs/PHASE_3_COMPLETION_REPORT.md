# Phase 03 completion report — mandatory legacy integration unresolved

**Verdict: NEEDS REVISION. Phase 03 OPEN, Phase 04 LOCKED. No merge authorized.**
Evidence date: 9 December 2026 UTC.

## Builder output

| Field | Evidence |
|---|---|
| Deliverable | Actual historical exporter environment/GUI corrections and reproduced blocker investigation |
| Repository | KappaKorn1111/SimpleRounded-HTML-Export-2.0 |
| Working branch | `phase-03-xslt-modernization` |
| Starting commit | `557e70d4a3c480d14f25392f5d1352b695df0bc9` |
| Latest executed implementation commit | `5e132258ec1abe6260a5c7fb629c020fb9cbb80f` |
| Original failure | Run 254: mandatory integration failed, original mode, rc 1, libpng fixture errors |
| Corrective commits | `b6b2bf7`, `0dd7a8f` (valid PNGs); `ce4e4c9`, `806949b` (GUI keyboard/window handling); `35f9434`, `3a47ec2`, `54ea14b` (failure diagnostics); `456564f` (window manager); `5e13225` (software rendering and wait state diagnostics) |
| Original theme result | BLOCKED before theme metadata or XSLT execution |
| Hardened theme result | NOT EXECUTED; original-mode GUI prerequisite failed |
| Legacy exporter result | BLOCKED: Showfoto executable alive but no named X11 GUI window |
| Latest historical integration CI | Run 263 — FAILED; mandatory exporter step exit 23 |
| Standalone SEC-01–SEC-08 | Previously 8/8 verified in run 204; not retested on latest closure SHA because mandatory host lane stopped workflow |
| Legacy-host SEC-01–SEC-08 | 0/8 verified; standalone sandbox does not apply |
| Original regression results | Previously successful; final run skipped |
| Durable publication, media, quota results | Previously successful; final run skipped |
| Browser/accessibility | Previously successful on production output; final run skipped |
| Processor-security results | Previously collected; final run skipped |
| Performance and 58% target | Prior benchmark evidence exists; current run skipped, final target is not certified here |
| Confidence | HIGH: CI failure mode and process/window evidence; LOW: underlying historical GUI startup root cause |

## Exact execution and failure classification

CI run 254 (commit `557e70d4`) installed the archived openSUSE Leap 15.0 host and attempted the Showfoto HTML Gallery GUI. The application emitted corrupted-PNG errors. Test media was corrected and independently decoded as valid PNG.

Run 260 (commit `3a47ec2`): `LEGACY_SHOWFOTO_WINDOW_NOT_FOUND`, rc 23.

Run 261 (commit `54ea14b`): Showfoto process stayed alive for approximately 40 seconds (state S), but no named X11 windows were detected; application and Xvfb logs were empty.

Run 262 (commit `456564f`): an Openbox window manager and explicit Qt XCB backend did not produce a detectable GUI.

Run 263 (commit `5e13225`): software OpenGL and disabled GPU rendering did not produce a detectable GUI. The main thread was observed in `poll_schedule_timeout` and several worker threads in `futex_do_wait`; these kernel wait states do not conclusively establish the internal application-level cause.

**The mandatory integration command failed before either stylesheet was passed to the historical HTML Gallery exporter.** This is an environmental/GUI integration blocker, not a proven stylesheet incompatibility or a successful compatibility verification.

The target software inventory is anchored to the openSUSE Leap 15.0 archived digiKam 5.9.0 package family. A real interactive GUI session (or a verified equivalent invocation of the historical exporter) is still needed to perform original-then-hardened, multi-album, localization, parameter, gallery XML, XSLT/EXSLT and media-reference checks.

## Strict original 22-criterion gate

The table distinguishes preserved historical source evidence from checks not executed against the latest closure implementation. A historical success is **not** counted as a fresh final run.

| # | Requirement | Strict status | Evidence / blocker |
|---:|---|---|---|
| 1 | Phase 2 baseline and CI verified | PASS | Preserved completed Phase 2 baseline; no changes to Phase 2 work |
| 2 | Original compatibility baseline preserved | PASS | `SimpleRounded/template.xsl` unchanged |
| 3 | Phase 3 branch established and preserved | PASS | Same `phase-03-xslt-modernization` branch |
| 4 | Security architecture current | PASS | Existing documentation, unchanged standalone security architecture |
| 5 | Eight security findings investigated | PASS | Original SEC-01–SEC-08 register and historical probes retained |
| 6 | Applicable stylesheet corrections complete | BLOCKED | Host candidate behavior cannot be verified; mandatory original mode not reached |
| 7 | Processor protections complete | BLOCKED | Latest mandatory CI terminated before runtime lanes |
| 8 | Host limitations documented | PASS | `docs/COMPATIBILITY_ASSESSMENT.md` includes exact runs and observed blocker |
| 9 | Secure output confinement verified | BLOCKED | Historical evidence exists, but latest mandatory CI skipped lane |
| 10 | Filename validation verified | BLOCKED | Latest mandatory CI skipped lane |
| 11 | URL validation verified | BLOCKED | Latest mandatory CI skipped lane |
| 12 | Controlled file writing verified | BLOCKED | Latest mandatory CI skipped lane |
| 13 | XSLT 1.0 compatibility verified | BLOCKED | Actual historical exporter did not run either stylesheet |
| 14 | EXSLT compatibility verified | BLOCKED | Actual historical exporter did not generate secondary files |
| 15 | Existing parameter compatibility verified | BLOCKED | Actual historical exporter did not load theme metadata |
| 16 | Complete regression suite executed | BLOCKED | Skipped on latest closure SHA |
| 17 | Zero unexpected regression failures | BLOCKED | Not evidenced on latest closure SHA |
| 18 | Current security regression suite executed | BLOCKED | Skipped on latest closure SHA |
| 19 | Processor security investigation complete | BLOCKED | Final workflow stage skipped |
| 20 | Paired performance comparison complete | BLOCKED | Final workflow stage skipped |
| 21 | Final remediation register committed | BLOCKED | Not independently reconciled to final mandatory host result |
| 22 | Final Phase 3 CI completed successfully | FAIL | Run 263 failed mandatory legacy integration; downstream steps skipped |

Strict verified status for the latest closure evidence: **6 PASS, 15 BLOCKED, 1 FAIL**. This is not a regression claim against prior standalone results.

## Independent Judge verdict

**Verdict: NEEDS REVISION** (release gate remains failed).

Checked against: original Phase 3 contract, six work packages, SEC-01–SEC-08, the 22 acceptance criteria, Recovery Cycle 02 and mandatory genuine digiKam 5.9/KIPI host integration.

Specific issue: in the archived Docker/Xvfb/DBus environment, Showfoto starts and stays running without exposing a detectable X11 application window; the HTML Gallery wizard, host-generated gallery XML, original/hardened theme execution and legacy security findings are consequently unverified. All remaining tests after the mandatory host step were skipped in the final run.

Evidence: [Run 254](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48193612280), [Run 263](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48201585170), source scripts `tests/legacy_kipi_integration.sh` and `tests/legacy_digikam_multialbum.sh`.

Confidence: HIGH that this is the current blocking boundary; LOW that the specific Qt application-startup cause has been identified.

## Manager action

Preserve original stylesheet, hardened candidate, Recovery Cycle 02 implementation and all intermediate CI evidence. Do not merge; do not open Phase 4; do not initiate a new architecture or unrelated remediation.

Next required capability: a functioning historical digiKam 5.9.0 GUI environment with its matching HTML Gallery component (full KDE/X11 desktop VM if container-based Xvfb cannot initialize Showfoto) or an independently verified noninteractive host exporter entry point. Reproduce original mode first, then hardened mode, then complete final CI before a PASS.
