# SimpleRounded HTML Export 2.0 — 12-phase modernization roadmap

**Document status:** faithful reconstruction of the approved 12-phase structure. It is not claimed to reproduce the exact verbatim wording of an earlier 12-prompt document.  
**Compatibility baseline:** upstream enaut/Kipi-SimpleRounded-HTMLexport; original XSLT 1.0/KIPI metadata retained as reference.  
**Engineering guardrails:** no unnecessary frameworks; minimal dependencies; maintainable modules; deterministic fixtures; measurable performance; explicit security boundaries; no invented test or compatibility results.

## Phase 1 — Repository audit and engineering assessment

**Objective:** establish a reliable, evidence-backed description of the original project and its behavior.

**Scope / expected changes:** inventory repository files and history; inspect XSLT, KIPI metadata, CSS/JavaScript and generated output; record compatibility assumptions, risks, baseline tests, known defects, and roadmap.

**Files potentially affected:** docs/REPOSITORY_INVENTORY.md, docs/XSLT_ARCHITECTURE_AUDIT.md, docs/KIPI_CONFIGURATION_REFERENCE.md, docs/FRONTEND_DEPENDENCY_AUDIT.md, docs/GALLERY_OUTPUT_SPECIFICATION.md, docs/COMPATIBILITY_ASSESSMENT.md, docs/SECURITY_AUDIT.md, docs/ACCESSIBILITY_AUDIT.md, docs/KIPI_INTEGRATION_STATUS.md, docs/PERFORMANCE_BASELINE.md, docs/QA_TEST_STRATEGY.md, docs/PHASE_1_RECONCILIATION.md.

**Compatibility requirements:** preserve original source blobs and GPL notices; treat XSLT 1.0 and KIPI metadata as the frozen contract until later phases prove otherwise.

**Security considerations:** characterize XXE, EXSLT output paths, URL schemes, metadata encoding, overwrite behavior and resource limits using disposable inputs.

**Testing requirements:** reproduce transformations; inspect HTML/CSS/JS output; distinguish actual host tests from synthetic CLI tests; record tool versions and artifacts.

**Acceptance criteria:** complete inventory; verified original hashes; runnable standalone baseline; all confirmed failures, environmental limits and assumptions documented.

**Dependencies:** none; this is the first phase.

## Phase 2 — Development infrastructure

**Objective:** establish a reproducible, contributor-friendly engineering environment.

**Scope / expected changes:** define supported toolchain versions; standardize local validation commands; organize test fixtures and reports; configure CI, artifact retention, dependency checks, benchmark collection and contributor instructions.

**Files potentially affected:** .github/workflows/, scripts/, tests/, docs/development.md, docs/benchmarking.md, .gitignore.

**Compatibility requirements:** infrastructure changes must not modify generated gallery behavior or the frozen theme source; support the original XSLT/EXSLT processor contract.

**Security considerations:** least-privilege CI permissions; pinned test dependencies; safe temporary directories; no real user data in hostile-input tests; scan manifests and test tooling.

**Testing requirements:** clean runner installation; XML/XSLT/EXSLT tests; repeatable fixtures; CI failure-path verification; artifact generation; dependency audit.

**Acceptance criteria:** a contributor can reproduce required checks with documented commands; CI distinguishes failures, expected failures, skipped checks and blocked integrations.

**Dependencies:** Phase 1 baseline and source inventory.

## Phase 3 — XSLT engine preservation and modernization

**Objective:** improve transformation structure and reliability without breaking the original XSLT contract.

**Scope / expected changes:** simplify template boundaries; remove redundant expressions; validate parameters; harden parser integration; constrain EXSLT destinations; make writes deterministic; retain XSLT 1.0 unless a compatibility study explicitly approves a change.

**Files potentially affected:** SimpleRounded/template.xsl, new XSLT modules only if the host supports imports reliably, transformation tests and security tests.

**Compatibility requirements:** preserve KIPI parameter identifiers, output paths and supported processor behavior; prove all changes against original and real-host fixtures.

**Security considerations:** disable external entities and external DTDs at parser boundary; enforce canonical output-root checks; reject unsafe path segments and URL schemes; define output collision policy.

**Testing requirements:** differential output fixtures; XXE/path traversal/URL/overwrite tests; EXSLT tests; XSLT 1.0 conformance; failure/edge cases.

**Acceptance criteria:** no unapproved output or parameter regressions; security checks demonstrate mitigations; transformations remain reproducible.

**Dependencies:** Phases 1–2.

