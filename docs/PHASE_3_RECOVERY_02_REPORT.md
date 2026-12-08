# Phase 3 — Recovery Cycle 02 final report

Status: **RECOVERY CYCLE 02 PASS**. This is not a Phase 3 PASS. Mandatory legacy digiKam/KIPI integration and other original Phase 3 requirements remain in force.

## Builder output

- Deliverable: Actual corrective implementation and executed verification for the four authorized recovery objectives.
- Repository: https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0
- Working branch: `phase-03-xslt-modernization`
- Starting commit: `6aa447543b8e28391dfddd1404949a4f495340c7`
- Final implementation commit: `59e6de7b9f9e21973ef98c6a6b493b6073ab2bea`
- Final verification: GitHub Actions run 204, run ID `48174232774`, SUCCESS, head SHA `59e6de7b9f9e21973ef98c6a6b493b6073ab2bea`.
- Evidence artifact: `phase-03-recovery-02-evidence`, artifact ID `16224361047`, SHA-256 `9dc481f1be39900e955cc43dcc4c96b61e7648cdbd586cb4d3f5e6e77c819b36`.

### Objective 1 — Verify current implementation: PASS

Runs 186 and 187 completed SUCCESS before new recovery implementation. The final applicable run 204 also completed SUCCESS against the final implementation commit.

Run 204 evidence:
- Original baseline: 50/50 transformations successful.
- Original baseline: five documented empty-gallery expected failures; zero unexpected failures.
- Hardened runtime: 14/14 test methods passed.
- SEC-01 through SEC-08: PASS in the supported standalone runtime.
- Structured rejection tests: PASS.
- Collection limit uses 501 unique collection names and requires `GALLERY_LIMIT`.
- TCP/UDP/Unix-domain socket policy test: PASS.
- Network positive control: PASS.
- Landlock write-confinement test: PASS.
- Seccomp socket/subprocess policy: PASS through the hardened worker and direct socket-policy test.
- Worker initialization failures are not accepted as input-security success; `ExportError.code` is required where specified.

### Objective 2 — Hard aggregate storage enforcement: PASS

Implementation:
- `scripts/quota_storage.py`
- CI provisions a dedicated Linux tmpfs with `size=128m,nr_inodes=20000`.
- `require_quota_root()` fails closed unless the supplied root is an exact tmpfs mount whose effective filesystem size and inode count are within policy.
- No ordinary-directory or post-execution-only fallback is accepted.
- Generated HTML/CSS/JavaScript, copied media and manifests reside inside the same bounded filesystem.
- Media have an additional 16 MiB per-file limit.
- Inode exhaustion and aggregate-storage exhaustion are independently tested.
- Hard quota/inode exhaustion requires the specific `STORAGE_QUOTA` classification.
- Failed staging directories are removed on tested error/exception paths.

Run 204 tests include:
- `test_aggregate_quota_exhaustion`: PASS.
- `test_inode_quota_exhaustion`: PASS with exact `STORAGE_QUOTA` classification.
- `test_media_file_size_limit`: PASS.
- `test_quota_unavailable_fails_closed`: PASS.
- Valid below-limit exports: PASS.

Supported-runtime limitation: the quota-backed publication filesystem is tmpfs and is therefore volatile. This recovery cycle does not claim durable arbitrary-filesystem publication.

### Objective 3 — Complete secure gallery production: PASS

Implementation:
- `scripts/secure_export.py` produces a validated worker media inventory after XML validation inside the bounded worker.
- `scripts/gallery_pipeline.py` consumes that inventory using a separately configured trusted media-source root.
- Source traversal uses relative path validation plus `dir_fd`, `O_NOFOLLOW`, `O_DIRECTORY` and regular-file checks.
- Absolute paths, parent traversal, symlink sources, unsafe generated references and missing resources are rejected.
- CSS/JavaScript theme assets are copied by the trusted parent.
- Full images, thumbnails and originals are copied through the production path.
- Nested paths, spaces, Unicode and supported special characters are covered.
- Generated output is checked for file, directory, Unicode-normalization and case-fold collisions.
- Media-vs-generated-file and media file-vs-directory collisions are rejected before copying.
- Generated XHTML local references are verified to resolve within the gallery.
- A SHA-256/size output manifest is generated and verified in tests.
- Hardened XSLT nested image-page references were corrected without modifying `SimpleRounded/template.xsl`.
- The historical hardened transform-only test no longer injects media after transformation.

