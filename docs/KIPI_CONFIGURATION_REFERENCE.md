# KIPI configuration reference

Source: SimpleRounded/SimpleRounded.desktop (original metadata preserved byte-for-byte).

| Parameter | Type | Default | Constraints |
|---|---|---|---|
| titlebar | string | Gallery | — |
| thumbnailsPerPage | int | 15 | min 1, max 75 |
| homepage | string | empty | — |
| homepageUrl | string | empty | — |
| background | color | #3e674c | — |
| content-bgc | color | #d8ffd3 | — |
| listBackground | color | #78ca97 | — |
| navigationColor | color | #a7dccf | — |
| thumbBorderColor | color | #41696d | — |
| urlColor | color | #519e64 | — |

There are ten configuration declarations. The executable harness asserts all ten identifiers, types, defaults and the thumbnailsPerPage range. This is a desktop-file metadata assertion, not an actual KIPI GUI/default test.

The XSLT additionally consumes four localization inputs:
- i18nOriginalImage
- i18nNext
- i18nPrevious
- i18nCollectionList

These are not four additional desktop-file configuration controls.

## Execution boundary

The standalone test passes representative values to libxslt with xsltproc --stringparam and asserts the XSLT output. It does not prove how a KIPI host serializes the parameter values, handles translated strings, discovers the theme, or prepares output directories.

digiKam 6.0 dropped KIPI plugin support; digiKam 5.9.0 was the last release supporting KIPI. The real KIPI host integration remains blocked and is documented separately in KIPI_INTEGRATION_STATUS.md. No host parameter-injection claim is made.
