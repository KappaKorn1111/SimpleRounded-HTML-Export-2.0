"""Linux x86_64/aarch64 Landlock ABI 3+ write confinement."""
import ctypes
import os
import platform
import sys

def confine_writes(root):
    if sys.platform != "linux" or platform.machine() not in ("x86_64","aarch64"):
        raise RuntimeError("Unsupported confinement platform")
    libc = ctypes.CDLL(None, use_errno=True)
    libc.syscall.restype = ctypes.c_long
    def call(number, *args):
        result = libc.syscall(ctypes.c_long(number), *args)
        if result < 0:
            raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))
        return result
    abi = call(444, ctypes.c_void_p(), ctypes.c_size_t(0), ctypes.c_uint(1))
    if abi < 3:
        raise RuntimeError("Landlock ABI 3 required")
    # WRITE_FILE, REMOVE_DIR/FILE, MAKE_* (including symlinks), REFER, TRUNCATE.
    rights = (1<<1) | sum(1<<i for i in range(4,15))
    class Ruleset(ctypes.Structure):
        _fields_ = [("handled_access_fs", ctypes.c_uint64)]
    class PathRule(ctypes.Structure):
        _pack_ = 1
        _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]
    attr = Ruleset(rights)
    fd = call(444, ctypes.byref(attr), ctypes.c_size_t(ctypes.sizeof(attr)), ctypes.c_uint(0))
    parent = os.open(root, os.O_PATH | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        rule = PathRule(rights, parent)
        call(445, ctypes.c_int(fd), ctypes.c_int(1), ctypes.byref(rule), ctypes.c_uint(0))
        if libc.prctl(38, 1, 0, 0, 0) != 0:
            raise OSError(ctypes.get_errno(), "no_new_privs failed")
        call(446, ctypes.c_int(fd), ctypes.c_uint(0))
    finally:
        os.close(parent)
        os.close(fd)