Run 204 production tests: 19/19 PASS, including CLI export, complete fixture exports, nested/original media, Unicode/spaces/special characters, symlink escape, missing media, normalized directory collisions, media-directory collisions and manifest verification.

Original empty-gallery evidence remains unchanged. The production pipeline refuses to publish the known incomplete empty-gallery output rather than claiming the defect is resolved.

### Objective 4 — Atomic, non-overwriting publication: PASS

Implementation:
- Transformation and media population occur in a private `gallery-*` staging directory.
- Staging and final gallery live on the same bounded tmpfs.
- The complete gallery is validated before publication.
- Linux `renameat2(..., RENAME_NOREPLACE)` is used for the final same-filesystem publication.
- There is no check-then-replace fallback and no cross-filesystem rename claim.
- Existing galleries remain unchanged when a name already exists.
- Concurrent publication has exactly one successful publisher and one `DESTINATION_EXISTS` rejection in the executed test.

Run 204 tests include:
- Successful CLI publication: PASS.
- Existing destination no-replace: PASS.
- Concurrent publication: PASS.
- Worker-timeout cleanup: PASS through controlled timeout injection.
- Interrupted-media-copy cleanup: PASS through controlled interruption injection.
- Failed-publication cleanup: PASS through controlled failure injection.
- Quota-exhaustion cleanup: PASS.
- Incomplete empty gallery not published: PASS.
- Previously published gallery preservation: PASS.

Limitation: controlled interruption tests prove the Python cleanup paths, not recovery after host power loss or SIGKILL. A crash may leave a private, unpublished staging directory. It does not expose that staging directory under the requested published name.

## Files modified in Recovery Cycle 02

Relative to recovery starting commit `6aa4475`:
- `.github/workflows/validate.yml`
- `SimpleRounded/template-hardened.xsl`
- `scripts/secure_export.py`
- `scripts/quota_storage.py` (new)
- `scripts/gallery_pipeline.py` (new)
- `tests/test_secure_export.py`
- `tests/test_gallery_pipeline.py` (new)
- `docs/PHASE_3_RECOVERY_02_REPORT.md` (new)

`SimpleRounded/template.xsl` is not modified.

## CI history relevant to this recovery

| Run | Result | Purpose |
|---|---|---|
| 186 | SUCCESS | Structured errors and corrected collection-limit fixture |
| 187 | SUCCESS | Socket positive controls and TCP/UDP/Unix policy tests |
| 193 | FAILURE | Private worker manifest surfaced in historical transform-only empty-gallery assertion |
| 194 | FAILURE | Same intermediate integration issue before adapter correction |
| 195 | SUCCESS | First quota-backed full gallery and atomic publication execution |
| 196 | SUCCESS | Transform-only lane no longer injects production media |
| 197 | SUCCESS | Expanded cleanup/Unicode/fail-closed production tests |
| 198 | SUCCESS | Collision hardening verified |
| 203 | SUCCESS | CLI production path and 19-test production suite verified |
| 204 | SUCCESS | Final implementation commit; exact inode `STORAGE_QUOTA` assertion; full workflow green |

Run 204 artifact: https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48174232774/artifacts/16224361047

## Security regression results

