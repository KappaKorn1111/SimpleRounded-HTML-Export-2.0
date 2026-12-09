# Phase 3 security audit

## Scope

This final-phase audit separates three execution modes:

1. the immutable original SimpleRounded theme baseline;
2. the optional hardened standalone Linux export runtime;
3. the historical digiKam 5.9/KIPI/HTML Gallery host.

The original baseline remains intentionally vulnerable and unchanged so compatibility and remediation evidence remain reproducible.

## Original baseline

The original executable baseline continues to reproduce the historical behavior, including the documented empty-gallery defect and the original security probes. Phase 3 does not rewrite `SimpleRounded/template.xsl`.

Original findings:
- SEC-01 external entity expansion;
- SEC-02 external DTD processing;
- SEC-03 external network-resource access;
- SEC-04 relative EXSLT output traversal;
- SEC-05 absolute output destinations;
- SEC-06 overwrite of existing output;
- SEC-07 unsafe homepage URL schemes;
- SEC-08 image filename traversal.

## Hardened standalone runtime

The current standalone boundary combines:

- lxml parser policy: `resolve_entities=False`, `load_dtd=False`, `no_network=True`, `huge_tree=False`, fail-fast parsing and a deny resolver;
- rejection of DOCTYPE input;
- libxslt access control denying file/network reads and network writes;
- Landlock write confinement;
- libseccomp denial of sockets and unnecessary child-process creation;
- CPU, address-space, file-size and wall-clock limits;
- a dedicated 128 MiB / 20,000-inode tmpfs generation filesystem;
- trusted-root media copying using no-follow directory-relative opens;
- normalized collision detection and local-reference validation;
- a SHA-256/size output manifest;
- durable manifest-only transfer to private persistent staging;
- final `renameat2(RENAME_NOREPLACE)` publication and fsync handling.

The security test suite requires exact structured rejection codes. Generic worker failure is not treated as a successful malicious-input rejection.

## Processor and platform inventory

The executed Phase 3 processor report records the actual runner and linked libraries. Run 240 reported:

- Ubuntu 24.04.5 LTS;
- Linux kernel 7.0.0-1020-azure;
- x86_64;
- Python 3.12.3;
- lxml 5.2.1;
- libxml2 runtime/compiled 2.9.14;
- libxslt runtime/compiled 1.1.39;
- libseccomp runtime 2.5.5;
- Landlock ABI 8.

The package-level scanner output is deduplicated by CVE for the runtime-relevant package set. Raw Trivy rows are not classified as application vulnerabilities by themselves.

Current runtime-relevant Trivy results contain no HIGH or CRITICAL finding for Python, python3-lxml, libxml2, libxslt or libseccomp. Medium/Low libxml2/libxslt findings are reconciled against Ubuntu vendor status and feature reachability by `tests/processor_security_report.py`.

The parser-policy report independently verifies DTD rejection, default parser depth protection, `huge_tree=False`, no XInclude invocation and no caller-supplied resolver interface.

## Current CVE disposition principles

Allowed dispositions are `AFFECTED`, `NOT_AFFECTED`, `VENDOR_PATCHED`, `NOT_REACHABLE`, `REQUIRES_UPDATE`, and `UNKNOWN`.

Examples recorded by the final collector:
- libxml2 issues whose published affected ranges begin after 2.9.14 are `NOT_AFFECTED`;
- xmlTextReader/SAX-context-reuse defects are `NOT_REACHABLE` from the fresh lxml `fromstring` parsing path;
- libxslt defects requiring untrusted stylesheets, `xsl:key/key()`, or EXSLT `func:result` are `NOT_REACHABLE` because the installed SimpleRounded stylesheet is trusted and does not use those features.

The CI gate fails only for a relevant unresolved HIGH/CRITICAL processor finding. This does not suppress lower-severity findings; they remain recorded in the evidence artifact.

## Browser integrity

The browser integrity lane operates on the durably published output from the production hardened pipeline, after bounded-generation teardown.

Executed run 240 used Chromium 159.0.8154.6 and verified:
- five generated HTML pages;
- zero missing local references;
- zero unsafe references;
- zero image load failures;
- zero page errors;
- zero console errors;
- zero request failures;
- nested page coverage;
- Unicode page coverage;
- original-image link coverage;
- CSS and JavaScript coverage.

Accessibility automation runs against the same durable gallery. Known accessibility issues, including narrow detail-page overflow and legacy semantic/contrast findings, remain Phase 4/5 work. Phase 3 makes no WCAG-conformance claim.

## Historical host boundary

digiKam 5.9.0 links libKF5Kipi, libxml2, libxslt and libexslt and includes the historical SimpleRounded theme/HTML Gallery components in the archived openSUSE Leap 15.0 package set.

The historical application is **not** sandboxed by the standalone worker. Legacy SEC-01 through SEC-08 therefore remain separately tracked. Package/theme discovery is not equivalent to successful host export integration.

The mandatory legacy integration lane must produce host-generated gallery evidence before the legacy boundary can be declared compatible.

## Release assessment

The hardened standalone runtime has no currently demonstrated uncontained HIGH/CRITICAL exposure in its tested threat model.

Phase 3 release status nevertheless depends on the mandatory historical-host compatibility gate and final current CI. A green standalone lane alone cannot close Phase 3.
