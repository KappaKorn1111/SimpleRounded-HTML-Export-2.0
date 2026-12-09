# Phase 3 security architecture

This document describes the final Phase 3 architecture. Historical intermediate designs are intentionally omitted.

## A. Modernized SimpleRounded theme

The product remains the SimpleRounded HTML export theme.

- `SimpleRounded/template.xsl` is the immutable upstream compatibility baseline.
- `SimpleRounded/template-hardened.xsl` is the Phase 3 candidate.
- The candidate remains XSLT 1.0 and uses the existing EXSLT secondary-document mechanism.
- Theme parameter names remain the historical KIPI contract.
- Security-motivated theme changes include fixed/reserved output naming, safe homepage URL emission, and corrected nested image-page references.
- The theme itself is not an operating-system sandbox.

## B. Optional hardened standalone export runtime

The supplementary Linux runtime is implemented by:

- `scripts/secure_export.py`
- `scripts/linux_confinement.py`
- `scripts/gallery_pipeline.py`
- `scripts/quota_storage.py`
- `scripts/durable_publication.py`

### Processing boundary

1. The parent performs only bounded input acquisition and trusted orchestration.
2. A worker applies resource limits before untrusted XML parsing.
3. Landlock confines worker writes to the private export root.
4. libseccomp denies socket creation/network operations and unnecessary process creation.
5. lxml parsing disables entity resolution, DTD loading, network access, recovery, and `huge_tree`; a deny resolver rejects external resources.
6. libxslt access control denies file/network reads and network writes. EXSLT file writes remain enabled only inside the confined private output root.
7. Gallery structure, parameters, URLs, filenames, nesting and collision-sensitive destinations are validated before transformation.

### Resource policy

- XML input: 16 MiB.
- Images: 5,000.
- Collections: 500.
- Worker CPU: 20 seconds.
- Parent wall timeout: 30 seconds.
- Worker virtual address space: 512 MiB.
- Individual output/media file: 16 MiB.
- Aggregate bounded-generation storage: 128 MiB.
- Bounded-generation inode ceiling: 20,000.

The aggregate generation boundary is a dedicated Linux tmpfs. There is no fallback to an ordinary unbounded directory.

### Trusted media and manifest model

The XML cannot select an arbitrary host source root. A trusted integration layer supplies the media root. Files are opened relative to stable directory descriptors with `O_NOFOLLOW`; media destinations are validated for traversal, file/directory conflicts and Unicode/case-fold collisions.

After the complete gallery is produced, local HTML resource references are checked and `gallery-manifest.json` records authorized relative paths, byte sizes and SHA-256 digests.

### Durable publication

Validated tmpfs output is copied into a private directory on the caller-selected persistent filesystem.

The durable transfer:
- copies only manifest-authorized regular single-link files;
- traverses source paths through directory-relative no-follow descriptors;
- enforces the 16 MiB individual-file and 128 MiB aggregate policies;
- validates SHA-256 syntax, size and digest during and after copying;
- fsyncs files and staging directories;
- publishes with Linux `renameat2(RENAME_NOREPLACE)` relative to a stable destination-parent descriptor;
- fsyncs the parent directory after rename.

Failures before rename do not publish. If rename succeeds but the final parent-directory fsync fails, the runtime reports `PUBLISHED_DURABILITY_UNCERTAIN` and returns the published path in the exception rather than falsely reporting that nothing was published.

## C. Historical digiKam/KIPI compatibility mode

digiKam 5.9.0 is a separate trust boundary.

The historical host loads theme metadata, creates gallery input, invokes libxml2/libxslt/EXSLT, and writes gallery files using its own process. The standalone Landlock, seccomp, tmpfs and worker restrictions are **not** applied to that host.

Phase 3 therefore records security status separately for:

- hardened standalone runtime; and
- legacy digiKam/KIPI host.

The archived compatibility environment is openSUSE Leap 15.0 with digiKam 5.9.0 and matching KIPI packages. Actual host-integration evidence must be treated independently from package inventory and from standalone regression tests.

## Supported hardened platform

The verified standalone target is Linux x86_64/aarch64 with:

- Landlock ABI 3 or newer for the configured filesystem policy;
- libseccomp 2;
- Linux `renameat2(RENAME_NOREPLACE)`;
- a dedicated quota-sized tmpfs mount for bounded generation;
- Python/lxml/libxml2/libxslt versions recorded by `tests/processor_security_report.py`.

Mandatory controls fail closed when unavailable.

## Known limitations

- Persistent publication requires a same-filesystem atomic rename inside the destination parent; no cross-filesystem rename is claimed atomic.
- A host crash or SIGKILL can leave a private staging directory, but it is not published under the requested gallery name.
- The standalone runtime copies image bytes; it does not perform codec validation or image conversion.
- Accessibility defects recorded by Phase 3 remain assigned to Phases 4 and 5; Phase 3 makes no WCAG-conformance claim.
- Legacy host protections are limited to what the historical application and hardened theme themselves provide.
