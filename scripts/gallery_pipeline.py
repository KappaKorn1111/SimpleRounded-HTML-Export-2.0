"""Complete gallery export on a dedicated, quota-limited publication filesystem.

No silent fallback to ordinary directories: provision a private tmpfs
(size=128m,nr_inodes=20000) at the publication root before calling.
The media source is trusted/configured, never chosen by the XML.
"""
import errno
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import shutil
import stat
import unicodedata
from urllib.parse import unquote, urlsplit

from quota_storage import require_quota_root, publish_noreplace, StorageError, MAX_BYTES, MAX_INODES
from secure_export import export, path_parts

MAX_MEDIA_FILE = 16 * 1024 * 1024

class GalleryError(RuntimeError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)

def checked_source(root_fd, relative):
    """Open a regular media file below a configured trusted root, without symlinks."""
    parts = path_parts(relative, nested=True)
    fd = os.dup(root_fd)
    try:
        for part in parts[:-1]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
            os.close(fd)
            fd = nxt
        source = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
        if not stat.S_ISREG(os.fstat(source).st_mode):
            os.close(source)
            raise GalleryError("INVALID_MEDIA_SOURCE", "Media must be a regular file")
        return source
    finally:
        os.close(fd)

def normalized_key(path):
    return unicodedata.normalize("NFC", path).casefold()

def safe_output_files(stage):
    """Reject unexpected links and Unicode/case-insensitive name collisions."""
    seen = set()
    files = {}
    directories = 0
    for path in stage.rglob("*"):
        if path.is_symlink():
            raise GalleryError("OUTPUT_INTEGRITY", "Output contains a symbolic link")
        relative = path.relative_to(stage).as_posix()
        key = normalized_key(relative)
        if key in seen:
            raise GalleryError("OUTPUT_COLLISION", "Normalized file or directory collision")
        seen.add(key)
        if path.is_file():
            files[relative] = path
        elif path.is_dir():
            directories += 1
        else:
            raise GalleryError("OUTPUT_INTEGRITY", "Unexpected filesystem entry")
    if len(files) + directories > MAX_INODES:
        raise GalleryError("FILE_COUNT_LIMIT", "Excessive output files")
    return files

