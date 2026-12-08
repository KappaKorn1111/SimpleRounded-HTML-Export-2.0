# Gallery output specification

The original XSLT emits XHTML 1.0 Strict documents and a generated stylesheet.

| Output | Path convention |
|---|---|
| Root page | index.html |
| Collection overview | {collection.fileName}/index.html for multi-collection galleries |
| Single-collection overview | root index.html |
| Collection pagination | {collection.fileName}PageN.html |
| Image page | {collection.fileName}/{image.full.@fileName}.html |
| Generated CSS | SimpleRounded/layout.css |
| Legacy CSS | SimpleRounded/niftyCorners.css |
| Legacy JavaScript | SimpleRounded/niftycube.js |
| Media | Paths supplied by full/@fileName and thumbnail/@fileName |

The historical sample also includes full-size image and thumb_* media resources.

## Executed output checks

Ten synthetic input fixtures were each transformed five times. Assertions cover root pages, collection pages, image pages, 76-image pagination, CSS/JS references, local links, thumbnail references, generated XHTML/CSS parsing, metadata escaping and ./ relative media paths. The harness prepares output directories before transformation.

## Empty-gallery expected failure

The original empty-gallery input generates index.html, layout.css and the copied legacy static assets. The page contains no empty-state message and includes a dangling CollectionsPage2.html link. No invalid thumbnail links or unexpected files are produced. This is classified as five explicitly reported XFAILs, not a functional pass. See EMPTY_GALLERY_REGRESSION.md.

## Known input shape boundary

The historical upstream gh-pages/gallery.xml sample was inspected. Its image description element is a sibling of full, while the original stylesheet reads full/description for thumbnail alt. This is why the generated thumbnails have an empty alt value for the historical sample structure. The fixture suite intentionally preserves the historical exporter-shaped structure.

Nested media paths beyond the tested ./ relative-path variant were not verified. Actual KIPI exporter XML and media copy behavior remain unverified.
