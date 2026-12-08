# Development and validation

## Supported CI toolchain

The GitHub Actions workflow runs on Ubuntu 24.04 and installs:
- libxml2-utils (xmllint)
- xsltproc with libxslt/libexslt (XSLT 1.0 and EXSLT)
- tidy (generated XHTML validation)
- python3 and python3-tinycss2 (fixture assertions, security probes, report logic, CSS parser)
- Node.js 22 (JavaScript syntax and Playwright runner)
- pinned Playwright 1.65.2 and axe-core 4.14.1 for headless browser checks
- Trivy v0.77.0 for repository and OS-package vulnerability reporting

The original application does not use a JavaScript framework, backend service, application package manager, or application dependency manifest.

## Local baseline setup (Ubuntu 24.04)

Install the XML/XSLT and CSS tools:

\`\`\`sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  libxml2-utils xsltproc tidy python3-tinycss2
# Install Node.js 22 separately if unavailable.
bash scripts/validate.sh
\`\`\`

Invoke the validation script through Bash. Its Git mode is 100644; do not run it as ./scripts/validate.sh.

## Baseline and security validation

\`\`\`sh
bash scripts/validate.sh
\`\`\`

This command:
1. checks required tools and prints processor versions;
2. parses original XSLT and checked-in fixture XML using xmllint --nonet;
3. asserts ten KIPI parameter declarations, types, defaults and thumbnail range;
4. independently probes exsl:document support;
5. executes ten synthetic fixture scenarios five times each (50 transformations);
6. checks generated pages, local resource references, pagination, alt attributes and generated XHTML/CSS;
7. records performance timing, peak RSS, output bytes and file counts;
8. runs controlled local XXE, network entity, EXSLT path, URL, overwrite, metadata-injection and bounded stress probes;
9. writes artifacts/baseline-report.json and artifacts/security-report.json.

The empty-gallery dangling CollectionsPage2.html reference is a confirmed original defect. Only that exact empty-gallery failure is classified XFAIL. It remains in the report and is not counted as a successful assertion. Any unexpected output assertion failure or transformation error exits nonzero.

## KIPI host environment inventory

The CI workflow runs `python3 tests/check_kipi_environment.py` to inventory installed packages and APT candidates for digiKam/KIPI. This detects whether a legacy integration environment is available; it does not install or execute the KIPI exporter. Current Ubuntu 24.04 runner results are recorded in `artifacts/kipi-environment-report.json`.

## Browser accessibility and security scans

The complete CI workflow additionally:
- creates a disposable browser gallery using tests/prepare_browser_gallery.py;
- installs pinned Playwright/axe packages in RUNNER_TEMP and runs tests/browser_accessibility.cjs;
- captures semantic, axe, keyboard, hover/focus, viewport and CSS zoom simulation results;
- runs npm audit against browser test tooling;
- runs Trivy filesystem and rootfs OS-package vulnerability scans;
- uploads JSON reports and screenshots as the phase-1-revision-2-evidence artifact.

The workflow is the authoritative reproducible browser/SCA lane. The local baseline command alone does not run those browser and Trivy steps. Do not interpret missing local artifacts as successful checks.

## Fixture and compatibility boundary

Ten checked-in XML cases are synthetic and follow the historical upstream gh-pages/gallery.xml structure. They are not captured from a live digiKam/KIPI export. No actual host theme discovery, host parameter injection, exporter metadata or host-created output directories have been verified.

digiKam 6.0 dropped KIPI plugin support; digiKam 5.9.0 was the last KIPI-capable release. An actual host test must use a compatible legacy runtime and record exact digiKam, KIPI plugin, Qt and libxslt versions.

## Reports and artifacts

- artifacts/baseline-report.json — transform and regression metrics, XFAIL classification and output manifests.
- artifacts/security-report.json — controlled security probes and bounded stress tests.
- artifacts/accessibility-browser-report.json — axe, DOM, keyboard and responsive results.
- artifacts/browser-test-dependency-audit.json — npm dependency audit.
- artifacts/trivy-filesystem-vulnerability-report.json — repository dependency/file scan.
- artifacts/trivy-ubuntu-rootfs-vulnerability-report.json — Ubuntu OS package scan.
- accessibility-detail-320.png and accessibility-detail-1440.png — browser screenshots.

CI retains reports on failed runs using an always-run artifact upload step. A completed workflow means the checks ran; it does not mean confirmed legacy vulnerabilities or accessibility defects have been fixed.
