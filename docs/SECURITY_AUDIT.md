# Security audit — immutable original baseline

**Assessment type:** controlled baseline security verification; no application/XSLT remediation applied.  
**Source:** original SimpleRounded/template.xsl, byte-identical to upstream master.  
**Test harness:** tests/security_audit.py.  
**Environment:** GitHub Actions Ubuntu 24.04; temporary disposable directories; synthetic XML/metadata; loopback-only HTTP server.

## Confirmed findings

| ID | Finding | Reproduced | Severity | Evidence | Mitigation verified | Remediation phase |
|---|---|---|---|---|---|---|
| SEC-01 | Local external general entity (XXE) expansion | Yes | High | Local file canary content appears in generated HTML | Neither --nonet nor --novalid blocked the tested local general entity | 8 |
| SEC-02 | External parameter entity / external DTD loaded from local file | Yes | High | Nested disposable DTD and parameter entity declaration expand into generated collection name | --novalid blocked this tested external parameter-entity case; --nonet alone did not | 8 |
| SEC-03 | External network entity retrieval | Yes | High | Local HTTP canary received one request and marker expanded when network access was allowed | --nonet caused zero loopback requests and transform failed closed | 8 |
| SEC-04 | Relative EXSLT output path traversal | Yes | High | collection fileName ../outside writes an image page outside the intended gallery root, but inside test TemporaryDirectory | No canonical output-root restriction in original XSLT | 8 |
| SEC-05 | Absolute EXSLT output destination | Yes | High | XML-controlled absolute collection fileName wrote into a different absolute destination inside test TemporaryDirectory | No destination allowlist in original XSLT | 8 |
| SEC-06 | Existing generated output overwrite | Yes | Medium | Transformation replaced a disposable pre-existing SimpleRounded/layout.css sentinel | No collision policy in original XSLT | 8 |
| SEC-07 | Unsafe homepage URL schemes emitted | Yes | High | javascript:, data:, file:, malformed, whitespace-prefixed, mixed-case and percent-encoded cases were supplied; URL values are emitted without policy validation | No URL allowlist or canonicalization in original XSLT | 8 |
| SEC-08 | Image filename path traversal through full/@fileName | Yes | High | XML-controlled image filename caused an EXSLT output page to be written outside the gallery output root; an untrusted thumbnail reference was also emitted | No filename canonicalization or output-root check in original XSLT | 8 |

The exact inputs, test return codes, stderr, URLs, canary observations, destinations and per-case outcomes are recorded in security-report.json. Writes were confined to temporary test roots; no real user files, credentials or system secrets were read.

## Additional security checks

| Check | Result | Evidence / boundary |
|---|---|---|
| External general entities | Confirmed; local entity content expanded | local disposable file canary |
| External parameter entities | Confirmed; local external DTD/parameter entity loaded | disposable DTD/entity files |
| External network access | Confirmed without network restriction | loopback HTTP only; no public service contacted |
| --nonet mitigation | Verified for network retrieval only | zero loopback requests with --nonet |
| --novalid mitigation | Partial | blocks the tested external parameter DTD load; does not block the tested local general entity expansion |
| Relative output path traversal | Confirmed | ../ fileName wrote outside requested gallery root |
| Absolute output path | Confirmed | XML-derived absolute destination accepted |
| Existing output overwrite | Confirmed | disposable CSS sentinel replaced |
| EXSLT secondary-write restriction (--nowrite) | Verified but incompatible as a general fix | The processor denied both the image-page output and the required generated layout.css; transformation exited 11 and did not create root output |
| Overwrite protection (--nowrite) | Verified but incompatible as a general fix | A disposable existing CSS sentinel remained unchanged, but the transformation failed because all EXSLT writes were denied |
| Image full/@fileName path traversal | Confirmed | XML value wrote outside the gallery root within the disposable temp root and emitted an untrusted thumbnail reference |
| Read-only output permissions | Write blocked | xsltproc emitted I/O error when output directories were chmod 0555; runner privilege caveat applies |
| URL policy | Missing | values emitted without scheme allowlist; see URL-case array in JSON |
| HTML/JavaScript metadata injection | Escaped in all three tested text contexts | image description, collection name and titlebar parameter; no payload appeared in executable script and no injected onerror attribute was observed; template inline JS is static |
| Bounded resource stress | Completed | 1k and 5k image input under CPU, address-space, output-file-size and wall-clock limits |
| Browser/test-tool SCA | npm audit clean for pinned test packages in the initial CI lane | npm reported 0 vulnerabilities in the Playwright/axe test dependency graph |
| Repository dependency scan | Completed | Trivy v0.77.0 filesystem report has no Results entries; no application dependency manifest was found |
| Runner OS package scan | Completed | Trivy v0.77.0 rootfs report for Ubuntu 24.04 inventoried 1,227 packages and reported 25,192 package-level vulnerability matches: 397 Critical, 4,916 High, 8,943 Medium and 10,936 Low. These are OS-runner inventory findings, not application vulnerability counts. Many results are repeated across related kernel package variants. |
| Browser test dependency scan | Completed | npm audit reported 0 vulnerabilities across the pinned Playwright/axe test dependency graph (3 total audited dependency entries in the npm summary) |

## Parser configuration and tested mitigation boundaries

