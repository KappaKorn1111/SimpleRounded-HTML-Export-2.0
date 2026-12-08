"""Fail-closed quota-backed Linux publication root.

The caller must mount a dedicated tmpfs with size<=128MiB and nr_inodes<=20000.
The same filesystem holds temporary exports and published galleries.
No cross-filesystem copy or non-atomic fallback is supported.
"""
import ctypes
import errno
import os
from pathlib import Path

MAX_BYTES = 128 * 1024 * 1024
MAX_INODES = 20000

class StorageError(RuntimeError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(detail)

def require_quota_root(value):
    root = Path(value).resolve(strict=True)
    if not root.is_dir() or root.is_symlink():
        raise StorageError("STORAGE_UNAVAILABLE", "Root must be a real directory")
    # Exact mountpoint, not merely a subdirectory on a shared tmpfs.
    mount = None
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        fields = line.split(" ")
        if len(fields) < 10 or " - " not in line:
            continue
        mountpoint = fields[4].replace("\\040", " ")
        if mountpoint == str(root):
            mount = line.split(" - ", 1)[1].split(" ")
            break
    if mount is None or mount[0] != "tmpfs":
        raise StorageError("STORAGE_UNAVAILABLE", "Dedicated tmpfs mount required")
    st = os.statvfs(root)
    if (st.f_frsize * st.f_blocks > MAX_BYTES or
            st.f_files > MAX_INODES or st.f_files <= 0):
        raise StorageError("STORAGE_UNAVAILABLE", "Storage size or inode quota exceeds policy")
    if not os.access(root, os.W_OK | os.X_OK):
        raise StorageError("STORAGE_UNAVAILABLE", "Quota root is not writable")
    return root

def publish_noreplace(staged, final):
    staged, final = Path(staged), Path(final)
    if staged.parent != final.parent:
        raise StorageError("PUBLICATION_FAILURE", "Same-directory publication required")
    if staged.stat().st_dev != final.parent.stat().st_dev:
        raise StorageError("PUBLICATION_FAILURE", "Cross-device publication forbidden")
    libc = ctypes.CDLL(None, use_errno=True)
    libc.renameat2.argtypes = [
        ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_uint
    ]
    libc.renameat2.restype = ctypes.c_int
    result = libc.renameat2(-100, os.fsencode(staged),
                            -100, os.fsencode(final), 1)
    if result != 0:
        error = ctypes.get_errno()
        if error == errno.EEXIST:
            raise StorageError("DESTINATION_EXISTS", "Gallery already published")
        raise StorageError("PUBLICATION_FAILURE", os.strerror(error))
    return final
