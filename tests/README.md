# Baseline and regression tests

## Fixture provenance

Ten XML scenarios are checked in under `tests/fixtures/xml/`. They are synthetic and follow the element/attribute shape observed in the upstream `gh-pages/gallery.xml` sample. They are not captured from digiKam/KIPI. `tests/fixtures/images/test-pattern.svg` is a valid synthetic media asset copied into isolated output roots. The missing-media fixture intentionally references absent resources.

The checked-in scenarios cover:

1. empty gallery;
2. one image;
3. multiple images;
4. multiple collections;
5. 76 images with pagination;
6. Unicode filename;
7. XML-special metadata;
8. missing metadata;
9. missing image resources;
10. relative `./` media paths.

Each scenario executes five times against the original, unmodified `SimpleRounded/template.xsl`.

## Assertions

The runner checks generated root and collection pages, image-page paths, pagination pages, CSS/JS references, image and thumbnail references, relative links, alt attributes, generated XHTML/CSS parsing, metadata escaping, and controlled security probes. The empty-gallery scenario currently fails because the generated root page contains a link to nonexistent `CollectionsPage2.html`. This is recorded as a baseline defect and causes CI to fail.

The missing-media fixture checks that the exporter preserves the expected references; it does not treat the intentionally absent media files as a broken page-generation result.

## Host compatibility

No actual digiKam/KIPI runtime is installed in GitHub Actions. These tests are standalone libxslt tests using synthetic exporter-shaped XML and explicit command-line parameters. They are not an integration test and must not be described as one.

When an actual supported host becomes available, add sanitized real exporter fixtures, version metadata, and a separately labeled host integration test. Do not replace or mislabel the synthetic fixture.
