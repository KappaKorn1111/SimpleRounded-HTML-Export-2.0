# Phase 3 compatibility assessment

## Product identity

The primary product is the SimpleRounded HTML Gallery theme.

- `SimpleRounded/template.xsl`: immutable historical baseline.
- `SimpleRounded/template-hardened.xsl`: Phase 3 candidate.
- Hardened standalone Python/Linux export tooling is supplementary and does not replace the historical host interface.

The current baseline blob for `template.xsl` remains `af9d2cb50aa9b9f0d77a297934cbd059d0c81d2a`.

## XSLT / EXSLT contract

The candidate remains XSLT 1.0 and retains `exsl:document` secondary-page generation. The CI toolchain independently verifies EXSLT support before regression execution.

Historical parameter identifiers remain:

- `titlebar`
- `thumbnailsPerPage`
- `homepage`
- `homepageUrl`
- `background`
- `content-bgc`
- `listBackground`
- `navigationColor`
- `thumbBorderColor`
- `i18nCollectionList`
- `i18nNext`
- `i18nPrevious`
- `i18nOriginalImage`

The hardened runtime validates these values but does not introduce replacement parameter names.

## Original regression contract

The ten synthetic compatibility scenarios remain:

1. empty gallery;
2. single image;
3. multiple images;
4. multiple collections;
5. large pagination;
6. Unicode filenames;
7. special metadata;
8. missing metadata;
9. missing media;
10. relative media paths.

The original empty-gallery behavior remains a documented expected failure: it emits a dangling `CollectionsPage2.html` reference and lacks a useful empty state. That original defect is preserved as evidence, not counted as an unexpected Phase 3 regression.

## Hardened production compatibility

The production pipeline additionally verifies:

- nested media paths;
- Unicode names;
- spaces and supported special characters;
- full/thumbnail/original media copying;
- manifest integrity;
- generated-reference resolution;
- normalized file/directory collision handling;
- persistent durable publication.

The production pipeline refuses to publish structurally incomplete output.

## Historical digiKam/KIPI target

The mandatory legacy target is openSUSE Leap 15.0 with the 5.9.0 package family:

- digiKam 5.9.0;
- Showfoto 5.9.0;
- matching KIPI/KIPI plugins;
- Qt/KDE Frameworks provided by the distribution;
- the distribution libxml2/libxslt/EXSLT stack.

The archived package set contains the historical SimpleRounded theme and links digiKam to `libKF5Kipi`, `libxml2`, `libxslt` and `libexslt`.

digiKam 5.9's HTML Gallery implementation is host code: it discovers themes below the digiKam data location, parses the desktop metadata/parameter contract, generates gallery XML and invokes libxslt with EXSLT. The standalone Python worker is not part of that host.

## Legacy integration acceptance

Package inventory and `digikam --version` are necessary but not sufficient.

A passing mandatory integration run must demonstrate the actual historical HTML Gallery engine with the repository theme and verify:

- theme discovery and metadata;
- parameter recognition/injection;
- host-created gallery input;
- XSLT and EXSLT execution;
- index/collection/image pages;
- thumbnail and media references;
- pagination;
- Unicode metadata;
- original and hardened stylesheet behavior under the same historical interface.

The full digiKam album workflow is required for multi-collection evidence; a shared Showfoto HTML Gallery run can validate the shared theme engine but does not by itself prove digiKam multi-album behavior.

## Current limitation

No compatibility waiver exists. Until the mandatory legacy integration lane produces its required host artifacts, full legacy compatibility remains BLOCKED even when standalone regression and browser tests pass.

## Browser compatibility

The hardened production browser lane uses the durably published gallery, not a manually prepared original-engine substitute. Current executed evidence covers nested and Unicode paths, CSS/JavaScript, image resources and navigation in Chromium. Accessibility findings remain future-phase work and are not represented as WCAG compliance.

## Mandatory legacy host — executed blocker investigation (9 December 2026 UTC)

The historical integration pipeline installs the archived openSUSE Leap 15.0 package set and attempts a real Showfoto 5.9 HTML Gallery export under Docker/Xvfb/DBus. These are executed host-application tests, not synthetic stylesheet substitution.

- Run 254 / SHA `557e70d4a3c480d14f25392f5d1352b695df0bc9`: original-theme GUI attempt failed with `LEGACY_GUI_AUTOMATION_FAILED: mode=original rc=1`; the fixture loader emitted `libpng error: IDAT: incorrect data check`.
- Subsequent test-harness corrections replaced the broken image fixtures with independently decoded valid PNG files and improved shortcut/window diagnostics. Original `template.xsl` was not edited.
- Run 260 / SHA `3a47ec23a54b2a59814a818243129e5cfcb43bce`: `LEGACY_SHOWFOTO_WINDOW_NOT_FOUND` (exit 23); no visible X11 window name returned.
- Run 261 / SHA `54ea14bcca531c0b04a7ddc3cd60f5468d10a38b`: Showfoto process remained alive (PID 1002, state S, elapsed 40 seconds), but no named X11 windows were detected; `showfoto.log` and `xvfb.log` had no diagnostic text.
- Run 262 / SHA `456564f7ffea3f41f87c50055be2f9deaa7b13c9`: the same missing window occurred with a lightweight window manager and explicit Qt XCB backend.
- Run 263 / SHA `5e132258ec1abe6260a5c7fb629c020fb9cbb80f`: the same missing window occurred after forcing software rendering. The Showfoto main thread was seen waiting in `poll_schedule_timeout`; several other threads were in `futex_do_wait`. This does not by itself identify the internal C++ call or a deadlock.

**Exact blocker:** In the currently tested historical container, Showfoto stays running but never exposes a detectable HTML Gallery-capable GUI window. The test cannot reach theme discovery, wizard execution, exporter-generated `gallery.xml`, or either original/hardened stylesheet execution.

Package installation did not raise a missing dependency error in these runs; package/version inventory is not equivalent to integration success. No claim of successful Qt/DBus UI initialization is made. No evidence establishes theme incompatibility.

**Required external integration capability:** A reproducible actual GUI session using digiKam/Showfoto 5.9.0 with the matching historical HTML Gallery/KIPI package set and functioning Qt/KDE desktop/display stack, or a confirmed compatible noninteractive invocation of that same historical exporter. This environment must still run real exports for both stylesheets. There is no compatibility waiver. Standalone security regression passes do not secure the historical host.

All Phase 3 integration and production release gates remain blocked until a real host export is independently verified.
