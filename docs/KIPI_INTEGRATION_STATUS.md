# digiKam / KIPI integration status

**Result:** BLOCKED — no verified legacy host installed or available from the runner's package candidates; real exporter integration has not been executed.

## Compatibility history

The official digiKam release history states that digiKam 6.0.0 dropped KIPI plugin support and that digiKam 5.9.0 was the last KIPI-capable digiKam release. The 6.1.0 announcement reiterates the move to DPlugins. See:
- https://www.digikam.org/news/2019-02-10-6.0.0_release_announcement/
- https://www.digikam.org/news/2019-04-14-6.1.0_release_announcement/

A current digiKam package candidate cannot be treated as a host for the original KIPI exporter.

## Executed runner package inventory

Run 48116763184 (Revision 2 CI) executed tests/check_kipi_environment.py on Ubuntu 24.04:

| Package / component | Installed | APT candidate |
|---|---|---|
| digiKam | No | 4:8.2.0-0ubuntu6.2 |
| kipi-plugins | No | 4:23.08.5-0ubuntu4 |
| libkipi-data | No | No candidate |
| libkf5kipi-data | No | 4:23.08.5-0ubuntu3 |
| libkf6kipi-data | No | No candidate |
| libkf5kipi-dev | No | 4:23.08.5-0ubuntu3 |
| libkf6kipi-dev | No | No candidate |

apt-cache search kipi returned KIPI packages, including libkf5kipi and KIPI plugin collections; however, no digiKam 5.9.0 package or matching legacy host/plugin installation was identified. The available digiKam candidate is 8.2.0 and is outside the original KIPI integration boundary. A generic KIPI plugin package is not evidence that digiKam's HTML exporter or SimpleRounded integration is present.

Machine result: BLOCKED_NO_VERIFIED_LEGACY_KIPI_HOST. The full package versions, apt candidate tables, apt-cache search kipi output and environment details are recorded in artifacts/kipi-environment-report.json.

## Executed standalone compatibility boundary

| Component | Evidence | Result |
|---|---|---|
| XML/XSLT parse | xmllint on original template.xsl | Pass |
| XSLT execution | xsltproc / libxslt 1.1.39 | 50/50 synthetic transformations |
| XML library | libxml 2.9.14 | Version captured |
| EXSLT secondary documents | Independent exsl:document probe | Pass with libexslt 0.8.21 |
| Gallery fixtures | Ten synthetic XML scenarios, five repeats | 45/50 output assertions pass; five exact empty-gallery XFAILs |
| KIPI metadata | Ten desktop parameter declarations asserted | Metadata verified; not injected by host |
| Localization | Four i18n inputs passed on CLI | Standalone only |
| Directory preparation | Harness creates expected directories | Not proof of host directory behavior |

The synthetic XML follows the historical upstream gh-pages/gallery.xml structure but is not an actual KIPI exporter output.

## Not executed — host integration

The runner did not contain a verified digiKam 5.9.0 + KIPI HTML-export plugin combination. Therefore it could not test:
- plugin installation, host theme discovery and preview registration;
- actual exporter UI parameter serialization and injection;
- localization/default parameter handling in the KIPI host;
- real exporter-produced gallery.xml, filenames, image metadata and media paths;
- host-created output directories and plugin process EXSLT security preferences;
- end-to-end gallery export through the actual digiKam export dialog.

No claim of real KIPI integration or end-to-end host compatibility is made. The verified boundary is standalone XSLT 1.0 and EXSLT execution under the stated libxslt toolchain.

## Follow-up requirement

To close the host integration boundary, provision a reproducible isolated legacy system with digiKam 5.9.0 and its matching KIPI HTML-export plugin, archive exact version metadata, perform an actual sanitized export, and run the full gallery/security/accessibility assertions against that exporter output. If a compatible host is no longer provisionable, retain this as a documented historical compatibility limitation rather than substituting a current DPlugins host.
