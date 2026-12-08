# Empty-gallery regression — original baseline

**Status:** confirmed pre-existing defect; classified as an expected failure (XFAIL), not a pass.  
**Source:** original, unchanged SimpleRounded/template.xsl blob af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a.  
**Reproduction:** tests/fixtures/xml/empty-gallery.xml transformed by libxslt on the Ubuntu 24.04 runner, five independent runs.

## Observed output

Each run successfully generated the root index.html and SimpleRounded/layout.css. The generated output also included the copied static SimpleRounded/niftyCorners.css and SimpleRounded/niftycube.js. No collection or image page is generated for the empty input.

| Assertion | Observed baseline result |
|---|---|
| Root index.html generated | PASS |
| Appropriate “no collections/images” empty state | FAIL — no empty-state message |
| No link to a nonexistent navigation page | FAIL — CollectionsPage2.html is linked but not generated |
| No invalid thumbnail references | PASS — no thumbnail elements are emitted |
| No unexpected output files | PASS — only the four expected root/static output files exist |

The known link failure was reproduced in all five repetitions. The other output fixtures did not exhibit this specific failure.

## Root cause

The stylesheet derives numberOfListPages as ceiling(numberOfCollections div thumbnailsPerPage). For zero collections, the value is zero. In collectionListPage, the navigation block is emitted whenever numberOfListPages != 1; zero therefore enters the pagination branch. On the initial page (currentPage = 0), the “Next” condition compares the current page to numberOfListPages - 1 (zero minus one), evaluates false, and emits the next-page link CollectionsPage2.html.

The recursive output condition is (currentPage + 1) < numberOfListPages. For the same empty gallery this becomes 1 < 0, evaluates false, and no CollectionsPage2.html is written. This explains the deterministic dangling link.

## CI classification

tests/run_baseline.py reports the exact CollectionsPage2.html empty-gallery failure as XFAIL (documented upstream defect). It retains the failure in output_assertion_failures and expected_output_assertion_failures, reports 45/50 assertion runs passing (90%), records 50/50 transformations successful, and reports unexpected failures separately.

Only that exact fixture + broken-reference signature is eligible for XFAIL classification. A different empty-gallery failure, an unexpected file, an invalid thumbnail, a transform error, or any other fixture assertion remains a hard failure. The known defect is not counted as a functional pass.

## Recommended correction

- **Phase 4 — HTML5 and accessibility:** define a semantic, accessible empty-gallery message and appropriate heading/content structure.
- **Phase 7 — Navigation, pagination, and gallery features:** change the pagination decision so zero collections emits no page links or recursive page references; add regression coverage for zero, one, and multiple collections.
- Preserve XSLT 1.0 and KIPI input compatibility. Validate the corrected behavior against the full original fixture set and a supported real-host fixture before release.

No stylesheet, desktop metadata, theme CSS/JavaScript, or license source was changed to obtain this classification.
