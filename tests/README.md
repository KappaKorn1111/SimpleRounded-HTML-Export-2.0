# Regression test fixtures

Place anonymized, representative KIPI XML input documents here once obtained from the supported Digikam/KIPI host. Do not invent fixtures and describe them as captured host output.

Required cases before stylesheet modernization:

- one collection with fewer images than the page limit;
- one collection spanning multiple thumbnail pages;
- multiple collections spanning collection-list pages;
- first/last image navigation and optional original image metadata;
- empty/missing descriptions and nested relative media paths.

For each real fixture, record the supported KIPI/libxslt version and expected output paths. Add automated comparisons of generated filenames, image references, collection links, and previous/next/page-number navigation. Until fixtures are committed, there are no transformation regression tests, and CI reports that limitation explicitly.
