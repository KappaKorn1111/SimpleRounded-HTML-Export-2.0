# Performance benchmark protocol

Compare the untouched upstream XSLT baseline with the candidate using identical fixtures, processor builds, runner images, invocation parameters, and browser versions.

## Measurements

Record wall-clock transformation duration (warm and cold runs), peak resident memory, total generated HTML/CSS bytes, generated file count, output-path manifest, browser rendering duration, and functional success/regression counts.

## Fixed weighted score

| Metric | Weight |
|---|---:|
| Transformation execution time | 25% |
| Peak memory | 20% |
| Generated HTML/CSS bytes | 15% |
| Browser rendering performance | 20% |
| Reliability / regression rate | 20% |

Publish raw baseline and candidate values, sample counts, runner and tool versions, metric normalization, and the aggregate formula. For resource metrics, lower is better; reliability is the share of fixture runs with all required output assertions passing. Missing outputs or failed compatibility assertions block release regardless of aggregate score.

The 58% objective means at least 1.58× baseline weighted engineering score under the predeclared scoring formula. It is not a claim that one metric improves by 58%. Do not claim achievement until measurements have actually been run.
