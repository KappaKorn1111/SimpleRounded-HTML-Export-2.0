# Regression fixture policy

Fixtures must be actual KIPI HTML Export XML captured from a supported digiKam/KIPI host. Record digiKam, KIPI plugin, and libxslt versions with each fixture. Remove private image metadata and use redistributable media paths.

Required coverage:
- One collection with a small number of images.
- One collection with images below, at, and above the `thumbnailsPerPage` boundary.
- Multiple collections below and above the collection-list pagination boundary.
- Optional/missing original-image metadata and empty descriptions.
- Nested and relative media paths.
- XML-special characters and non-ASCII collection/image names.

For every fixture, execute the original XSLT with the host parameter set. Compare the generated relative-path manifest and normalized assertions for filenames, image references, alt text, navigation, and pagination. Normalize only known serializer differences.

Synthetic XML may be used for isolated unit tests, but it must be labeled synthetic and never presented as captured host output.
