# digiKam / KIPI integration status

**Result:** BLOCKED — standalone XSLT execution is verified; the real host integration has not been executed.

## Compatibility history checked

The official digiKam release history states that digiKam 6.0.0 left KIPI plugin support and that digiKam 5.9.0 was the last release supporting KIPI. The digiKam 6.1.0 announcement, dated 2019-04-14, reiterates the transition to the DPlugins interface. See the digiKam 6.1.0 release announcement:
https://www.digikam.org/news/2019-04-14-6.1.0_release_announcement/

And the digiKam 6.0.0 release announcement:
https://www.digikam.org/news/2019-02-10-6.0.0_release_announcement/

This establishes a legacy host boundary: testing only a current digiKam release would not exercise the original KIPI integration contract. digiKam 5.9.0 is the relevant historical KIPI-capable version to investigate for a host test.

## Executed standalone boundary

| Component | Verified evidence | Result |
|---|---|---|
| Stylesheet parse | xmllint against original template.xsl | Verified on Ubuntu 24.04 runner |
| XSLT execution | xsltproc; libxslt 1.1.39 | 50/50 synthetic transformations completed in the recorded run |
| XML library | libxml 2.9.14 | Version recorded by xsltproc --version |
| EXSLT output extension | Independent exsl:document probe | Verified with libexslt 0.8.21 |
| Gallery output | Ten synthetic XML fixtures, five repetitions each | Standalone fixture assertions; empty-gallery defect recorded separately |
| KIPI parameter metadata | Ten desktop parameter names/types/defaults/range asserted | Metadata verified, not host-injected |
| Localization values | Four values supplied as CLI parameters | Standalone invocation only |
| Output directories | Created by harness before transform | The stylesheet itself does not establish the output directory tree |

The test XML is synthetic and shaped after the historical upstream gh-pages/gallery.xml; it is not captured from a KIPI exporter.

## Host integration criteria not executed

No real digiKam/KIPI host runtime, KIPI HTML-export plugin, or theme-discovery run was available in the GitHub Actions Ubuntu 24.04 validation environment. Therefore the following remain unverified:

- Installation/discovery of the theme in a KIPI-capable digiKam 5.9.0 host.
- Whether the actual HTML-export plugin enumerates SimpleRounded.desktop and loads the preview.
- Real exporter parameter serialization, default handling, and localization injection.
- Fidelity of actual exporter-generated gallery.xml and its media metadata.
- Actual host-prepared directories and EXSLT output behavior in the plugin process.
- End-to-end generated gallery output opened from an actual export operation.

No claim of real digiKam/KIPI compatibility or integration success is made. The tested compatibility claim is limited to standalone XSLT 1.0 + EXSLT execution under the specified libxslt stack.

## Follow-up

A later integration lane should provision an isolated legacy test environment with digiKam 5.9.0 and its matching KIPI HTML-export plugin, pin the host and library versions, export a sanitized gallery, archive the exporter XML and parameter metadata, and run the same assertions. If that historical host cannot be provisioned reproducibly, maintain the blocked status rather than substituting a modern non-KIPI host.
