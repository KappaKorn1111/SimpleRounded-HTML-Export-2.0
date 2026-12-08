# XSLT architecture audit

## Source and processor

- Source: `SimpleRounded/template.xsl` (23,017 bytes), unchanged from upstream.
- Declared version: XSLT 1.0.
- Namespace: EXSLT common, `http://exslt.org/common`.
- Multi-document output: `exsl:document`.
- Output serialization: XML/XHTML 1.0 Strict, UTF-8, media type `text/html`.
- Verified CLI processor: `xsltproc`, libxslt 1.1.39, libxml 2.9.14, libexslt 0.8.21, Ubuntu 24.04 GitHub runner.

The independent EXSLT probe generated a secondary file with `exsl:document`. The original stylesheet also executed successfully for all 50 synthetic fixture transformations.

## Templates and control flow

Named/matched templates observed:

- `head`
- `/`
- `collectionOverviewPage`
- `collectionOverviewListItem`
- `pageLink`
- `imagePage`
- `collectionListPage`
- `collectionListItem`
- `cssstyle`

The root template selects single-collection overview output or multi-collection list output, then emits `SimpleRounded/layout.css`. Recursive named templates implement image and collection pagination. Image pages are separate EXSLT documents.

## Parameter contract

The stylesheet references ten KIPI configuration values and four localization values. The desktop file defines the ten configuration entries. The harness passes these values to `xsltproc` using `--stringparam`; this verifies standalone processor behavior, not how a KIPI host supplies them.

## Output side effects

The harness pre-creates the output directories expected by `exsl:document`. Directory creation is not performed by the stylesheet. The caller/exporter must prepare collection and `SimpleRounded` directories.

## Risks retained in the frozen baseline

The stylesheet builds EXSLT output paths from XML `fileName` values, writes CSS to a fixed path, and emits the supplied `homepageUrl` into a link. Controlled tests confirmed path traversal, output overwrite, and unsafe URL-scheme behavior. See [Security Audit](SECURITY_AUDIT.md).

No XSLT source changes were made in Phase 1 Revision 1.
