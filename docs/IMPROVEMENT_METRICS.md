# Improvement measurement methodology

The agreed aggregate score weights remain:

| Metric | Weight |
|---|---:|
| Transformation execution time | 25% |
| Peak memory | 20% |
| Generated HTML/CSS bytes | 15% |
| Browser rendering performance | 20% |
| Reliability / regression rate | 20% |

The objective is at least a 1.58× weighted engineering score relative to the original baseline (the agreed 58% improvement target). Lower resource consumption is better; reliability is measured by the proportion of fixture runs that satisfy all required output assertions.

## Baseline evidence

The original stylesheet has 50/50 successful transformation invocations across ten synthetic fixtures and five repetitions. Output assertions passed 45/50 runs because the empty-gallery fixture generated a dangling pagination link. Overall median transformation time was 5.042 ms and median peak RSS was 7,614 KiB on the documented runner/toolchain.

Browser rendering performance has no baseline measurement. Real KIPI fixture performance has no baseline measurement. The aggregate score therefore cannot yet be computed.

## Rules

- Compare original and candidate using identical fixture inputs, processor versions, runner images, invocation parameters, and output assertions.
- Publish raw values, medians, sample counts, tool versions, output manifests, and normalization formula.
- A compatibility regression or failed required output assertion blocks release regardless of weighted score.
- Do not claim 58% achievement until all five metrics are measurable and the predeclared aggregate formula is applied.
