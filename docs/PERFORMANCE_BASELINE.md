# Original performance baseline

**Source:** original, unmodified SimpleRounded/template.xsl.  
**Runner:** GitHub Actions ubuntu-24.04.  
**Processor:** xsltproc, libxml 2.9.14, libxslt 1.1.39, libexslt 0.8.21.  
**Method:** five transformations for each of ten synthetic scenarios (50 total). Python perf_counter records wall time; GNU /usr/bin/time records peak RSS in KiB. Per-run output file count and HTML bytes are retained in baseline-report.json.

## Latest raw-sample benchmark

Run 48115170574 (run number 134), artifact ID 16193730629:

| Metric | Result |
|---|---:|
| Transformation invocations | 50 / 50 |
| Transformation execution success | 100% |
| Pooled median wall time | 0.003063 s (3.063 ms) |
| Pooled median peak RSS | 7,730 KiB |
| Output assertion passes | 45 / 50 |
| Output assertion success rate | 90% |
| Expected failures | 5 — empty-gallery dangling CollectionsPage2.html |
| Unexpected assertion failures | 0 |
| Per-run PASS/XFAIL status | Retained for all 50 invocations |
| Generated XHTML/CSS parser errors | 0 in the tested outputs |

The suite status is PASS_WITH_KNOWN_DEFECT. Transformation execution and output correctness are separate metrics. The five expected failures are preserved in both failure lists and are not counted as passed assertions.

## Per-fixture medians

Five repetitions per fixture on the same run:

| Fixture | Median time (ms) | Median peak RSS (KiB) | Files | HTML files | HTML bytes |
|---|---:|---:|---:|---:|---:|
| Empty gallery | 2.967 | 7,724 | 4 | 1 | 1,888 |
| Single image | 3.040 | 7,676 | 7 | 2 | 3,846 |
| Multiple images (4) | 3.260 | 7,716 | 16 | 5 | 10,293 |
| Multiple collections (2) | 3.460 | 7,872 | 21 | 8 | 16,331 |
| Large pagination (76) | 8.992 | 8,324 | 237 | 82 | 175,686 |
| Unicode filenames | 3.067 | 7,756 | 7 | 2 | 3,870 |
| Special metadata | 3.034 | 7,684 | 7 | 2 | 3,927 |
| Missing metadata | 3.014 | 7,704 | 7 | 2 | 3,863 |
| Missing media | 3.034 | 7,716 | 5 | 2 | 3,906 |
| Relative ./ media paths | 3.118 | 7,704 | 10 | 3 | 6,046 |

Static generated assets were 1,490–1,493 bytes for layout.css and 9,179 bytes for niftycube.js in the sample output. Per-run records include exact byte counts and output manifests.

## Bounded security/stress tests

The security suite separately generated 1,000-image and 5,000-image synthetic galleries under 60-second CPU, 512 MiB address-space, 64 MiB per-file and 120-second wall-clock limits.

| Input | Wall time | Peak RSS | HTML files | HTML bytes | Result |
|---:|---:|---:|---:|---:|---|
| 1,000 images | 0.21127 s | 12,916 KiB | 1,014 | 2,207,041 | Success within limits |
| 5,000 images | 4.09195 s | 34,220 KiB | 5,067 | 11,209,727 | Success within limits |

These bounded synthetic probes do not prove resistance to arbitrary resource-exhaustion input.

## Interpretation and constraints

- 50/50 successful transformations do not imply 50/50 correct outputs: only 45/50 output assertion groups passed.
- Hosted-runner scheduling and memory accounting vary. The baseline is a reproducible sample, not a universal latency guarantee.
- Inputs are synthetic, not actual digiKam/KIPI exporter outputs.
- No browser rendering timing baseline or real-host performance measurement was made.
- No 58% improvement has been measured. The target and comparison methodology are defined in IMPROVEMENT_METRICS.md.
