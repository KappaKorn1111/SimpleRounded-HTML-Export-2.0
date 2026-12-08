# Phase 3 — Recovery Cycle 02 completion evidence

Status: **VERIFICATION IN PROGRESS** for the latest source revision. A successful Recovery Cycle 02 is distinct from Phase 3 acceptance.

## Scope and branch integrity
- Repository: https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0
- Branch: `phase-03-xslt-modernization` (no new branches or merges).
- Starting revision: `6aa447543b8e28391dfddd1404949a4f495340c7`.
- Immutable original stylesheet: `SimpleRounded/template.xsl` unchanged.
- Hardened candidate: `SimpleRounded/template-hardened.xsl`.
- Tested baseline environment: GitHub Actions Ubuntu 24.04; legacy digiKam/KIPI host unavailable.

## Builder — four authorized objectives

### 1. Verify current implementation
GitHub Actions runs 186 and 187 completed SUCCESS. Run 187: 14/14 hardened tests passed; original 50 transformations succeeded with five documented empty-gallery XFAILs and zero unexpected regressions. Run 184 previously completed SUCCESS. Revisions retain strict `ExportError.code` rejection assertions and socket-policy positive controls.

### 2. Hard aggregate storage enforcement
- Implementation: `scripts/quota_storage.py`, enforced by mountpoint and `statvfs` checks, no unbounded-directory fallback.
- Supported publication filesystem in this cycle: dedicated Linux tmpfs mounted with `size=128m,nr_inodes=20000`; root writable only by trusted owner.
- Mount limitations: requires a host prepared with permission to mount tmpfs. Not all unprivileged or rootless deployments support it. Local container denied `mount(2)`.
- 128 MiB includes generated HTML, CSS, JS, media and manifests; maximum 20,000 inodes applies to all staged and published content together.
- Per-file media copying also limited to 16 MiB, enforced before and during copying.
- Run 195: production integration lane PASSED, including actual aggregate-quota, inode-quota and individual-file-limit failures with cleanup.
- Published galleries share capacity with staging. There is no arbitrary host-path fallback.
- Limitation: tmpfs is **volatile**; this build does not yet implement durable cross-filesystem publication with an independent enforced quota.

### 3. Complete secure gallery production
- Files: `scripts/secure_export.py` emits a bounded-worker media manifest; `scripts/gallery_pipeline.py` copies from a trusted, caller-selected media root.
- Source paths are opened relative to the trusted root using `dir_fd`, `O_NOFOLLOW`, `O_DIRECTORY` for directory traversal and regular-file checks.
- Input filenames and output destinations are validated; collisions are checked across generated files, reserved assets and media, including Unicode normalization/case-fold collisions and file/directory prefixes.
- Hardened XSLT adjusts nested image-page references without changing the original stylesheet.
- Production integration checks generated XHTML local links, required CSS/JS, image/thumbnail/original paths and SHA-256 hashes for the output manifest.
- Run 195: complete-fixture, nested/original media, symlink-escape, missing-media, collision and publication tests PASSED.
- The historical transform-only test lane no longer injects media and represents transformation assertions only.
- Expected exception: original empty gallery dangling navigation is retained as XFAIL in the original baseline; the production pipeline rejects incomplete output.

### 4. Atomic non-overwriting publication
- `scripts/quota_storage.py` uses Linux `renameat2(RENAME_NOREPLACE)`.
- Staging and publication share a quota-mounted filesystem; no cross-filesystem rename or check-then-replace fallback.
- Run 195: existing destination and concurrent publication tests PASSED; missing media and quota errors cleaned staging and did not publish.
- Additional recovery tests cover simulated worker timeout, interrupted media copy and failed publication; newer CI evidence must be checked before counting them passed.
- Limits: kill -9 or host crashes can leave staging directories; no automatic stale-staging cleanup daemon. Publication is atomic on the supported filesystem, not durable after tmpfs unmount.

## Executed CI evidence
| Run | Outcome | Scope |
|---|---|---|
| 186 | SUCCESS | Structured rejection classification and original regression |
| 187 | SUCCESS | Network positive controls and TCP/UDP/Unix socket probes |
| 193 | FAILURE | Intermediate worker manifest newly visible in empty-gallery transform-only test |
| 194 | FAILURE | Same intermediate test integration issue |
| 195 | SUCCESS | 14 hardened tests, 10 production pipeline tests, original baseline, browser and scans |
| 196 | SUCCESS | Corrected transform-only fixture assertions |
| 197 | Running at initial report | Added interrupted-process and Unicode fixture tests |
| 198 | Running at initial report | Added file/directory collision validation |

Evidence for run 195: https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48173088943 ; artifact 16224410021.

## Security findings
SEC-01–SEC-08 passed standalone regression tests in run 195. Original host-level security protections remain **OPEN**: no actual matching legacy digiKam/KIPI environment was exercised. Standalone pass does not establish host remediation.

## Remaining original Phase 3 acceptance requirements
Mandatory legacy host integration and its security boundaries remain BLOCKED. Hardened gallery browser tests, complete vendor processor assessment and paired transformation/runtime benchmarks remain outstanding, as do any broader phase-3 acceptance gates not included in this limited recovery scope. The original 12-phase roadmap remains unchanged; Phase 4 and production release remain locked.

## Known uncertainties and assumptions
- Trusted media-source root is independently provisioned and controlled; images are not converted or inspected for valid image encoding.
- The publication volume is a dedicated quota-mounted tmpfs; it is not durable storage after unmount/reboot.
- The 20,000-inode policy may limit large collections before the image-count ceiling.
- No privileged mount fallback or external host integration exception has been granted.
- Abrupt parent termination may leave private staging directories; those are not successfully published galleries.

## Judge
Verdict: **NEEDS REVISION** until the final applicable CI run passes and remaining objective-specific failure evidence is reconciled. This does not imply Phase 3 PASS.

## Manager
Keep Phase 4 locked. Preserve upstream, existing branches, completed security improvements, source commits and CI evidence. Stop after this cycle for project-owner review; do not launch another automatically.