The baseline CLI uses xsltproc --nonet. This blocks network retrieval in the loopback test but does not block local file entities. The separate --novalid invocation prevented the tested external parameter entity/DTD load, but the local general entity canary still reached generated output under --novalid. Neither switch constitutes a comprehensive safe XML parser boundary.

A later host/transformer integration should:
- explicitly disable external general entities, external parameter entities and external DTD loading before untrusted XML is parsed;
- disable XInclude unless a specific trusted requirement is approved;
- deny network access and constrain filesystem reads to a dedicated input root;
- restrict EXSLT writes to a canonical output root using an XSLT security preference or equivalent write allowlist;
- reject absolute paths, parent traversal, separators and unsafe collection filenames before transformation;
- define a collision policy and refuse unexpected output overwrite;
- permit only relative local gallery links and explicitly approved http/https homepage links; reject javascript:, data:, file:, malformed schemes, control characters and whitespace ambiguity;
- bound XML bytes, image count, output count/bytes, recursion, CPU and wall time.

## Severity and remediation

SEC-01 through SEC-05, SEC-07 and SEC-08 are High baseline findings; SEC-06 is Medium. None is fixed by this audit. The network-only mitigation and external-parameter-entity test do not make the complete processing path safe.

The tests additionally exercised libxslt's --nowrite security restriction. It blocks EXSLT secondary writes and preserves an existing CSS sentinel, but it also denies the stylesheet's required layout.css and image-page outputs (exit code 11). This option is therefore a deny-all-write control, not a compatible fix for a gallery transformation that must create multiple output documents. A suitable later mitigation must narrowly constrain EXSLT writes to a canonical destination root while permitting the required output set.

Application remediation is assigned to Phase 8 — Security and reliability, with parser/transform boundary work in Phase 3. No modification was made to the original XSLT, desktop metadata, theme CSS/JS or license to conceal the findings.

## Environmental limitations

- External network retrieval used a local loopback HTTP server only; no public internet host was contacted.
- A separate non-root container/filesystem namespace sandbox was not established; filesystem writes were scoped to temporary roots, and chmod read-only behavior was tested under the hosted runner identity.
- Resource stress covered synthetic 1k/5k cases, not exhaustive fuzzing or arbitrary malicious resource exhaustion.
- The legacy application has no package manifest. npm audit covers only pinned test/browser packages. Trivy filesystem/rootfs reports are collected by the current CI revision; their actual findings must be read from the successful current-run artifacts, not assumed clean.
- No security remediation or production-host isolation claim is made.

## Evidence

### Trivy package detail — Ubuntu runner (run 48116763184, Trivy v0.77.0)

The rootfs report identified toolchain package matches that are relevant to the validation environment:

| Package | Installed version | Trivy matches | Severity breakdown |
|---|---|---:|---|
| libxml2 | 2.9.14+dfsg-1.3ubuntu3.10 | 8 | 8 Medium |
| libxml2-utils | 2.9.14+dfsg-1.3ubuntu3.10 | 8 | 8 Medium |
| libxslt1.1 | 1.1.39-0exp1ubuntu0.24.04.3 | 3 | 2 Medium, 1 Low |
| xsltproc | 1.1.39-0exp1ubuntu0.24.04.3 | 3 | 2 Medium, 1 Low |

The libxml2 findings reported by the scanner were CVE-2026-137067, CVE-2026-137068, CVE-2026-137069, CVE-2026-137072, CVE-2026-137073, CVE-2026-137074, CVE-2026-137075 and CVE-2026-137082. The libxslt findings were CVE-2025-10911, CVE-2025-7425 and CVE-2025-11731. The Trivy report did not provide a FixedVersion for these package matches.

Ubuntu's CVE tracker corroborates that libxslt on Ubuntu 24.04 LTS was listed as Vulnerable for CVE-2025-10911 and CVE-2025-7425 (both updated 22 October 2026); the CVE-2025-11731 page showed 24.04 as Needs evaluation. References: https://ubuntu.com/security/CVE-2025-10911, https://ubuntu.com/security/CVE-2025-7425, https://ubuntu.com/security/cves?package=libxslt. Therefore the installed libxslt package is an actual CI toolchain risk for at least the two tracker-confirmed items, while the libxml2 CVE matches and CVE-2025-11731 should be checked against the corresponding Ubuntu release-specific status/OVAL and package changelog before classifying as exploitable or patched. The findings remain open and are not silently cleared or claimed fixed.

The full runner report has 3,292 distinct CVE IDs across 25,192 package-level matches. Linux kernel/azure package variants account for a large share of repeated rows. The runner is an ephemeral CI environment, not the packaged application or a supported production runtime; the findings still matter to CI provenance and must be revisited when the runner image changes.

The filesystem scan contained no result entries because the repository has no app dependency manifest or vendored package target recognized by Trivy. The npm audit separately reports zero vulnerabilities for the pinned browser test dependencies. Absence of app dependency targets is not equivalent to evidence that the OS/toolchain is vulnerability-free.

### Scan evidence

The latest full Revision 2 security run is [48116763184](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48116763184), artifact ID [16191928274](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48116763184/artifacts/16191928274). It includes the additional image filename traversal and --nowrite restriction tests as well as the prior reports. It includes security-report.json, baseline-report.json, accessibility-browser-report.json, browser dependency audit, Trivy filesystem/rootfs reports and screenshots. The raw scan results are the source of truth; this markdown summarizes rather than replaces them.
