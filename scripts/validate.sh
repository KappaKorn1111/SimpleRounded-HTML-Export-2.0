#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

require_command() {
  command -v "$1" >/dev/null 2>&1 || {
    echo "Required command not found: $1" >&2
    exit 1
  }
}

validate_glob() {
  local description="$1"
  shift
  local files=() file
  for file in "$@"; do
    [[ -f "$file" ]] && files+=("$file")
  done
  if ((${#files[@]} == 0)); then
    echo "SKIP: no $description files found (source import is pending)."
    return
  fi
  printf 'Checking %s: %s\n' "$description" "${files[*]}"
  for file in "${files[@]}"; do
    case "$description" in
      XML|XSLT) xmllint --noout --nonet "$file" ;;
      HTML) tidy -quiet -errors -xml "$file" ;;
      CSS) python3 - "$file" <<'PY'
import sys
try:
    import tinycss2
except ImportError as exc:
    raise SystemExit("python3-tinycss2 is required for CSS validation") from exc

path = sys.argv[1]
with open(path, encoding="utf-8") as source:
    tokens = tinycss2.parse_stylesheet(source.read(), skip_whitespace=True, skip_comments=True)
errors = [token for token in tokens if token.type == "error"]
if errors:
    for error in errors:
        print(f"{path}:{error.source_line}:{error.source_column}: {error.message}", file=sys.stderr)
    raise SystemExit(1)
PY
        ;;
    esac
  done
}

require_command xmllint
require_command tidy
require_command xsltproc
require_command python3

# Find source and generated files without requiring optional directories to exist.
mapfile -d '' xml_files < <(find . -type f -name '*.xml' -not -path './.git/*' -print0)
mapfile -d '' xsl_files < <(find . -type f \( -name '*.xsl' -o -name '*.xslt' \) -not -path './.git/*' -print0)
mapfile -d '' html_files < <(find . -type f \( -name '*.html' -o -name '*.htm' \) -not -path './.git/*' -print0)
mapfile -d '' css_files < <(find . -type f -name '*.css' -not -path './.git/*' -print0)
mapfile -d '' js_files < <(find . -type f \( -name '*.js' -o -name '*.mjs' -o -name '*.cjs' \) -not -path './.git/*' -print0)

validate_glob XML "${xml_files[@]}"
validate_glob XSLT "${xsl_files[@]}"
validate_glob HTML "${html_files[@]}"
validate_glob CSS "${css_files[@]}"

if ((${#js_files[@]})); then
  require_command npx
  echo "Linting JavaScript: ${js_files[*]}"
  npx --yes eslint@9 --no-config-lookup --no-ignore --rule 'no-undef:error' --rule 'no-unreachable:error' "${js_files[@]}"
else
  echo "SKIP: no JavaScript files found; ESLint is only invoked when JavaScript exists."
fi

echo "Validation completed. No transformation or gallery-generation tests can run until the original theme source and representative KIPI XML fixtures are imported."
