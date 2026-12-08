# Performance benchmark protocol and baseline

Compare the untouched upstream XSLT baseline with the candidate using identical fixtures, processor builds, runner images, invocation parameters, and browser versions.

## Fixed weighted score

| Metric | Weight |
|---|---:|
| Transformation execution time | 25% |
| Peak memory | 20% |
| Generated HTML/CSS bytes | 15% |
| Browser rendering performance | 20% |
| Reliability / regression rate | 20% |

The 58% objective means at least 1.58× baseline weighted engineering score under the predeclared formula. It is not a claim that one metric improves by 58%.

## Executed original baseline

Ten synthetic scenarios were run five times each on GitHub Actions Ubuntu 24.04 with `xsltproc` (libxslt 1.1.39, libxml 2.9.14, libexslt 0.8.21). Fifty transformations succeeded. Overall median wall time was 5.042 ms; overall median peak RSS was 7,614 KiB. Output assertions passed 45/50 runs due to the reproduced empty-gallery pagination link defect.

Per-fixture HTML/CSS/JS sizes, file counts, and medians are recorded in [PERFORMANCE_BASELINE.md](PERFORMANCE_BASELINE.md).

Browser rendering and real-host KIPI performance were not measured. No 58% improvement claim is made.
