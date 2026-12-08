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

## Original baseline

The original stylesheet completed 50/50 transformations over ten synthetic XML scenarios, five repetitions each. Output assertion success was 45/50 (90%); the remaining five exact empty-gallery CollectionsPage2.html failures are XFAIL.

Latest raw-sample run 48115170574 / artifact 16193730629 recorded:
- Pooled median wall time: 3.063 ms.
- Pooled median peak RSS: 7,730 KiB.
- Transformation success: 100%.
- Output assertion success: 90%.
- Five expected failures; zero unexpected failures.
- Raw timing, RSS, output file/byte counts, and per-run assertion status are retained in baseline-report.json.

The separate bounded stress test recorded:
- 1,000 images: 0.21127 s, 12,916 KiB peak RSS.
- 5,000 images: 4.09195 s, 34,220 KiB peak RSS.

The stress figures are not pooled into the 50-run median.

## Measurement rules

- Compare original and candidate with identical fixtures, processor versions, runner image, command parameters and output assertion definitions.
- Publish raw samples, medians, sample counts, tool versions, output manifests and uncertainty.
- Keep transformation completion separate from functional output correctness.
- Use a defined, repeatable browser rendering timing protocol for the browser metric.
- A reliability regression blocks release regardless of a weighted score.
- Do not claim the 58% target until all five metrics are measured and the predeclared aggregate formula produces at least 1.58×.
- Do not compare synthetic baseline inputs to actual KIPI output and call them like-for-like.
