# Original performance baseline

**Source under test:** original, unmodified `SimpleRounded/template.xsl`.  
**Runner:** GitHub Actions `ubuntu-24.04`.  
**Processor:** `xsltproc`, libxslt 1.1.39, libxml 2.9.14, libexslt 0.8.21.  
**Method:** five repeated transformations per synthetic scenario; 50 successful transformation invocations. Wall time uses Python `perf_counter`; peak RSS uses GNU `/usr/bin/time`.

## Aggregate

| Metric | Observed |
|---|---:|
| Transformation invocations | 50 / 50 successful |
| Transformation success rate | 100% |
| Overall median wall time | 0.005042 s |
| Overall median peak RSS | 7,614 KiB |
| Output assertion result | 45 / 50 runs passed (90%) |
| Output assertion failure | Empty gallery: dangling `CollectionsPage2.html` link |

## Per-fixture medians and output sizes

| Fixture | Median time (s) | Median peak RSS (KiB) | Files | HTML files | HTML bytes | Generated CSS bytes | JS bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| Empty gallery | 0.004774 | 7,524 | 4 | 1 | 1,888 | 1,490 | 9,179 |
| Single image | 0.005132 | 7,640 | 7 | 2 | 3,846 | 1,493 | 9,179 |
| Multiple images (4) | 0.005142 | 7,624 | 16 | 5 | 10,293 | 1,493 | 9,179 |
| Multiple collections (2) | 0.005777 | 7,764 | 21 | 8 | 16,331 | 1,493 | 9,179 |
| Large pagination (76) | 0.017718 | 8,212 | 237 | 82 | 175,686 | 1,493 | 9,179 |
| Unicode filename | 0.004894 | 7,620 | 7 | 2 | 3,870 | 1,493 | 9,179 |
| Special metadata | 0.005114 | 7,508 | 7 | 2 | 3,927 | 1,493 | 9,179 |
| Missing metadata | 0.004802 | 7,604 | 7 | 2 | 3,863 | 1,493 | 9,179 |
| Missing media | 0.004642 | 7,608 | 5 | 2 | 3,906 | 1,493 | 9,179 |
| Relative `./` media paths | 0.004573 | 7,612 | 10 | 3 | 6,046 | 1,493 | 9,179 |

File counts include generated HTML/CSS and copied static theme/media resources in the fixture output directory.

## Limits

These measurements characterize small synthetic fixtures on one hosted runner. They are not representative production capacity figures. Browser rendering, cold/warm cache distinctions, 1k/5k-image galleries, and real KIPI exports were not measured. Do not compare candidate performance to this baseline until the same fixtures, runner, processor, and assertions are used.
