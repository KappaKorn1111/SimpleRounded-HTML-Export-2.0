# Original performance baseline

**Source:** original, unmodified SimpleRounded/template.xsl.  
**Runner:** GitHub Actions ubuntu-24.04.  
**Processor:** xsltproc, libxml 2.9.14, libxslt 1.1.39, libexslt 0.8.21.  
**Method:** five transformations for each of ten synthetic scenarios (50 total). Python perf_counter records wall time; GNU /usr/bin/time records peak RSS in KiB. Per-run output file/byte counts and PASS/XFAIL status are retained in baseline-report.json.

## Latest completed raw-sample benchmark

Run 48116763184 (run number 151), artifact ID 16191928274:

| Metric | Result |
|---|---:|
| Transformation invocations | 50 / 50 |
| Transformation execution success | 100% |
| Pooled median wall time | 0.004965 s (4.965 ms) |
| Pooled median peak RSS | 7,618 KiB |
| Output assertion passes | 45 / 50 |
| Output assertion success rate | 90% |
| Expected failures | 5 — empty-gallery dangling CollectionsPage2.html |
| Unexpected assertion failures | 0 |
| Per-run PASS/XFAIL status | Retained for all 50 invocations |
| Generated XHTML/CSS parser errors | 0 in tested outputs |

The suite status is PASS_WITH_KNOWN_DEFECT. Transformation execution and output correctness are separate metrics. The five expected failures are retained in the failure lists and are not counted as passes.

## Per-fixture medians

Five repetitions per fixture on the same run:

| Fixture | Median time (ms) | Median peak RSS (KiB) | Files | HTML files | HTML bytes |
|---|---:|---:|---:|---:|---:|
| Empty gallery | 4.955 | 7,584 | 4 | 1 | 1,888 |
| Single image | 4.644 | 7,576 | 7 | 2 | 3,846 |
| Multiple images (4) | 5.603 | 7,624 | 16 | 5 | 10,293 |
| Multiple collections (2) | 6.181 | 7,724 | 21 | 8 | 16,331 |
| Large pagination (76) | 17.906 | 8,180 | 237 | 82 | 175,686 |
| Unicode filenames | 4.791 | 7,620 | 7 | 2 | 3,870 |
| Special metadata | 4.882 | 7,632 | 7 | 2 | 3,927 |
| Missing metadata | 4.840 | 7,576 | 7 | 2 | 3,863 |
| Missing media | 4.913 | 7,580 | 5 | 2 | 3,906 |
| Relative ./ media paths | 5.142 | 7,616 | 10 | 3 | 6,046 |

Generated static assets measured approximately 1,490–1,493 bytes for layout.css and 9,179 bytes for niftycube.js. Raw per-run samples and file manifests are in the artifact.

## Bounded security/stress tests

The controlled security suite separately generated 1,000-image and 5,000-image synthetic galleries under 60-second CPU, 512 MiB address-space, 64 MiB per-file and 120-second wall-clock limits.

| Input | Wall time | Peak RSS | HTML files | HTML bytes | Result |
|---:|---:|---:|---:|---:|---|
| 1,000 images | 0.38740 s | 12,656 KiB | 1,014 | 2,207,041 | Success within limits |
| 5,000 images | 7.07622 s | 34,056 KiB | 5,067 | 11,209,727 | Success within limits |

These bounded synthetic probes do not prove resistance to arbitrary resource-exhaustion inputs.

## Interpretation and constraints

- 50/50 successful transformations do not imply 50/50 correct outputs: only 45/50 output assertion groups passed.
- Hosted-runner scheduling and memory accounting vary. The values are a reproducible sample, not universal latency guarantees.
- Inputs are synthetic, not actual digiKam/KIPI exporter outputs.
- No browser-rendering timing baseline or real-host performance measurement was made.
- No 58% improvement has been measured. The objective and comparison methodology are defined in IMPROVEMENT_METRICS.md.
