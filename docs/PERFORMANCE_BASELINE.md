# Original performance baseline

**Source under test:** original, unmodified SimpleRounded/template.xsl.  
**Runner:** GitHub Actions ubuntu-24.04.  
**Processor:** xsltproc, libxml 2.9.14, libxslt 1.1.39, libexslt 0.8.21.  
**Method:** five transformations per each of ten synthetic XML scenarios (50 total). Python perf_counter measures transformation wall time; GNU /usr/bin/time records peak RSS in KiB. Generated file count, HTML bytes, CSS bytes and bundled JavaScript bytes are recorded separately.

## Latest completed baseline sample

Run 48111184110 (run number 84), commit ca27ab4c604743d3df45821a12a37ccc6270f307:

| Metric | Result |
|---|---:|
| Transformation invocations | 50 / 50 |
| Transformation execution success | 100% |
| Median wall time, pooled samples | 0.003442 s (3.442 ms) |
| Median peak RSS, pooled samples | 7,768 KiB |
| Output assertion passes | 45 / 50 |
| Output assertion success rate | 90% |
| Expected failures | 5 — empty-gallery dangling CollectionsPage2.html |
| Unexpected assertion failures | 0 |
| Generated XHTML and CSS parser errors | 0 in the tested outputs |

The baseline harness reports PASS_WITH_KNOWN_DEFECT. This status means all transformations ran, there were no unexpected failures, and the five exact empty-gallery failures were explicitly classified as XFAIL. It does not count those assertions as passed.

## Per-fixture measurements

Medians from the same latest run, five repetitions per fixture:

| Fixture | Median time (s) | Median peak RSS (KiB) | Files | HTML files | HTML bytes | CSS bytes | JS bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Empty gallery | 0.003419 | 7,760 | 4 | 1 | 1,888 | 1,490 | 9,179 |
| Single image | 0.003312 | 7,732 | 7 | 2 | 3,846 | 1,493 | 9,179 |
| Multiple images (4) | 0.003645 | 7,716 | 16 | 5 | 10,293 | 1,493 | 9,179 |
| Multiple collections (2) | 0.003933 | 7,892 | 21 | 8 | 16,331 | 1,493 | 9,179 |
| Large pagination (76) | 0.009708 | 8,392 | 237 | 82 | 175,686 | 1,493 | 9,179 |
| Unicode filenames | 0.003253 | 7,772 | 7 | 2 | 3,870 | 1,493 | 9,179 |
| Special metadata | 0.003465 | 7,716 | 7 | 2 | 3,927 | 1,493 | 9,179 |
| Missing metadata | 0.003413 | 7,760 | 7 | 2 | 3,863 | 1,493 | 9,179 |
| Missing media | 0.003279 | 7,820 | 5 | 2 | 3,906 | 1,493 | 9,179 |
| Relative ./ paths | 0.003378 | 7,768 | 10 | 3 | 6,046 | 1,493 | 9,179 |

## Bounded security/stress measurements

The separate controlled security suite includes synthetic 1k and 5k image galleries under 60-second CPU, 512 MiB address-space, 64 MiB per-output-file and 120-second wall-clock limits. The most recent fully downloaded security report before the Trivy workflow change recorded:

| Synthetic input | Wall time | Peak RSS | Generated HTML files | Total HTML bytes | Result |
|---:|---:|---:|---:|---:|---|
| 1,000 images | 0.21610 s | 12,892 KiB | 1,014 | 2,207,041 | Success |
| 5,000 images | 4.11013 s | 34,452 KiB | 5,067 | 11,209,727 | Success |

These are bounded synthetic stress probes, not a claim of exhaustive resource-exhaustion resistance. Recheck the security report artifact for the final CI run, as hosted-runner timings vary.

## Interpretation and constraints

- Transformation success and output assertion success are separate metrics. The 50/50 transformations do not imply 50/50 correct galleries.
- Hosted-runner CPU scheduling and memory accounting introduce variation. Earlier samples ranged around 3–5 ms median and 7.5–7.8 MiB peak RSS.
- The checked-in fixtures are synthetic and are not actual KIPI exporter output.
- No browser rendering performance baseline or real KIPI execution baseline exists.
- No 58% improvement has been measured. Candidate and baseline runs must use identical fixtures, tool versions, runner images, command parameters, and assertion policy.
