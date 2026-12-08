# SimpleRounded HTML Export 2.0

Modernization is developed on `modernization-v2`; the imported original source and Phase 1 verification work are currently carried on `compatibility-baseline-import` pending PR #1.

The original theme is preserved as an unmodified compatibility baseline. The executable verification harness uses the original XSLT 1.0 stylesheet and libxslt/EXSLT. See:

- [Compatibility baseline](docs/compatibility-baseline.md)
- [Phase 1 reconciliation](docs/PHASE_1_RECONCILIATION.md)
- [Development setup](docs/development.md)
- [Test strategy and fixture policy](docs/QA_TEST_STRATEGY.md)
- [Performance baseline](docs/PERFORMANCE_BASELINE.md)
- [Security audit](docs/SECURITY_AUDIT.md)

Run the current validation harness from the repository root:

```sh
bash scripts/validate.sh
```

The harness executes ten checked-in synthetic XML fixtures against the original stylesheet, validates generated output references, captures repeated performance measurements, and runs controlled security probes. Synthetic fixtures are not actual digiKam/KIPI exports.

**Phase 1 gate:** PASS — the Revision 2 audit is complete. Phase 2 infrastructure work is underway on branch `phase-2-development-infrastructure`. The original empty-gallery defect, security findings, accessibility failures, runner toolchain risks and blocked legacy KIPI host integration remain explicitly documented and are not claimed fixed. PR #1 remains draft and unmerged. See `docs/PHASE_1_COMPLETION_REPORT.md`.
