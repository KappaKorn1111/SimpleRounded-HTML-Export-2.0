# Phase 1 reconciliation

**Assessment date:** 2026-12-08  
**Repository under active modernization:** `KappaKorn1111/SimpleRounded-HTML-Export-2.0`  
**Upstream source:** `enaut/Kipi-SimpleRounded-HTMLexport`  
**Working target branch:** `modernization-v2`  
**Baseline import branch:** `compatibility-baseline-import`  
**Baseline import commit:** `382aecb5505308d13b21329a3181879c2b8a697e`  
**Baseline parent:** `fbe02c5979a4876be348da20e3801668c42b8d28`

## Repository reconciliation

The execution prompt names the upstream repository as the working repository. That is not the live project arrangement: the upstream repository is owned by `enaut`, defaults to `master`, and the connected GitHub identity has read-only permission. The writable modernization repository is `KappaKorn1111/SimpleRounded-HTML-Export-2.0`, whose default branch is `main`. Its `modernization-v2` branch is the intended development target. The compatibility baseline currently exists on a separate branch and is the source of draft PR #1 targeting `modernization-v2`.

No upstream branch, upstream commit, `main`, or existing commit was rewritten during this reconciliation. GitHub API inspection was used for remote branch and file state. A local developer working tree was not available to inspect; local uncommitted changes therefore cannot be certified.

## Reconciliation table

| Requirement | Existing evidence | Status | Remaining work |
|---|---|---|---|
| Repository inventory | Upstream master tree and modernization branch tree inspected; baseline import contains the original theme files and license | Complete for remote tracked-tree inventory | Add a repeatable inventory manifest and include binary preview hashes |
| XSLT architecture | `SimpleRounded/template.xsl` inspected; XSLT 1.0, EXSLT common namespace, `exsl:document`, recursive pagination, generated CSS identified | Incomplete | Execute stylesheet with the supported processor and document actual runtime behavior |
| KIPI parameters | `SimpleRounded/SimpleRounded.desktop` inspected; ten named parameters and defaults identified; four localization inputs are referenced by the stylesheet | Incomplete | Verify the parameter hand-off against a real KIPI/digiKam exporter and record defaults as observed by the host |
| CSS dependencies | `niftyCorners.css` and generated CSS logic in XSLT inspected | Complete for source inventory | Validate generated CSS and test layout in browsers |
| JavaScript dependencies | `niftycube.js` inspected; legacy Nifty Corners code and load-handler behavior identified | Complete for source inventory | Execute in browsers; verify the `document.open()` defect candidate and competing load handlers |
| Gallery output | Upstream `gh-pages` sample gallery and generated output conventions inspected | Incomplete | Produce and validate a new output manifest from executable fixtures |
| Compatibility | Frozen source import and compatibility contract exist; no KIPI host integration evidence | Incomplete | Capture genuine KIPI-generated fixtures and run host integration where available |
| Security | Static source risks identified: XML parser/entity policy, EXSLT output paths, URL schemes, CSS parameter injection, metadata exposure | Incomplete | Execute targeted negative tests; establish dependency and parser configuration evidence |
| Accessibility | Legacy markup and fixed-layout behavior inspected; no generated-output audit exists | Incomplete | Run WCAG 2.2 AA automated and manual checks on generated pages |
| Performance baseline | Benchmark protocol and weighted metric definitions exist | Incomplete | Run repeated baseline measurements with pinned runner, processor, and fixtures |
| Regression tests | `tests/README.md` defines fixture policy; no executable regression suite or checked-in fixtures found in the baseline import | Incomplete | Add synthetic tests clearly labeled as synthetic and real-host fixtures when available; execute assertions |
| Release readiness | No release artifact or completed verification report | Incomplete | Complete all required gates and publish evidence |

## Existing files and content review

The baseline import commit changes nine paths:

- `.gitignore`
- `LICENSE`
- `SimpleRounded/SimpleRounded.desktop`
- `SimpleRounded/niftyCorners.css`
- `SimpleRounded/niftycube.js`
- `SimpleRounded/template.xsl`
- `docs/benchmarking.md`
- `docs/compatibility-baseline.md`
- `tests/README.md`

The parent `modernization-v2` commit also contains:

- `.github/workflows/validate.yml`
- `.stylelintrc.json`
- `README.md`
- `docs/development.md`
- `scripts/validate.sh)

The current `docs/development.md` and `README.md` still state that the original theme source has not been imported. That statement became stale when the baseline import branch was created. The existing validation script only performs syntax checks; it does not run the transformation or gallery assertions.

The prompt's ten named audit documents are not all present. Existing documentation covers a compatibility baseline, benchmark protocol, development setup, and fixture policy. A complete 12-prompt roadmap file was not found in the inspected branch tree, so this reconciliation does not infer the exact contents of the roadmap.

## CI evidence and immediate blocker

GitHub Actions run [48080241260](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48080241260), triggered by draft PR #1, completed with **failure**. The install steps succeeded, but the validation step exited with code 126:

```text
./scripts/validate.sh: Permission denied
```

The script is committed without executable permission. This means the workflow has not yet executed the validation script on the imported baseline. A previous run on the parent branch also failed; neither run constitutes a passing validation result.

The available local execution container does not have `xsltproc`, `xmllint`, or HTML Tidy installed. It has Python/lxml, but the repository source is not checked out into that container. Consequently, no local transformation or output benchmark is claimed.

## Compatibility and test limitations

The upstream repository contains a sample gallery generated by the old exporter, but it is not equivalent to a captured, redistributable input fixture from a supported current digiKam/KIPI installation. The source repository's `gh-pages` sample can support historical output inspection; it cannot establish integration with a currently supported host.

Synthetic XML may be used to test isolated stylesheet behavior after the execution harness is operational. It must remain explicitly labeled synthetic. No actual digiKam/KIPI integration test has been observed in the available evidence.

## Phase 1 gate status

**Verdict: NEEDS REVISION**

Reasons:
1. The baseline branch has no passing CI validation; the workflow fails before invoking its script.
2. No executable transformation/regression suite or test fixtures are present in the imported baseline.
3. No reproducible performance measurements exist.
4. No generated-output WCAG 2.2 AA audit exists.
5. Security findings remain source-level hypotheses pending targeted execution.
6. Actual KIPI/digiKam integration has not been demonstrated.
7. Several required audit documents and the exact 12-prompt roadmap are absent from the inspected tree.
8. The current local working tree could not be inspected through the connected GitHub interface.

**Phase 2 is not authorized by this gate.** The development workflow already exists as an incomplete scaffold, but Phase 2 completion work must wait until Phase 1 receives PASS. Do not interpret the presence of a workflow or script as successful execution.

## Required next actions

1. Fix the validation script's executable mode and make the workflow invoke it reliably.
2. Run XML/XSLT parsing and an actual `xsltproc` transformation using the original stylesheet.
3. Determine and document the exact KIPI parameter injection contract; do not silently add parameters or alter the frozen source baseline.
4. Add synthetic fixtures for isolated execution tests and keep them separate from genuine KIPI-generated fixtures.
5. Add output-manifest, page, thumbnail, navigation, pagination, and directory assertions.
6. Capture CI logs and processor versions for all executed tests.
7. Complete static security analysis, generated-output accessibility checks, and reproducible baseline benchmarks; clearly label any environment-blocked checks.
8. Update stale README/development statements and create the missing audit documents without duplicating existing documentation.
9. Re-run all affected checks and submit a new Phase 1 verdict.

No source code or original transformation behavior was changed as part of this reconciliation.
