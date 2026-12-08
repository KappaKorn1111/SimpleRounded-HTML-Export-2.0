# Checked-in baseline fixtures

The ten XML files in xml/ are synthetic and follow the element/attribute structure observed in the historical upstream gh-pages/gallery.xml sample. They are not captured from digiKam/KIPI and do not prove host integration.

Scenarios:
- empty gallery;
- single image;
- multiple images;
- multiple collections;
- 76-image pagination;
- Unicode filename;
- XML-special metadata;
- missing metadata;
- missing media;
- relative ./ media paths.

images/test-pattern.svg is a small valid synthetic asset used for local resource/path assertions. Missing-media tests intentionally omit resources. The runner uses checked-in XML files directly and prepares isolated output directories.

The empty-gallery case is retained as a required regression input. The original template emits a dangling CollectionsPage2.html link; this is classified as XFAIL and documented in docs/EMPTY_GALLERY_REGRESSION.md. The fixture is not removed or altered to hide the behavior.