## Phase 4 — HTML5 and accessibility

**Objective:** produce semantically structured, keyboard-operable, accessible gallery documents.

**Scope / expected changes:** introduce valid document semantics and landmarks; establish heading order, language, accessible link names, descriptive alternative text, empty-gallery messaging, focus indicators and accessible pagination.

**Files potentially affected:** SimpleRounded/template.xsl, accessibility fixtures, generated HTML expectations, docs/ACCESSIBILITY_AUDIT.md.

**Compatibility requirements:** keep KIPI data and output-link contracts stable; preserve legacy export usability while updating generated markup.

**Security considerations:** preserve context-appropriate escaping; do not introduce untrusted HTML injection while adding labels or metadata.

**Testing requirements:** HTML validation; axe/WCAG automation; keyboard Tab/Shift+Tab/Enter testing; image-alt assertions; manual screen-reader evaluation when available.

**Acceptance criteria:** no known critical accessibility failures in supported generated pages; WCAG 2.2 AA target verified for applicable text and UI components; remaining manual limitations explicitly recorded.

**Dependencies:** Phases 1–3.

## Phase 5 — CSS and responsive design

**Objective:** modernize the visual layer for robust layout and readable contrast across screen sizes.

**Scope / expected changes:** replace fixed-width and float-dependent layouts where appropriate; add fluid image sizing, responsive grids, consistent spacing, focus styles and contrast-safe design tokens.

**Files potentially affected:** SimpleRounded generated stylesheet logic in template.xsl, theme CSS, visual regression fixtures and screenshots.

**Compatibility requirements:** retain the established theme identity and gallery navigation semantics; do not make host-specific assumptions.

**Security considerations:** validate color and style parameters; do not permit untrusted content to create CSS injection.

**Testing requirements:** browser tests at 320, 375, 768, 1024 and 1440 CSS pixels; overflow/clipping checks; contrast calculations; visual screenshots; keyboard focus inspection.

**Acceptance criteria:** no unintended horizontal overflow or clipped content at target widths; contrast meets WCAG AA; generated CSS is valid and stable.

**Dependencies:** Phases 1–4.

## Phase 6 — Image optimization

**Objective:** reduce transfer size and improve gallery loading without damaging image quality or local export behavior.

**Scope / expected changes:** define thumbnail dimensions, responsive image options, metadata handling, image format policy, compression and optional lazy loading based on host capabilities.

**Files potentially affected:** SimpleRounded/template.xsl, generated gallery markup, image metadata fixtures, documentation.

**Compatibility requirements:** preserve original media file references and ensure local/offline gallery export works; never assume a network image service.

**Security considerations:** validate file references and image metadata; avoid unsafe path traversal; bound dimensions, image counts and processing cost.

**Testing requirements:** compare image dimensions, bytes, visual fidelity and local resource references; test missing, malformed and very large metadata/media records.

**Acceptance criteria:** measurable output-size or load improvements with no broken media paths or unacceptable visual loss.

**Dependencies:** Phases 1–5.

## Phase 7 — Navigation, pagination, and gallery features

**Objective:** make gallery navigation complete, predictable and correct for all supported collection counts.

**Scope / expected changes:** repair empty-gallery behavior; validate zero/one/many collection paths; refine pagination and previous/next links; improve collection summaries and navigation state.

**Files potentially affected:** SimpleRounded/template.xsl, XML fixtures, expected output manifests and user documentation.

**Compatibility requirements:** retain established filenames and relative links wherever valid; preserve the KIPI metadata contract and XSLT 1.0 support.

**Security considerations:** validate collection slugs and generated destinations; prevent path traversal and unsafe external links.

**Testing requirements:** zero, one, many and boundary-sized collections; broken-link scanning; pagination boundaries; keyboard link behavior; real-host exporter fixtures.

**Acceptance criteria:** no dangling generated links; no invalid references; correct page counts and accessible empty state across all tested edge cases.

**Dependencies:** Phases 1–6.

## Phase 8 — Security and reliability

**Objective:** eliminate or contain security weaknesses and improve deterministic failure behavior.

**Scope / expected changes:** harden XML parser configuration; validate URL schemes and filenames; canonicalize and bound EXSLT destinations; define safe overwrite policy; limit resources; add dependency scanning and secure CI defaults.

**Files potentially affected:** transformation/parser integration code, scripts/, tests/security*, CI workflows, security documentation.

