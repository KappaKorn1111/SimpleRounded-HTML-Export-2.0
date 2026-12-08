# Compatibility assessment

## Verified standalone compatibility

The original, unmodified stylesheet executed under:

- Ubuntu 24.04 GitHub Actions runner
- `xsltproc`
- libxslt 1.1.39
- libxml 2.9.14
- libexslt 0.8.21

An independent `exsl:document` probe passed. The original stylesheet completed 50 transformations across ten synthetic fixture scenarios (five repetitions each): 50/50 transformation invocations succeeded.

## Regression result

Generated-output assertions passed for single-image, multiple-image, multiple-collection, 76-image pagination, Unicode filename, special metadata, missing metadata, missing-media, and relative `./` media-path scenarios.

The empty-gallery case failed five of five times because the root page linked to nonexistent `CollectionsPage2.html`. This is an original-baseline behavior, not a change introduced by the harness. CI correctly exits nonzero.

## KIPI/digiKam integration

No compatible digiKam/KIPI runtime was available on the runner. Fixtures are synthetic and based on the element/attribute shape in the upstream `gh-pages/gallery.xml`; parameters are supplied directly to `xsltproc`. This is not host integration.

Unverified: theme discovery, exporter XML fidelity, actual host parameter injection/defaults, host output directory preparation, supported host versions, and UI behavior.

## Decision

Standalone XSLT 1.0 and EXSLT execution is demonstrated for the tested toolchain. Full original digiKam/KIPI compatibility is not yet demonstrated. The source baseline remains unchanged.
