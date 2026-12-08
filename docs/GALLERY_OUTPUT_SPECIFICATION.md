# Gallery output specification

The original XSLT emits XHTML 1.0 Strict documents and a generated stylesheet.

| Output | Path convention |
|---|---|
| Root page | `index.html` |
| Collection overview | `{collection.fileName}/index.html` for multi-collection galleries |
| Single-collection overview | root `index.html` |
| Collection pagination | `{collection.fileName}PageN.html` |
| Image page | `{collection.fileName}/{image.full.@fileName}.html` |
| Generated CSS | `SimpleRounded/layout.css` |
| Legacy CSS | `SimpleRounded/niftyCorners.css` |
| Legacy JavaScript | `SimpleRounded/niftycube.js` |
| Media | Paths supplied by `full/@fileName` and `thumbnail/@fileName` |

The historical sample also includes full-size images and `thumb_*` resources.

## Executed output checks

The harness verified root pages, collection pages, image pages, pagination for a 76-image collection, CSS/JS references, local navigation references, thumbnail references, and relative `./` media paths. Output directories were created by the harness before the transformation.

**Confirmed empty-gallery defect:** when there are zero collections, the root page contains a `CollectionsPage2.html` link, but that file is not generated. Five repeated empty-gallery runs reproduced the dangling link.

Nested media paths were not part of the final relative-path fixture; do not infer nested-path compatibility from the `./` test.
