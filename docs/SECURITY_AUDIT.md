# Security audit — original baseline

**Method:** static source review plus controlled tests in disposable GitHub Actions temporary directories. No production files or user files were accessed. Findings below are confirmed only for the tested input/processor configuration.

| Finding | Result | Severity | Evidence |
|---|---|---|---|
| Local XML external entity | Confirmed | High | A temporary local canary entity was expanded and its content reached generated HTML under the tested `xsltproc --nonet` invocation. |
| EXSLT output path traversal | Confirmed | High | A collection `fileName` of `../outside` caused `exsl:document` to create an image page outside the designated gallery output directory, within the disposable test root. |
| Unsafe URL scheme | Confirmed | High | `homepageUrl=javascript:alert(1)` was emitted as an `href` by the original stylesheet. |
| Existing output overwrite | Confirmed | Medium | `exsl:document` replaced a pre-existing `SimpleRounded/layout.css` sentinel. CSS replacement is designed behavior; attacker-controlled output paths make the boundary important. |
| Metadata markup injection | Not reproduced | — | Special XML metadata containing quotes and angle-bracket text remained escaped in generated XHTML. |
| External network access | Partially constrained | — | The harness invokes `xsltproc --nonet`; network denial was not independently penetration-tested. `--nonet` did not prevent local-file entity expansion. |
| Resource exhaustion | Not assessed | — | The largest fixture contains 76 images; no 1k/5k stress or recursion-limit testing was performed. |
| Dependency vulnerabilities | Not assessed | — | No CVE/SCA scan or pinned dependency inventory was executed. |

## Remediation requirements for later phases

- Disable external entity expansion and external DTD loading in the host parser; test local and remote XXE payloads.
- Validate collection and image filenames as safe relative paths; canonicalize and enforce an output-root boundary before any EXSLT write.
- Restrict homepage URLs to explicitly allowed schemes (normally HTTP/HTTPS or relative URLs).
- Validate color parameters before CSS emission.
- Define collision/overwrite behavior and ensure output writes cannot target unrelated files.
- Add resource limits for input size, image count, recursion depth, and generated output count.
- Add dependency inventory and vulnerability scanning for the actual host/runtime toolchain.

No application-level security remediation was applied in Phase 1 Revision 1.
