# Phase 3 paired performance baseline

Phase 3 compares three modes in one GitHub Actions Ubuntu 24.04 job using the same generated XML/media inputs and processor installation:

- **A — original**: `SimpleRounded/template.xsl` with `xsltproc --nonet`.
- **B — hardened theme**: `SimpleRounded/template-hardened.xsl` with the same `xsltproc --nonet` invocation.
- **C — secured durable export**: bounded worker, tmpfs quota, trusted media copy, manifest validation and fsynced persistent publication.

The benchmark uses 1, 76, 1,000 and 5,000-image workloads. Wall time is measured with `time.perf_counter()`; GNU `/usr/bin/time` is retained for peak RSS. Small/normal workloads use five repetitions; 1,000/5,000 use three.

## Current executed evidence

GitHub Actions run 240 (`1e0297b8740968044eb61feed73ae24636676df2`) completed the benchmark with 100% execution and functional success for A, B and C at every workload.

For the 5,000-image workload:

| Mode | Median wall time | Median peak RSS | Generated files | Output bytes |
|---|---:|---:|---:|---:|
| A original | 4.7093 s | 120,844 KiB | 5,337 | 16,468,439 |
| B hardened | 4.7401 s | 121,044 KiB | 5,337 | 17,183,195 |
| C secured durable | 23.4542 s | 141,368 KiB | 15,338 | 22,189,761 |

The aggregate median ratios across all four workloads in that run were:

- original/hardened transformation time: **1.0231x**;
- original/hardened peak RSS: **0.9996x**;
- original/hardened HTML/CSS bytes: **0.9519x**;
- hardened/original functional reliability: **1.0x**;
- secured durable runtime / hardened transformation wall time: **18.14x**.

The end-to-end secure runtime is intentionally not interpreted as a transformation optimization: it includes process isolation, media I/O, hashing, quota enforcement, fsync and durable publication.

## Browser performance component

The same run used Chromium 159.0.8154.6 and 12 alternating repetitions over five equivalent pages.

- Original median load + one animation frame: **24.772 ms**.
- Hardened median: **25.224 ms**.
- Original/hardened ratio: **0.9821x**.

## 58% project objective

The predeclared weighted engineering score uses:

- transformation time 25%;
- peak memory 20%;
- HTML/CSS bytes 15%;
- browser rendering 20%;
- reliability 20%.

Run 240 produced a weighted engineering score of **0.9949x** against the **1.58x** objective. Therefore the 58% objective is **NOT ACHIEVED**.

Phase 3 does not reinterpret this result. The target is tracked as an engineering objective; regression-suite reliability remains the independent release condition described by the project metric policy.

## Measurement limitations

- Hosted-runner hardware is shared infrastructure; results are suitable for paired within-job comparison, not absolute workstation predictions.
- `RLIMIT_AS=512 MiB` is an enforced virtual-address-space limit for the secured worker, not a measured VAS peak.
- Peak RSS is measured at process-command level by GNU time.
- The final Phase 3 candidate must rerun the benchmark; this document must be reconciled if final measurements materially differ.
