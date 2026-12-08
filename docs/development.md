# Development and validation

This modernization branch keeps the original XSLT 1.0/KIPI interface as its compatibility target. The target repository currently contains only its initial `README.md`; the original theme files and representative KIPI XML fixtures have not yet been imported. Consequently, the current CI validates any source files added to the branch but does not claim that gallery transformations or output equivalence have been tested.

## Required tools

CI uses Ubuntu 24.04 and installs the following system packages:

- `libxml2-utils` (`xmllint`) for XML well-formedness checks
- `xsltproc` (libxslt) as the XSLT 1.0/EXSLT development processor
- `tidy` for generated XHTML/HTML checks
- `python3-tinycss2` for CSS syntax parsing
- Node.js 22 and ESLint 9 only when JavaScript files are present

For local development on Ubuntu 24.04, run:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends libxml2-utils xsltproc tidy python3-tinycss2
# Optional, only if editing JavaScript:
sudo apt-get install nodejs npm
./scripts/validate.sh
```

The repository intentionally has no Node package manifest or runtime JavaScript dependencies. Conditional ESLint invocation uses ESLint 9 through `npx`; use Node.js 22 as in CI.

## Checks

`./scripts/validate.sh`:

- checks XML and XSLT files for well-formed XML using `xmllint --nonet`;
- checks available `.html`/`.htm` files using HTML Tidy's XML mode, suitable for the original XHTML output;
- parses CSS with `tinycss2` and fails on CSS syntax errors;
- runs ESLint for JavaScript files if any exist.

The script does not invoke XSLT transformations until compatible sample KIPI XML fixtures are checked in. Once fixtures are available, add explicit `xsltproc` runs with the original external KIPI parameters and verify generated page names, paths, navigation, and pagination. Avoid using `--nonet` for a transform if its runtime needs an external DTD; current checks only parse source files.

## Compatibility gate

Do not treat successful syntax validation as proof of KIPI compatibility. Before changing the transformation, import the original theme unchanged, identify the exact supported host/libxslt versions, and add fixtures covering single- and multi-collection galleries, pagination boundaries, missing optional image metadata, and relative paths. Preserve existing parameter identifiers and output directory/file conventions.
