# Compatibility assessment

## Verified standalone compatibility

The original, unmodified stylesheet executes under:
- Ubuntu 24.04 GitHub Actions runner
- xsltproc
- libxml 2.9.14
- libxslt 1.1.39
- libexslt 0.8.21

XML/XSLT parsing passed, and an independent exsl:document capability probe generated a secondary file. Fifty of fifty transformations completed across ten synthetic fixture scenarios with five repeats each.

## Regression result

Forty-five of fifty generated-output assertion runs passed (90%). The five remaining failures are the exact empty-gallery dangling CollectionsPage2.html reference, documented and classified as XFAIL. Zero unexpected fixture assertion failures were recorded. The XFAILs remain present in the JSON report and are not counted as passes. Any different assertion failure remains a hard CI failure.

The expected failure is original baseline behavior and is not caused by a stylesheet change or test harness alteration.

## KIPI/digiKam integration

The real digiKam/KIPI exporter was not available in the validation environment. The XML fixtures are synthetic but shaped after the historical upstream gh-pages/gallery.xml. Parameters are passed directly to xsltproc. This is not a real host integration test.

The official digiKam release history indicates KIPI was dropped from digiKam 6.0 and digiKam 5.9.0 was the last KIPI-capable release. The compatibility host target therefore needs to be a legacy digiKam/KIPI environment rather than a current digiKam release.

Unverified:
- Theme discovery and install path in the real plugin.
- Actual plugin UI metadata and preview loading.
- Actual exporter parameter/localization injection.
- XML fidelity from a real host export.
- Host-created output directories, media copying and EXSLT behavior.
- End-to-end gallery generation from the KIPI export dialog.

See KIPI_INTEGRATION_STATUS.md. No end-to-end KIPI compatibility claim is made.

## Security and accessibility boundary

Security tests reproduce local external entity expansion, network entity retrieval without network restrictions, EXSLT relative/absolute destination control, existing-file overwrite and unvalidated URL schemes. The tests also show --nonet blocks a loopback network entity request but does not block local file entity reads. These are open baseline findings, not fixes.

The browser audit records missing lang, unnamed thumbnail links, contrast failures and narrow viewport detail-page overflow. Keyboard tab/reverse navigation and Enter activation passed in the final captured browser run. Human screen-reader testing and cross-browser testing remain unexecuted.

## CI decision

Run 48111184110 (commit ca27ab4...) completed all currently configured steps successfully. The baseline report says PASS_WITH_KNOWN_DEFECT; it contains five XFAILs and no unexpected assertion failures. Successful workflow execution means the test harness ran and classified the documented baseline defect. It does not mean the original gallery passes every functional/a11y/security requirement.

## Decision

Standalone XSLT 1.0/EXSLT execution is verified for the tested toolchain. Real KIPI host compatibility remains environment-blocked. The original compatibility-critical source remains unchanged.