def copy_media(stage, trusted_source):
    manifest_path = stage / ".sr-media.json"
    if not manifest_path.is_file():
        raise GalleryError("OUTPUT_INTEGRITY", "Missing trusted worker media manifest")
    if manifest_path.stat().st_size > 2 * 1024 * 1024:
        raise GalleryError("OUTPUT_INTEGRITY", "Worker manifest is excessive")
    inventory = json.loads(manifest_path.read_text(encoding="utf-8"))
    if inventory.get("version") != 1 or not isinstance(inventory.get("media"), list):
        raise GalleryError("OUTPUT_INTEGRITY", "Unsupported worker manifest")
    paths = inventory["media"]
    if len(paths) > 15000:
        raise GalleryError("FILE_COUNT_LIMIT", "Excessive media inventory")
    generated = safe_output_files(stage)
    existing = {normalized_key(item) for item in generated}
    directories = {normalized_key(p.relative_to(stage).as_posix())
                   for p in stage.rglob("*") if p.is_dir()}
    normalized = set()
    for relative in paths:
        if not isinstance(relative, str):
            raise GalleryError("INVALID_MEDIA_SOURCE", "Invalid media record")
        rel = "/".join(path_parts(relative, nested=True))
        key = normalized_key(rel)
        if key in normalized:
            raise GalleryError("OUTPUT_COLLISION", "Duplicate normalized media filename")
        if key in existing or key in directories:
            raise GalleryError("OUTPUT_COLLISION", "Media collides with existing output")
        segments = rel.split("/")
        for index in range(1, len(segments)):
            prefix = normalized_key("/".join(segments[:index]))
            if prefix in existing or prefix in normalized:
                raise GalleryError("OUTPUT_COLLISION", "Media parent collides with file")
        if any(other.startswith(key + "/") for other in normalized):
            raise GalleryError("OUTPUT_COLLISION", "Media file collides with media directory")
        normalized.add(key)
    source_root = Path(trusted_source)
    if source_root.is_symlink() or not source_root.is_dir():
        raise GalleryError("INVALID_MEDIA_SOURCE", "Trusted source root must be a real directory")
    root_fd = os.open(source_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        for relative in paths:
            rel = "/".join(path_parts(relative, nested=True))
            dest = stage.joinpath(*rel.split("/"))
            dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                fd = checked_source(root_fd, rel)
            except (OSError, ValueError) as exc:
                raise GalleryError("MISSING_MEDIA", "Authorized media is unavailable") from exc
            try:
                with os.fdopen(fd, "rb", closefd=True) as source:
                    if os.fstat(source.fileno()).st_size > MAX_MEDIA_FILE:
                        raise GalleryError("FILE_SIZE_LIMIT", "Media exceeds per-file policy")
                    with dest.open("xb") as sink:
                        copied = 0
                        while True:
                            block = source.read(64 * 1024)
                            if not block:
                                break
                            copied += len(block)
                            if copied > MAX_MEDIA_FILE:
                                raise GalleryError("FILE_SIZE_LIMIT", "Media exceeds per-file policy")
                            sink.write(block)
            except OSError as exc:
                if exc.errno in (errno.ENOSPC, errno.EDQUOT, errno.EFBIG):
                    raise GalleryError("STORAGE_QUOTA", "Hard storage boundary reached") from exc
                raise
    finally:
        os.close(root_fd)
    manifest_path.unlink()

class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.refs.append(attrs["href"])
        elif tag in ("img", "script") and "src" in attrs:
            self.refs.append(attrs["src"])
        elif tag == "link" and "href" in attrs:
            self.refs.append(attrs["href"])

def validate_gallery(stage):
    files = safe_output_files(stage)
    for required in ("index.html", "SimpleRounded/layout.css",
                     "SimpleRounded/niftyCorners.css", "SimpleRounded/niftycube.js"):
        if required not in files:
            raise GalleryError("OUTPUT_INTEGRITY", "Missing mandatory output: " + required)
    for relative, path in files.items():
        if not relative.endswith(".html"):
            continue
        parser = References()
        parser.feed(path.read_text(encoding="utf-8"))
        for ref in parser.refs:
            u = urlsplit(ref)
            if u.scheme in ("https", "http") and u.netloc:
                continue
            if u.scheme or u.netloc or u.path.startswith("/"):
                raise GalleryError("OUTPUT_INTEGRITY", "Unsafe generated resource reference")
            if not u.path:
                continue
            destination = (path.parent / unquote(u.path)).resolve()
            if not destination.is_relative_to(stage.resolve()) or not destination.is_file():
                raise GalleryError("OUTPUT_INTEGRITY", "Broken generated local reference: " + ref)
    metadata = []
    total = 0
    for relative, path in sorted(files.items()):
        size = path.stat().st_size
        total += size
        metadata.append({"path": relative, "bytes": size,
                         "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    manifest = {"schema": 1, "manifest": {"path": "gallery-manifest.json"}, "files": metadata}
    manifest_bytes = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    if total + len(manifest_bytes) > MAX_BYTES:
        raise GalleryError("STORAGE_QUOTA", "Output exceeds aggregate policy")
    if len(metadata) + 1 + sum(p.is_dir() for p in stage.rglob("*")) > MAX_INODES:
        raise GalleryError("FILE_COUNT_LIMIT", "Output exceeds file-count policy")
    (stage / "gallery-manifest.json").write_bytes(manifest_bytes)
    return metadata

def produce_gallery(xml_data, quota_root, name, trusted_media_root, params=None):
    """Return complete published directory; never overwrite an existing gallery."""
    root = require_quota_root(quota_root)
    name = path_parts(name)[0]
    if name.startswith("gallery-"):
        raise GalleryError("INVALID_DESTINATION", "Reserved staging prefix")
    stage = None
    try:
        stage = export(xml_data, root, params)
        copy_media(stage, trusted_media_root)
        validate_gallery(stage)
        final = root / name
        return publish_noreplace(stage, final)
    except (OSError, StorageError) as exc:
        if isinstance(exc, OSError) and exc.errno in (errno.ENOSPC, errno.EDQUOT, errno.EFBIG):
            raise GalleryError("STORAGE_QUOTA", "Hard storage boundary reached") from exc
        raise
    finally:
        if stage is not None and stage.exists():
            shutil.rmtree(stage)

if __name__ == "__main__":
    import argparse
    from secure_export import DEFAULTS
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("xml", type=Path)
    cli.add_argument("quota_mount", type=Path)
    cli.add_argument("gallery_name")
    cli.add_argument("trusted_media_root", type=Path)
    cli.add_argument("--param", action="append", default=[],
                     help="Existing KIPI parameter as KEY=VALUE; may be repeated")
    args = cli.parse_args()
    params = {}
    for assignment in args.param:
        key, separator, value = assignment.partition("=")
        if separator != "=" or key not in DEFAULTS:
            cli.error("Unknown or malformed parameter: " + assignment)
        params[key] = value
    with args.xml.open("rb") as source:
        payload = source.read(16*1024*1024+1)
    print(produce_gallery(payload, args.quota_mount, args.gallery_name,
                          args.trusted_media_root, params))
