# XSLT architecture audit

## Source and processor

- Source: SimpleRounded/template.xsl (23,017 bytes), byte-identical to upstream master.
- Declared language: XSLT 1.0.
- Extension namespace: EXSLT common, http://exslt.org/common.
- Multi-document writer: exsl:document.
- Primary output: XML/XHTML 1.0 Strict, UTF-8, media type text/html.
- Tested toolchain: Ubuntu 24.04, xsltproc, libxml 2.9.14, libxslt 1.1.39, libexslt 0.8.21.

The stylesheet parsed and executed for 50/50 synthetic fixture transformations. An independent exsl:document capability probe generated a secondary output file. The validation harness pre-creates required output directories; the stylesheet does not create the directory structure.

## Named templates and control flow

Observed templates:
- head
- / (root)
- collectionOverviewPage
- collectionOverviewListItem
- pageLink
- imagePage
- collectionListPage
- collectionListItem
- cssstyle

The root template selects a single-collection overview or a collection list. It subsequently emits SimpleRounded/layout.css. Recursive named templates implement collection and image pagination. Image detail pages and collection overviews are emitted as EXSLT secondary documents.

## Parameter contract

The original desktop file defines ten user configuration entries. The stylesheet also consumes four localization values:
- i18nOriginalImage
- i18nNext
- i18nPrevious
- i18nCollectionList

The standalone harness asserts parameter names/types/defaults and thumbnail range, and invokes xsltproc with explicit string parameters. This does not verify KIPI host injection or real exporter defaults. See KIPI_CONFIGURATION_REFERENCE.md and KIPI_INTEGRATION_STATUS.md.

## Output paths and side effects

EXSLT destination values are derived from XML collection/image filename fields and a fixed stylesheet path. The caller must prepare collection and SimpleRounded directories. The CSS writer replaces an existing destination file. These side effects are important because the XML filenames are untrusted in the tested security model.

## Confirmed baseline defects and risks

- Empty collection count produces numberOfListPages=0; collectionListPage enters the pagination block because it tests !=1 and writes a link to CollectionsPage2.html, while the recursive page condition does not write the page. Five repeated XFAILs are reported; details in EMPTY_GALLERY_REGRESSION.md.
- XML-controlled relative and absolute EXSLT destinations write outside the requested gallery output root.
- Existing SimpleRounded/layout.css can be overwritten.
- Local external general and parameter entities are resolved under the tested parser path. --nonet blocks network retrieval only; it does not prevent local file entity resolution.
- The homepage URL value is emitted into href without an allowlist.
- The tested metadata payload was escaped in text context; this does not establish safety for all XSLT output contexts.

See SECURITY_AUDIT.md for evidence and limitations.

## Phase 1 status

No application XSLT changes were made. Phase 1 records the original behavior and prepares reproducible tests; remediation is assigned to Phases 3, 7 and 8. Full KIPI host integration remains blocked and is not claimed.
