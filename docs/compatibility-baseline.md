# Compatibility baseline — upstream SimpleRounded

This source baseline is imported from [enaut/Kipi-SimpleRounded-HTMLexport](https://github.com/enaut/Kipi-SimpleRounded-HTMLexport), upstream `master` at commit `8a3be940e156e0d5e42a26fa39f03163d18dc00d`.

## Imported source

The original theme metadata, XSLT, legacy CSS/JavaScript compatibility assets, and GPL license are copied unchanged:
- `SimpleRounded/SimpleRounded.desktop`
- `SimpleRounded/template.xsl`
- `SimpleRounded/niftyCorners.css`
- `SimpleRounded/niftycube.js`
- `LICENSE`

The XSLT and assets are a frozen behavioral baseline. Modernization changes must be isolated and validated against this baseline before refactoring.

## KIPI parameter contract

The desktop file defines the original host configuration parameters. Preserve each identifier, type, and default:
- `titlebar` (string)
- `thumbnailsPerPage` (int; default 15; range 1–75)
- `homepage` (string)
- `homepageUrl` (string)
- `background` (color)
- `content-bgc` (color)
- `listBackground` (color)
- `navigationColor` (color)
- `thumbBorderColor` (color)
- `urlColor` (color)

There are **ten** parameter identifiers in the desktop file. This clarification supersedes any earlier nine-parameter count.

The stylesheet also consumes the localization parameters `i18nOriginalImage`, `i18nNext`, `i18nPrevious`, and `i18nCollectionList`.

## Transformation and output contract

- XSLT 1.0; retain compatibility with the host's libxslt processor.
- EXSLT common namespace and `exsl:document` multi-file output.
- CSS output at `SimpleRounded/layout.css`.
- Root page `index.html`.
- Collection overview at `{collection.fileName}/index.html`.
- Collection pagination at `{collection.fileName}PageN.html`.
- Image pages at `{collection.fileName}/{image.full.@fileName}.html`.
- Collection-list pagination uses the localized `i18nCollectionList` value in filenames.

Keep these relative path and filename conventions stable. Any intentional change requires an explicit compatibility decision and migration note.

## Licensing

The upstream source identifies GPL-3.0-or-later. The imported source retains its attribution and the complete upstream LICENSE. Derivative modifications must preserve required notices and remain license-compatible.

## Missing inputs

The upstream repository contains no captured KIPI-generated XML fixtures. Acquire sanitized, redistributable fixtures from a supported digiKam/KIPI host before asserting real-host transformation compatibility.
