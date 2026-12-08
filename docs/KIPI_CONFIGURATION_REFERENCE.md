# KIPI configuration reference

Source: `SimpleRounded/SimpleRounded.desktop`.

| Parameter | Type | Default | Constraints |
|---|---|---|---|
| `titlebar` | string | `Gallery` | — |
| `thumbnailsPerPage` | int | `15` | min 1, max 75 |
| `homepage` | string | empty | — |
| `homepageUrl` | string | empty | — |
| `background` | color | `#3e674c` | — |
| `content-bgc` | color | `#d8ffd3` | — |
| `listBackground` | color | `#78ca97` | — |
| `navigationColor` | color | `#a7dccf` | — |
| `thumbBorderColor` | color | `#41696d` | — |
| `urlColor` | color | `#519e64` | — |

There are ten configuration declarations, not nine. The executable test checks all ten identifiers, types, defaults, and the `thumbnailsPerPage` range.

The XSLT also consumes four localization inputs:

- `i18nOriginalImage`
- `i18nNext`
- `i18nPrevious`
- `i18nCollectionList`

These localization values are consumed by the stylesheet but are not declared as the ten desktop-file configuration controls.

## Verification boundary

The test harness passes representative values to libxslt and checks the desktop metadata defaults. The real digiKam/KIPI exporter was not available; host theme discovery, UI parameter defaults, parameter serialization, and localization injection remain unverified.
