"""Durable, atomic publication of an already validated quota-backed gallery."""
import ctypes
import errno
import hashlib
import json
import os
import re
import secrets
from pathlib import Path
import shutil
import stat
import tempfile

from quota_storage import MAX_BYTES, MAX_INODES, StorageError, publish_noreplace
from secure_export import path_parts

MANIFEST = "gallery-manifest.json"
MAX_FILE_BYTES = 16 * 1024 * 1024

class DurablePublicationError(RuntimeError):
    def __init__(self, code, detail, published_path=None):
        self.code = code
        self.published_path = published_path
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

def _open_dir_no_symlinks(value, code):
    """Open an existing directory path component-by-component with O_NOFOLLOW."""
    absolute = Path(os.path.abspath(os.fspath(value)))
    if any(part in (".", "..") for part in absolute.parts):
        raise DurablePublicationError(code, "Unsafe directory path")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        for part in absolute.parts[1:]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
            os.close(fd)
            fd = nxt
        resolved = Path(os.readlink(f"/proc/self/fd/{fd}"))
        return fd, resolved
    except OSError as exc:
        os.close(fd)
        raise DurablePublicationError(code, "Directory path is unavailable or contains a symlink") from exc

def _load_manifest(source_fd):
    try:
        manifest_fd = os.open(MANIFEST, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=source_fd)
    except OSError as exc:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Validated manifest is missing or unsafe") from exc
    try:
        st = os.fstat(manifest_fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > 4 * 1024 * 1024:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest must be a bounded single-link regular file")
        with os.fdopen(manifest_fd, "rb", closefd=False) as handle:
            raw = handle.read(4 * 1024 * 1024 + 1)
    finally:
        os.close(manifest_fd)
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
        if item["bytes"] > MAX_FILE_BYTES:
            raise DurablePublicationError("FILE_SIZE_LIMIT", "Manifest file exceeds individual-file policy")
        if not isinstance(item["sha256"], str) or not re.fullmatch(r"[0-9a-fA-F]{64}", item["sha256"]):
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
    if len(entries) + len(directories) + 2 > MAX_INODES:
        raise DurablePublicationError("FILE_COUNT_LIMIT", "Validated gallery exceeds persistent output-object policy")
    return raw, entries

def _source_file(source_fd, relative):
    """Open a manifest-authorized source through stable directory descriptors."""
    parts = relative.split("/")
    current = os.dup(source_fd)
    try:
        for part in parts[:-1]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=current)
            os.close(current)
            current = nxt
        file_fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=current)
        st = os.fstat(file_fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            os.close(file_fd)
            raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest source must be a single-link regular file")
        return file_fd
    except OSError as exc:
        raise DurablePublicationError("MANIFEST_MISMATCH", "Manifest source missing or unsafe: " + relative) from exc
    finally:
        os.close(current)

def _publish_noreplace_at(parent_fd, stage_name, final_name):
    libc = ctypes.CDLL(None, use_errno=True)
    libc.renameat2.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    libc.renameat2.restype = ctypes.c_int
    if libc.renameat2(parent_fd, os.fsencode(stage_name), parent_fd, os.fsencode(final_name), 1) != 0:
        error = ctypes.get_errno()
        if error == errno.EEXIST:
            raise StorageError("DESTINATION_EXISTS", "Gallery already published")
        raise StorageError("PUBLICATION_FAILURE", os.strerror(error))

def _fsync_tree(stage):
    directories = [stage] + [p for p in stage.rglob("*") if p.is_dir()]
    for directory in sorted(directories, key=lambda p: len(p.parts), reverse=True):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

def _fsync_parent(parent_fd):
    os.fsync(parent_fd)

def publish_durable(source_gallery, persistent_parent, name):
    """Copy validated content, fsync it, then publish atomically without replacement."""
    source_fd = parent_fd = None
    stage = None
    published = None
    try:
        source_fd, _ = _open_dir_no_symlinks(source_gallery, "MANIFEST_MISMATCH")
        parent_fd, parent_display = _open_dir_no_symlinks(persistent_parent, "INVALID_DESTINATION")
        name = path_parts(name)[0]
        if name.startswith(".sr-stage-") or name.startswith("gallery-"):
            raise DurablePublicationError("INVALID_DESTINATION", "Reserved publication name")
        manifest_raw, entries = _load_manifest(source_fd)

        for _ in range(8):
            stage_name = ".sr-stage-" + secrets.token_hex(12)
            try:
                os.mkdir(stage_name, 0o700, dir_fd=parent_fd)
                break
            except FileExistsError:
                continue
        else:
            raise DurablePublicationError("PUBLICATION_FAILURE", "Unable to allocate private staging directory")

        stage = Path(f"/proc/self/fd/{parent_fd}") / stage_name
        total_written = 0
        file_count = 0

        for item in entries:
            relative = item["path"]
            source_file_fd = _source_file(source_fd, relative)
            destination = stage.joinpath(*relative.split("/"))
            destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            try:
                with os.fdopen(source_file_fd, "rb", closefd=True) as source_handle, destination.open("xb") as sink:
                    copied, digest = _digest_stream(source_handle, sink, item["bytes"], item["sha256"].lower())
                    total_written += copied
                    file_count += 1
                    if copied > MAX_FILE_BYTES:
                        raise DurablePublicationError("FILE_SIZE_LIMIT", "Persistent file exceeds individual-file policy")
                    if total_written + len(manifest_raw) > MAX_BYTES:
                        raise DurablePublicationError("STORAGE_QUOTA", "Persistent staging exceeded byte policy")
                    sink.flush()
                    os.fsync(sink.fileno())
            except OSError as exc:
                if exc.errno in (errno.ENOSPC, errno.EDQUOT, errno.EFBIG):
                    raise DurablePublicationError("STORAGE_QUOTA", "Persistent filesystem rejected bounded transfer") from exc
                raise
            if destination.stat().st_size != item["bytes"] or digest != item["sha256"].lower():
                raise DurablePublicationError("DIGEST_MISMATCH", "Persistent copy validation failed")

        manifest_dest = stage / MANIFEST
        with manifest_dest.open("xb") as handle:
            handle.write(manifest_raw)
            handle.flush()
            os.fsync(handle.fileno())

        if total_written + len(manifest_raw) > MAX_BYTES:
            raise DurablePublicationError("STORAGE_QUOTA", "Persistent staging exceeded final policy")

        for item in entries:
            dest = stage.joinpath(*item["path"].split("/"))
            if dest.stat().st_size != item["bytes"]:
                raise DurablePublicationError("MANIFEST_MISMATCH", "Persistent destination size mismatch")
            if hashlib.sha256(dest.read_bytes()).hexdigest() != item["sha256"].lower():
                raise DurablePublicationError("DIGEST_MISMATCH", "Persistent destination digest mismatch")
        if manifest_dest.read_bytes() != manifest_raw:
            raise DurablePublicationError("MANIFEST_MISMATCH", "Persistent manifest mismatch")

        _fsync_tree(stage)
        _publish_noreplace_at(parent_fd, stage_name, name)
        published = parent_display / name
        stage = None
        try:
            _fsync_parent(parent_fd)
        except OSError as exc:
            raise DurablePublicationError(
                "PUBLISHED_DURABILITY_UNCERTAIN",
                "Gallery was atomically published but parent-directory fsync failed",
                published_path=published,
            ) from exc
        return published
    finally:
        if stage is not None and stage.exists():
            shutil.rmtree(stage)
        if source_fd is not None:
            os.close(source_fd)
        if parent_fd is not None:
            os.close(parent_fd)
