# Development and validation

## Toolchain

The GitHub Actions job uses Ubuntu 24.04 and installs:

- `libxml2-utils` — `xmllint`
- `xsltproc` — libxslt XSLT 1.0 processor with libexslt
- `tidy` — generated XHTML well-formedness/error checks
- `python3` — fixture assertions, timing, and report logic
- `python3-tinycss2` — generated/source CSS syntax parsing
- Node.js 22 — JavaScript syntax validation

No application runtime dependencies, package manager, backend, or service is introduced.

## Local setup (Ubuntu 24.04)

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  libxml2-utils xsltproc tidy python3-tinycss2
# Install Node.js 22 separately if it is not already available.
bash scripts/validate.sh
```

The CI workflow uses `actions/setup-node` with Node.js 22. The script is invoked explicitly through Bash; its Git mode is currently 100644, so do not invoke it as `./scripts/validate.sh`.

## Validation behavior

`bash scripts/validate.sh` checks required tools, parses the original XSLT and all checked-in fixture XML, runs `tests/run_baseline.py`, validates source CSS, and checks the legacy JavaScript syntax with Node. The Python harness:

1. verifies the ten KIPI parameter identifiers, types, defaults, and thumbnail range;
2. confirms the installed libxslt EXSLT `exsl:document` capability independently;
3. executes ten checked-in synthetic XML scenarios, five times each;
4. verifies output pages, local references, generated XHTML/CSS, and image alt attributes;
5. records median execution time, peak RSS, output sizes, and file counts;
6. executes controlled XXE, path traversal, URL-scheme, and overwrite probes;
7. writes `artifacts/baseline-report.json`.

The validation command intentionally exits nonzero when a required output assertion fails. A CI failure caused by a real baseline defect is not a successful test run and must not be relabeled as a pass.

## Compatibility boundary

The fixtures are synthetic and derived from the XML shape in upstream `gh-pages/gallery.xml`. They do not prove digiKam/KIPI host integration or validate host theme discovery/parameter injection. A real host fixture must include sanitized exporter XML and exact digiKam, KIPI plugin, and libxslt versions.
