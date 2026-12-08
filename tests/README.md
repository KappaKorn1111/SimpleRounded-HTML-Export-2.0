# Baseline and regression tests

## Fixture provenance

`fixtures/xml/base-gallery.xml` is synthetic. Its element and attribute structure is based on the upstream `gh-pages/gallery.xml` sample. It is not captured from digiKam/KIPI. `fixtures/manifest.json` records the ten generated scenarios.

The runner derives these scenarios in a temporary directory:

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

The runner checks generated root and collection pages, image-page paths, pagination pages, CSS/JS references, image and thumbnail references, relative links, alt attributes, XHTML parsing, generated CSS parsing, metadata escaping, and output file counts. The empty-gallery scenario currently fails because the generated root page contains a link to nonexistent `CollectionsPage2.html`. This is recorded as a baseline defect and causes CI to fail.

The missing-media fixture intentionally has absent image resources. The test checks that the exporter preserves the expected references; it does not treat the intentionally absent media files as a broken page-generation result.

## Host compatibility

No actual digiKam/KIPI runtime is installed in GitHub Actions. These tests are standalone libxslt tests using synthetic exporter-shaped XML and explicit command-line parameters. They are not an integration test and must not be described as one.

When an actual supported host becomes available, add sanitized real exporter fixtures, version metadata, and a separately labeled host integration test. Do not replace or mislabel the synthetic fixture.
