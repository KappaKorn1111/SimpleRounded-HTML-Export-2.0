# Checked-in baseline fixtures

The XML files in `xml/` are synthetic and follow the element/attribute structure observed in upstream `gh-pages/gallery.xml`. They are not captured from digiKam/KIPI and do not prove host integration.

Checked-in cases cover empty gallery, single image, multiple images, multiple collections, 76-image pagination, Unicode filename, XML-special metadata, missing metadata, missing media, and relative `./` media paths.

`images/test-pattern.svg` is a small valid synthetic media fixture copied into isolated output directories for path checks. Missing-media tests intentionally omit the referenced files. The test runner uses the checked-in XML files directly.