**Compatibility requirements:** preserve legitimate relative gallery links, supported HTTP/HTTPS homepage links and required legacy input format; security restrictions must be explicit and regression-tested.

**Security considerations:** treat XML metadata, filenames, homepage URL and exporter data as untrusted; deny external entity access and writes outside an approved output root.

**Testing requirements:** regression-tested XXE, external DTD/network, path traversal, absolute paths, URL scheme, injection, collisions, permission and bounded resource tests; dependency scanning.

**Acceptance criteria:** no unresolved high-severity exploitable path in the supported processing boundary; mitigations proven by negative tests; remaining risk accepted and documented.

**Dependencies:** Phases 1–7.

## Phase 9 — Performance optimization

**Objective:** achieve measurable efficiency improvements against a reproducible original baseline.

**Scope / expected changes:** reduce transformation cost and generated output overhead; optimize template iteration, HTML/CSS/JS bytes and image handling only where measurements justify changes.

**Files potentially affected:** SimpleRounded/template.xsl, generated CSS/HTML, benchmark scripts and reports.

**Compatibility requirements:** compare like-for-like fixtures, processor versions, runner images and outputs; no optimization may silently remove required gallery features.

**Security considerations:** performance limits must not enable unbounded resource use; benchmark inputs remain synthetic or sanitized.

**Testing requirements:** repeated timing/RSS/output-size measurements; representative 1k/5k or larger datasets; browser rendering metrics; reliability assertions; publish raw samples and scoring formula.

**Acceptance criteria:** predeclared performance target demonstrated across all required dimensions, including reliability; 58% target remains unclaimed until the full weighted model is measurable and passed.

**Dependencies:** Phases 1–8.

## Phase 10 — Automated quality assurance

**Objective:** maintain a comprehensive regression and release-quality verification system.

**Scope / expected changes:** consolidate fixture tests, differential output tests, security tests, accessibility checks, browser tests and supported-host integration into repeatable workflows.

**Files potentially affected:** tests/, scripts/, .github/workflows/, test manifests and reports.

**Compatibility requirements:** baseline fixtures remain immutable reference cases; host tests are separately labeled and must not be replaced by synthetic tests.

**Security considerations:** isolate hostile inputs, use least-privilege jobs, sanitize artifacts and scan test dependencies.

**Testing requirements:** unit/functional/regression, browser, accessibility, security, performance and integration lanes with explicit statuses.

**Acceptance criteria:** all required gates execute in CI; failures are actionable; skipped and blocked tests are visible; artifacts are retained and reproducible.

**Dependencies:** Phases 1–9.

## Phase 11 — Documentation and release engineering

**Objective:** prepare maintainers and users to build, install, configure and upgrade the exporter reliably.

**Scope / expected changes:** finalize installation and configuration guidance, architecture decisions, changelog, supported-version matrix, security notes, release packaging and contribution process.

**Files potentially affected:** README.md, docs/, release metadata, packaging files, .github/.

**Compatibility requirements:** accurately document host versions, plugin interface, XSLT/EXSLT requirements, parameter compatibility and migration impact.

**Security considerations:** include vulnerability reporting, dependency provenance, license notices and release artifact integrity.

**Testing requirements:** clean install/export rehearsal; documentation link checking; license/package inspection; release artifact smoke tests.

**Acceptance criteria:** reproducible release artifact and complete, technically verified documentation; no unsupported host or security claims.

**Dependencies:** Phases 1–10.

## Phase 12 — Final production audit

**Objective:** independently verify release readiness against the original contract and all modernization acceptance gates.

**Scope / expected changes:** freeze release candidate; audit source diffs, compatibility, security, accessibility, performance, test evidence, packaging and documentation; resolve release-blocking findings.

**Files potentially affected:** release metadata, final reports, changelog and only approved corrective changes.

**Compatibility requirements:** demonstrate supported KIPI host behavior or state the limitation; preserve the approved migration and output contract.

**Security considerations:** review all open findings, mitigations, residual risks and vulnerability response process.

**Testing requirements:** full CI matrix, real-host export, cross-browser output review, screen-reader/manual accessibility checks, security regression and benchmark comparison.

**Acceptance criteria:** signed-off release checklist; no unresolved release-blocking defects; evidence-backed compatibility and performance statements; versioned release and rollback plan.

**Dependencies:** Phases 1–11.

## Phase control

A phase is complete only when its acceptance criteria are met and its evidence is recorded. A documented limitation is not a passed test. Confirmed baseline vulnerabilities and defects remain open until a later phase implements and verifies their remediation.
