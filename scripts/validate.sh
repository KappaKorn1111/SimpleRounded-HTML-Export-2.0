#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

require_command() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "ERROR: required command not found: $1" >&2
    exit 1
  }
}

require_command xmllint
require_command xsltproc
require_command tidy
require_command python3
require_command node

echo "== Toolchain =="
xsltproc --version 2>&1 | head -n 2
xmllint --version 2>&1 | head -n 1
tidy -v 2>&1 | head -n 1
python3 --version
node --version

echo "== XML and XSLT well-formedness =="
find SimpleRounded tests/fixtures -type f \( -name '*.xml' -o -name '*.xsl' -o -name '*.xslt' \) -print0 |
  while IFS= read -r -d '' file; do
    xmllint --noout --nonet "$file"
    echo "PASS: $file"
  done

echo "== Original XSLT executable baseline =="
python3 tests/run_baseline.py --report artifacts/baseline-report.json

echo "== Controlled security verification =="
python3 tests/security_audit.py --report artifacts/security-report.json

echo "== CSS syntax =="
python3 - <<'PY'
from pathlib import Path
try:
    import tinycss2
except ImportError as exc:
    raise SystemExit("ERROR: python3-tinycss2 is required") from exc
for path in sorted(Path("SimpleRounded").glob("*.css")):
    tokens = tinycss2.parse_stylesheet(path.read_text(encoding="utf-8"),
                                       skip_whitespace=True, skip_comments=True)
    errors = [token for token in tokens if token.type == "error"]
    if errors:
        raise SystemExit(f"CSS parse errors in {path}: {errors}")
    print(f"PASS: {path}")
PY

echo "== JavaScript syntax =="
node --check SimpleRounded/niftycube.js

echo "Validation completed."
