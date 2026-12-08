# Improvement measurement methodology

## Aggregate objective

The target remains at least a 1.58× weighted engineering score relative to the original baseline (a 58% improvement). This is an objective, not an achieved result.

| Metric | Weight |
|---|---:|
| Transformation execution time | 25% |
| Peak memory | 20% |
| Generated HTML/CSS bytes | 15% |
| Browser rendering performance | 20% |
| Reliability / regression rate | 20% |

For resource metrics, a lower value is better. Reliability is the proportion of required output assertion groups that pass. A known expected baseline defect remains visible and is not relabelled as a pass.

## Latest original baseline

Run 48116763184 (run number 151), artifact ID 16191928274:
- 50/50 successful transformations.
- 45/50 output assertion groups passed (90%).
- Five exact empty-gallery failures are XFAIL; zero unexpected assertion failures.
- Pooled median wall time: 4.965 ms.
- Pooled median peak RSS: 7,618 KiB.
- Per-fixture timing, RSS, generated file counts, output bytes and assertion statuses are retained in baseline-report.json.

Separate bounded stress values:
- 1,000 images: 0.38740 s, 12,656 KiB peak RSS.
- 5,000 images: 7.07622 s, 34,056 KiB peak RSS.

Stress figures are not pooled into the 50-run benchmark median.

## Measurement rules

- Compare original and candidate with identical fixtures, processor versions, runner image, command parameters and output assertion definitions.
- Publish raw samples, medians, sample counts, tool versions, output manifests and uncertainty.
- Keep transformation completion separate from functional output correctness.
- Use a defined, repeatable browser rendering timing protocol for the browser metric.
- Reliability regression blocks release regardless of a weighted score.
- Do not claim the 58% target until all five metrics are measured and the predeclared aggregate formula produces at least 1.58×.
- Do not compare synthetic baseline inputs to actual KIPI output and call them like-for-like.
