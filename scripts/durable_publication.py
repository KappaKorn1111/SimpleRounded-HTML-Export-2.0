"""Durable, atomic publication of an already validated quota-backed gallery."""
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

from quota_storage import MAX_BYTES, MAX_INODES, StorageError, publish_noreplace
from secure_export import path_parts

MANIFEST = "gallery-manifest.json"

class DurablePublicationError(RuntimeError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)

def _digest_stream(source, sink, expected_size, expected_digest):
    digest = hashlib.sha256()
    copied = 0
    while True:
        block = source.read(64 * 1024)
        if not block:
            break
        copied += len(block)
        if copied > expected_size:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Source grew beyond manifest")
        sink.write(block)
        digest.update(block)
    if copied != expected_size or digest.hexdigest() != expected_digest:
        raise DurablePublicationError("DIGEST_MISMATCH", "Source content does not match validated manifest")
    return copied, digest.hexdigest()

def _safe_parent(value):
    parent = Path(value)
    if parent.is_symlink():
        raise DurablePublicationError("INVALID_DESTINATION", "Persistent destination parent must not be a symlink")
    parent = parent.resolve(strict=True)
    if not parent.is_dir():
        raise DurablePublicationError("INVALID_DESTINATION", "Persistent destination parent must be a directory")
    fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)
    os.close(fd)
    return parent

def _load_manifest(source):
    path = source / MANIFEST
    if path.is_symlink() or not path.is_file():
        raise DurablePublicationError("MANIFEST_MISMATCH", "Validated manifest is missing")
    raw = path.read_bytes()
    if len(raw) > 4 * 1024 * 1024:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest is excessive")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest is not valid JSON") from exc
    if data.get("schema") != 1 or not isinstance(data.get("files"), list):
        raise DurablePublicationError("MANIFEST_MISMATCH", "Unsupported manifest schema")
    if data.get("manifest", {}).get("path") != MANIFEST:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest does not authorize itself")
    seen = set()
    total = len(raw)
    entries = []
    for item in data["files"]:
        if set(item) != {"path","bytes","sha256"}:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Malformed manifest entry")
        relative = item["path"]
        if not isinstance(relative, str):
            raise DurablePublicationError("MANIFEST_MISMATCH", "Invalid path entry")
        normalized = "/".join(path_parts(relative, nested=True))
        if normalized != relative or relative == MANIFEST or relative in seen:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Duplicate or invalid manifest path")
        if not isinstance(item["bytes"], int) or item["bytes"] < 0:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Invalid manifest size")
        if not isinstance(item["sha256"], str) or len(item["sha256"]) != 64:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Invalid manifest digest")
        seen.add(relative)
        total += item["bytes"]
        entries.append(item)
    if total > MAX_BYTES:
        raise DurablePublicationError("STORAGE_QUOTA", "Validated gallery exceeds persistent transfer policy")
    directories = set()
    for item in entries:
        parts = item["path"].split("/")[:-1]
        for index in range(1, len(parts) + 1):
            directories.add("/".join(parts[:index]))
    if len(entries) + len(directories) + 1 > MAX_INODES:
        raise DurablePublicationError("FILE_COUNT_LIMIT", "Validated gallery exceeds persistent inode policy")
    return raw, entries

def _source_file(source_root, relative):
    path = source_root.joinpath(*relative.split("/"))
    if path.is_symlink() or not path.is_file():
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest source missing or unsafe: " + relative)
    st = path.stat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest source must be a single-link regular file")
    return path

def _fsync_tree(stage):
    directories = [stage] + [p for p in stage.rglob("*") if p.is_dir()]
    for directory in sorted(directories, key=lambda p: len(p.parts), reverse=True):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

def publish_durable(source_gallery, persistent_parent, name):
    """Copy only validated-manifest content, fsync it, then atomically publish without replacement."""
    source = Path(source_gallery)
    if source.is_symlink() or not source.is_dir():
        raise DurablePublicationError("MANIFEST_MISMATCH", "Validated source gallery is unavailable")
    parent = _safe_parent(persistent_parent)
    name = path_parts(name)[0]
    if name.startswith(".sr-stage-") or name.startswith("gallery-"):
        raise DurablePublicationError("INVALID_DESTINATION", "Reserved publication name")
    manifest_raw, entries = _load_manifest(source)
    stage = Path(tempfile.mkdtemp(prefix=".sr-stage-", dir=parent))
    os.chmod(stage, 0o700)
    total_written = 0
    file_count = 0
    try:
        for item in entries:
            relative = item["path"]
            src = _source_file(source, relative)
            destination = stage.joinpath(*relative.split("/"))
            destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with src.open("rb") as source_handle, destination.open("xb") as sink:
                copied, digest = _digest_stream(source_handle, sink, item["bytes"], item["sha256"])
                total_written += copied
                file_count += 1
                if total_written + len(manifest_raw) > MAX_BYTES:
                    raise DurablePublicationError("STORAGE_QUOTA", "Persistent staging exceeded byte policy")
                if file_count + 1 > MAX_INODES:
                    raise DurablePublicationError("FILE_COUNT_LIMIT", "Persistent staging exceeded file-count policy")
                sink.flush()
                os.fsync(sink.fileno())
            if destination.stat().st_size != item["bytes"] or digest != item["sha256"]:
                raise DurablePublicationError("DIGEST_MISMATCH", "Persistent copy validation failed")
        manifest_dest = stage / MANIFEST
        with manifest_dest.open("xb") as handle:
            handle.write(manifest_raw)
            handle.flush()
            os.fsync(handle.fileno())
        total_written += len(manifest_raw)
        file_count += 1
        if total_written > MAX_BYTES or file_count > MAX_INODES:
            raise DurablePublicationError("STORAGE_QUOTA", "Persistent staging exceeded final policy")
        # Re-read destination files before publication.
        for item in entries:
            dest = stage.joinpath(*item["path"].split("/"))
            if dest.stat().st_size != item["bytes"]:
                raise DurablePublicationError("MANIFEST_MISMATCH", "Persistent destination size mismatch")
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            if digest != item["sha256"]:
                raise DurablePublicationError("DIGEST_MISMATCH", "Persistent destination digest mismatch")
        if manifest_dest.read_bytes() != manifest_raw:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Persistent manifest mismatch")
        _fsync_tree(stage)
        final = parent / name
        result = publish_noreplace(stage, final)
        parent_fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            os.fsync(parent_fd)
        finally:
            os.close(parent_fd)
        return result
    except (OSError, StorageError) as exc:
        if isinstance(exc, OSError) and exc.errno in (errno.ENOSPC, errno.EDQUOT, errno.EFBIG):
            raise DurablePublicationError("STORAGE_QUOTA", "Persistent filesystem rejected bounded transfer") from exc
        raise
    finally:
        if stage.exists():
            shutil.rmtree(stage)
