# Improvement measurement methodology

## Agreed aggregate objective

The target remains at least a 1.58× weighted engineering score relative to the original baseline (a 58% improvement). It is an objective, not an observed achievement.

| Metric | Weight |
|---|---:|
| Transformation execution time | 25% |
| Peak memory | 20% |
| Generated HTML/CSS bytes | 15% |
| Browser rendering performance | 20% |
| Reliability / regression rate | 20% |

Lower resource consumption is better. Reliability is measured by the proportion of fixture runs meeting the required output assertions. A known, explicitly expected baseline failure remains visible and must not be relabeled as a pass.

## Baseline evidence

The original, unmodified stylesheet completed 50/50 transformation invocations over ten synthetic XML scenarios and five repetitions. Only 45/50 required output-assertion runs passed (90%); the other five are the exact empty-gallery dangling CollectionsPage2.html XFAILs.

The most recent downloaded pooled baseline sample (run 48111184110) measured:
- Median wall time: 3.442 ms.
- Median peak RSS: 7,768 KiB.
- 45/50 output assertion passes, 5 XFAIL, 0 unexpected failures.
- Browser accessibility results are available, but no browser-rendering timing baseline or real KIPI performance sample exists.

A bounded security stress sample recorded 1,000 images in 0.216 s / 12,892 KiB and 5,000 images in 4.110 s / 34,452 KiB, on a hosted Ubuntu runner with resource limits. These stress values are not the 50-run benchmark and must not be mixed into its aggregate median.

## Measurement rules

- Compare the unchanged original and modernization candidate using identical input fixtures, processor versions, runner image, invocation parameters, output manifests and assertion definitions.
- Publish raw values, medians, sample counts, tool versions, file/output sizes, normalization method and uncertainty.
- Keep transformation execution success separate from output-correctness success.
- Browser performance requires a defined automated timing protocol on the same browser and runner.
- The reliability score must account for known failures and unanticipated failures; any regression in required behavior blocks release regardless of the weighted score.
- Do not claim the 58% target until all five metrics are measured and the predeclared aggregate formula produces at least 1.58×.
