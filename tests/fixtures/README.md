# Baseline fixtures

`xml/base-gallery.xml` is a small, synthetic fixture using the element/attribute shape observed in the upstream `gh-pages/gallery.xml`. It is **not** a captured digiKam/KIPI export and does not prove host compatibility.

The test runner derives ten temporary scenarios from this checked-in seed: empty gallery, one image, multiple images, multiple collections, a 76-image pagination case, Unicode filenames, XML-special metadata, missing metadata, missing media resources, and relative media paths. Derived inputs and placeholder image files are created in a temporary directory and removed after the run.

No private EXIF data or real photographs are included. A real exporter fixture must be added separately, with host/plugin versions and sanitization provenance recorded.
