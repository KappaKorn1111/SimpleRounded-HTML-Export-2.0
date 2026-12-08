# Security audit — immutable original baseline

**Assessment type:** controlled baseline security verification; no application/XSLT remediation applied.  
**Source:** original SimpleRounded/template.xsl retained byte-identical to upstream.  
**Test harness:** tests/security_audit.py.  
**Execution:** GitHub Actions Ubuntu 24.04; disposable TemporaryDirectory roots; loopback-only HTTP entity test; synthetic XML and metadata.

## Confirmed findings

| ID | Finding | Reproduced | Severity | Evidence | Mitigation tested | Remediation phase |
|---|---|---|---|---|---|---|
| SEC-01 | Local external general entity (XXE) expansion | Yes | High | Local canary file contents appeared in generated output under xsltproc --nonet | --nonet does not block local file entities; --novalid behavior separately reported in the latest run | 8 |
| SEC-02 | External parameter entity / external DTD loading from local file | Yes | High | Nested disposable DTD and parameter entity declaration expanded into the generated collection name | --novalid suppressed the tested external parameter-entity load; --nonet alone did not | 8 |
| SEC-03 | External network entity loading | Yes | High | Local HTTP canary received one request and its entity content was expanded when network access was allowed | xsltproc --nonet returned a parse failure and the loopback server received zero requests | 8 |
| SEC-04 | Relative EXSLT output path traversal | Yes | High | collection fileName ../outside caused image output to be written outside the requested gallery root, but within the temporary test root | No path containment control exists in the original stylesheet | 8 |
| SEC-05 | Absolute EXSLT output destination | Yes | High | Absolute collection fileName wrote a page into a separately prepared absolute directory, within the temporary test root | No destination allowlist or canonical-root enforcement exists in the original stylesheet | 8 |
| SEC-06 | Existing generated output overwrite | Yes | Medium | The transformation replaced a pre-existing disposable SimpleRounded/layout.css sentinel | No collision policy exists in the original baseline | 8 |
| SEC-07 | Unsafe homepage URL schemes emitted | Yes | High | javascript:, data:, file:, malformed, whitespace-prefixed and additional case/encoding variants are inspected by the probe; HTTP/HTTPS and relative values are also tested | No URL allowlist or canonicalization exists in the original stylesheet | 8 |

The security report contains the exact test return codes, stderr, URL inputs, canary observations, output paths, and per-case results. The relative and absolute path tests pre-created their destinations and wrote only inside a temporary directory. No user files or host secrets were accessed.

## Additional security checks

| Check | Result | Evidence / boundary |
|---|---|---|
| External general entities | Confirmed; local canary expanded under --nonet | Controlled local file canary only |
| External parameter entities | Confirmed; local external DTD and nested parameter entity loaded | Controlled disposable DTD/entity files |
| External network access | Confirmed without network restrictions | Loopback HTTP only; no public host contacted |
| Network restriction | Verified | --nonet caused zero loopback HTTP requests |
| Parser hardening option | Partially verified | --novalid suppresses external DTD/entity loading in the test cases reported; not equivalent to a host parser API explicitly disabling all external entities and file access |
| Relative output traversal | Confirmed | A parent-directory filename wrote outside the gallery root |
| Absolute output destination | Confirmed | XML-controlled absolute output destination accepted |
| Existing file overwrite | Confirmed | Disposable CSS sentinel replaced |
| Read-only output permissions | Write blocked | xsltproc returned an I/O error when output directories were read-only |
| URL validation | Missing | Legacy XSLT emits supplied homepage URL values without a scheme allowlist |
| HTML/JavaScript metadata injection | Escaped in tested text context | Synthetic script/img payload remained escaped; no injected script element or onerror attribute was produced |
| Resource exhaustion | Bounded stress completed | 1,000- and 5,000-image transformations run with CPU, memory, file-size and wall-clock limits; exact time/RSS/output sizes are in the JSON artifact |
| Dependency vulnerability scan | Application manifest not present; CI test dependencies audited | npm audit recorded zero vulnerabilities for the pinned browser-test packages. No application package manifest was found. This is not a CVE scan of Ubuntu's installed libxml/libxslt packages or the runner OS. |

## Security boundary and parser configuration

The current validation command uses xsltproc --nonet. That is useful defense in depth against network retrieval, but it does not by itself create a safe XML parser boundary: a local file-based external entity can still be expanded. In the tested cases, --novalid prevented loading the external parameter DTD when the parser was run without DTD validation, but it must not be treated as a complete substitute for explicit parser settings or filesystem isolation without broader tests.

A future host/integration layer should:
- disable external general entities and external parameter entities before parsing untrusted XML;
- disable external DTD loading and XInclude unless a specific, trusted requirement is established;
- deny network access and restrict filesystem reads to approved input roots;
- use an XSLT security preference / EXSLT write allowlist to prevent output outside a canonical destination root;
- reject absolute paths, parent traversal, separators and unsafe collection filenames before transformation;
- define whether generated files may replace existing content, and refuse unexpected collisions;
- permit only relative local gallery paths and explicitly approved http/https homepage links; reject javascript:, data:, file:, malformed schemes, control characters, and whitespace ambiguity;
- bound XML size, image count, recursion depth, output file count, disk use and wall-clock time.

## Severity and remediation status

SEC-01 through SEC-05 and SEC-07 are High findings in the legacy processing path; SEC-06 is Medium. None of these findings is fixed by this audit. The tests demonstrate behavior and some mitigations, not a remediated application.

The effective mitigation demonstrated for network entity retrieval is xsltproc --nonet (loopback request count remained zero). The effective mitigation demonstrated for the external DTD case is --novalid in the tested invocation. Neither mitigation proves local file reads and every external entity form are comprehensively blocked across all host configurations.

All application remediation is assigned to Phase 8 — Security and reliability, with prerequisite parser/transformer boundary work in Phase 3. Phase 1 does not modify template.xsl or silently downgrade findings.

## Environmental limits and outstanding work

- Network retrieval was tested against a local loopback HTTP server only; public internet access was not contacted.
- No separate non-root/container sandbox with filesystem namespaces was established; chmod-based write denial was tested under the CI runner account.
- Resource exhaustion was tested with synthetic 1k/5k image galleries and strict limits; this is not an exhaustive adversarial-fuzzing campaign or a proof of safety at arbitrary input sizes.
- Browser-test dependencies were npm-audited; the repository has no dependency manifest for the original application, and the host OS libxml/libxslt package CVE database was not independently scanned.
- Security remediation, fuzzing and production host isolation remain later-phase work.

## Artifacts

The GitHub Actions run linked from docs/QA_TEST_STRATEGY.md uploads security-report.json, baseline-report.json, accessibility-browser-report.json, dependency-audit JSON and screenshots. These reports are the evidence record; findings are not inferred from documentation text alone.
