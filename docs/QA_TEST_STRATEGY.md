# QA test strategy and evidence

## Automated coverage

The CI workflow runs on pushes to `modernization-v2` and `compatibility-baseline-import`, pull requests targeting `modernization-v2`, and manual dispatch.

The validation job installs XML/XSLT, XHTML, and CSS tooling, sets up Node.js 22, invokes `bash scripts/validate.sh`, and uploads `artifacts/baseline-report.json` when produced.

Ten checked-in synthetic XML fixtures cover empty, one-image, multiple-image, multi-collection, 76-image pagination, Unicode, special metadata, missing metadata, missing media, and relative `./` paths. A valid SVG test asset is used for media path checks. Each scenario is transformed five times.

Assertions cover XML parsing, parameter names/types/defaults, stylesheet execution, independent EXSLT capability, output file existence, page/pagination naming, local links/resources, alt attributes, generated XHTML/CSS parsing, metadata escaping, and controlled security probes.

## Latest CI result

Run [48091354404](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48091354404) completed with failure (expected gate behavior): 50/50 transformations succeeded, but five empty-gallery output assertions failed because `CollectionsPage2.html` is linked but absent. Generated XHTML/CSS parsing and all other fixture assertions passed. The baseline JSON artifact was uploaded (artifact ID `16182276397`).

The earlier `Permission denied` failure is resolved by explicit Bash invocation. The current nonzero result is a genuine output assertion, not a script launch failure.

## Not covered

- Actual digiKam/KIPI host integration and theme discovery.
- Browser rendering, keyboard-only interaction, screen-reader testing, focus behavior, or responsive screenshots.
- Real image decoding and image quality.
- Large-scale 1k/5k galleries, resource exhaustion, and concurrency.
- Full dependency vulnerability scanning.
- Full WCAG 2.2 AA conformance.

Synthetic fixtures must remain labeled synthetic. Do not report unavailable integration/manual tests as passes.
