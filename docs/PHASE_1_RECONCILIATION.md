# Phase 1 reconciliation — Revision 1

**Assessment date:** 2026-12-08  
**Current revision:** 1 of 3  
**Modernization repository:** `KappaKorn1111/SimpleRounded-HTML-Export-2.0`  
**Development target:** `modernization-v2`  
**Revision branch:** `compatibility-baseline-import`  
**PR:** [#1](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/pull/1), draft, targeting `modernization-v2`.

## Branch and source control

The upstream `enaut/Kipi-SimpleRounded-HTMLexport` repository is read-only to the connected GitHub identity and was not modified. The modernization repository is the only writable project. `main` and `modernization-v2` were not overwritten. Existing commits and the draft PR were preserved. Revision changes are committed to the existing PR head branch so they remain isolated from the target branch.

The revision work is on `compatibility-baseline-import`, the head of PR #1. A separate local developer checkout and uncommitted working tree were not available for inspection.

## Reconciliation table

| Requirement | Existing evidence | Status | Remaining work |
|---|---|---|---|
| Repository inventory | Upstream master file list and modernization branch tree inspected; see [inventory](REPOSITORY_INVENTORY.md) | Complete for remote tracked files | Inspect preview binaries visually if required |
| XSLT architecture | Original XSLT 1.0 source inspected and executed with libxslt 1.1.39 | Complete for standalone baseline | Verify host-side parameter injection |
| KIPI parameters | Ten desktop-file identifiers, types, defaults, and range asserted; values passed to xsltproc | Partial | Actual exporter defaults/injection require host |
| CSS dependencies | Original and generated CSS inspected; generated CSS parser passes | Partial | Browser visual validation |
| JavaScript dependencies | Original JS inspected; Node syntax check configured | Partial | Browser execution and event-handler behavior |
| Gallery output | Output names, files, links, media refs, and pagination asserted | Partial | Empty-gallery dangling link remains |
| Compatibility | 50 synthetic transformations passed; no host runtime | Partial | Actual digiKam/KIPI integration fixture |
| Security | Controlled XXE, path traversal, URL-scheme, overwrite, and metadata probes executed | Partial; confirmed findings, dependency scan/network/resource tests outstanding | Complete remaining checks and plan remediation |
| Accessibility | Generated image alt attributes and contrast measured | Partial; contrast fails | Keyboard, screen-reader, browser and responsive tests |
| Performance baseline | Five repetitions × ten checked-in scenarios, median wall time/RSS and output sizes recorded | Complete for synthetic baseline | Real-host and browser performance |
| Regression tests | Ten checked-in XML fixtures and valid SVG asset; executable suite run | Partial; 5 empty-gallery assertions fail | Resolve or explicitly approve documented legacy behavior before gate |
| Release readiness | License preserved; no release build or host compatibility proof | Incomplete | Complete all gates and host verification |

## Executable verification

Latest completed CI run: [48091354404](https://github.com/KappaKorn1111/SimpleRounded-HTML-Export-2.0/actions/runs/48091354404), on commit `acb3f04d5784c0f3d71d75239928182aff41deae`. It completed with exit code 1 because required empty-gallery output assertions failed. It did **not** fail to launch the script. The workflow invokes `bash scripts/validate.sh`, resolving the earlier `Permission denied` launch failure.

Verified processor versions:

- libxml 2.9.14
- libxslt 1.1.39
- libexslt 0.8.21

The independent EXSLT `exsl:document` probe passed. All 50 original-theme transformations completed successfully. Output assertions passed 45/50 runs; the five failures were all the empty-gallery dangling `CollectionsPage2.html` link. Generated XHTML and CSS parser checks passed. The baseline JSON report was uploaded as artifact ID `16182276397`.

## Security and accessibility findings

Controlled probes confirmed local external entity expansion, EXSLT output path traversal, emission of a `javascript:` homepage URL, and replacement of a pre-existing generated CSS file. Special metadata markup remained escaped.

Generated image elements had alt attributes. The measured `urlColor` on `navigationColor` contrast ratio was 2.145:1, below the WCAG 2.2 AA 4.5:1 normal-text threshold. Keyboard, screen-reader, focus, and browser responsive behavior were not manually tested.

## Performance baseline

Ten checked-in synthetic scenarios were executed five times each. Latest aggregate run median transformation time was 0.00452 seconds and median peak RSS was 7,600 KiB. Detailed per-fixture output metrics are in [PERFORMANCE_BASELINE.md](PERFORMANCE_BASELINE.md). These measurements do not include browser rendering or real KIPI exports.

## Roadmap preservation

The original 12-prompt roadmap was not present in the repository. Prior material recovered the roadmap title and Prompt 01 only; Prompts 02–12 could not be retrieved. See [ROADMAP_RECOVERY.md](ROADMAP_RECOVERY.md). No substitute phases were invented.

## Phase 1 verdict

**NEEDS REVISION**

Specific blockers:
1. The empty-gallery fixture emits a link to nonexistent `CollectionsPage2.html`; five of five repeated assertions fail.
2. Actual digiKam/KIPI host integration is unavailable and not demonstrated.
3. WCAG contrast fails at 2.145:1 for the tested URL/navigation color pair; manual browser/assistive-technology checks remain outstanding.
4. Security probes confirm high-severity baseline risks requiring explicit remediation planning.
5. External-network access, dependency vulnerability scanning, and resource-exhaustion testing remain outstanding.
6. The exact approved 12-prompt roadmap remains incomplete.

**Phase 2 is not authorized.** No Phase 2 infrastructure completion report is claimed. The original XSLT, KIPI metadata, CSS, and JavaScript application source were not modified.
