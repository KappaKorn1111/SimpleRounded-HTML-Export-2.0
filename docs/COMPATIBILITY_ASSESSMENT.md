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