Standalone supported runtime:
- SEC-01 external entity expansion: regression PASS.
- SEC-02 external DTD processing: regression PASS.
- SEC-03 external network resource retrieval: regression PASS.
- SEC-04 relative output traversal: regression PASS.
- SEC-05 absolute output destination: regression PASS.
- SEC-06 unauthorized overwrite: regression PASS.
- SEC-07 unsafe URL schemes: regression PASS.
- SEC-08 image filename traversal: regression PASS.

Legacy digiKam/KIPI host:
- None of the eight findings are closed for the legacy host because the required historical host integration environment has not been executed.
- Standalone remediation must not be represented as host remediation.

## Compatibility results

Verified in this recovery:
- Immutable original baseline preserved.
- XSLT 1.0 candidate continues to execute.
- EXSLT secondary output continues through the hardened runtime.
- Existing KIPI parameter identifiers used by the regression harness remain accepted.
- Ten historical regression scenarios remain available; original empty-gallery behavior remains documented as an expected baseline defect.
- Nested paths, Unicode, spaces and copied media now execute through the production pipeline.

Not verified:
- Actual legacy digiKam/KIPI theme discovery, parameter injection and host execution.

## Remaining vulnerabilities / Phase 3 requirements

Recovery Cycle 02 closes its four assigned objectives for the supported standalone runtime. It does **not** close Phase 3.

Still outstanding from the original Phase 3 contract:
1. Mandatory actual legacy digiKam/KIPI integration and host-security verification.
2. Complete processor/vendor vulnerability assessment and remediation status for the final runtime stack.
3. Paired original-vs-modernized-vs-complete-runtime performance benchmarks under the approved methodology.
4. Hardened production-gallery browser/accessibility execution (the existing browser lane still prepares its deterministic gallery through the pre-existing test helper; it is not evidence that the published recovery gallery itself was browser-tested).
5. Final Phase 3 documentation/register reconciliation outside this recovery-specific report.
6. Any original acceptance criterion dependent on the above evidence.

Production release and Phase 4 remain blocked.

## Known uncertainties
- tmpfs is volatile and requires mount capability in the supported host environment.
- The 20,000-inode quota may become the effective ceiling for some galleries before the 5,000-image input maximum.
- Media are copied byte-for-byte; this phase does not validate image codec content or perform image conversion.
- Controlled interruption tests do not prove host-crash recovery.
- Actual digiKam/KIPI integration remains unavailable in the current CI image.

## Assumptions made
- The configured trusted media root is controlled by the exporter/integration layer, not XML input.
- Linux with tmpfs, Landlock ABI 3+, libseccomp and `renameat2(RENAME_NOREPLACE)` is the supported hardened standalone execution environment for this recovery implementation.
- No compatibility waiver has been granted for the legacy KIPI host.

## Confidence
**High** for the four Recovery Cycle 02 objectives within the tested standalone Linux environment. **Low** for unresolved legacy-host compatibility because it has not been executed.

# Independent Judge verdict

**Verdict: PASS — Recovery Cycle 02 only**

Checked against:
- The four explicitly authorized Recovery Cycle 02 objectives.
- The relevant portions of the original Phase 3 engineering contract.
- Current implementation commit `59e6de7b9f9e21973ef98c6a6b493b6073ab2bea`.
- GitHub Actions run 204 and its evidence artifact.

Specific issues found:
- No unresolved failure remains inside the four assigned Recovery Cycle 02 objectives in the tested supported environment.
- The quota/publication design is intentionally Linux/tmpfs-specific and volatile.
- Controlled interruption evidence is not equivalent to crash consistency.
- Mandatory legacy KIPI integration remains unresolved and therefore prevents a Phase 3 PASS.

Confidence in verdict: **High**.

# Manager action

Recovery Cycle 02 is complete and its verified implementation must be preserved.

Do not initiate another recovery cycle automatically.

Phase 3 remains open and Phase 4 remains locked.

Required project-owner review should focus next on the remaining original Phase 3 acceptance requirements, especially mandatory legacy digiKam/KIPI integration, processor-security reconciliation, hardened published-gallery browser verification and paired performance benchmarking.
