"""Project-local I/O primitives. Never truncate an existing sidecar."""
import os
import stat
import tempfile
import uuid
from contextlib import ExitStack, contextmanager
from pathlib import Path

from .exceptions import StorageSecurityError


def _checked(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    valid = stat.S_ISDIR(info.st_mode) if directory else (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    )
    if not valid or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise StorageSecurityError(f"Unsafe storage entry: {path}")
    return info


def _verify(path, expected, directory=False):
    actual = _checked(path, directory)
    if actual is None or not os.path.samestat(expected, actual):
        raise StorageSecurityError(f"Storage entry changed: {path}")


def _pin_windows(path, stack):
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                       wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
    create.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    # OPEN_EXISTING, BACKUP_SEMANTICS | OPEN_REPARSE_POINT, no FILE_SHARE_DELETE.
    handle = create(str(path), 0, 3, None, 3, 0x02200000, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    stack.callback(kernel.CloseHandle, handle)


@contextmanager
def _pinned(directory, create=False):
    """Walk from the root without following directory links."""
    directory = directory.absolute()
    if os.name == "nt" and any(":" in name or name.endswith((" ", ".")) for name in directory.parts[1:]):
        raise StorageSecurityError("Ambiguous storage directory")
    if ".." in directory.parts:
        raise StorageSecurityError("Parent traversal in storage directory")
    with ExitStack() as stack:
        fd = None
        for part in (*reversed(directory.parents), directory):
            if part == Path(part.anchor) and os.name == "nt":
                continue
            name = part.name or part.anchor
            if create and _checked(part, True) is None:
                try:
                    os.mkdir(part if fd is None else name, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            _checked(part, True)
            if os.name == "nt":
                _pin_windows(part, stack)
                _checked(part, True)
            else:
                fd = os.open(name, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY, dir_fd=fd)
                stack.callback(os.close, fd)
                _verify(part, os.fstat(fd), True)
        yield fd


@contextmanager
def _opened(path, guard=False):
    with _pinned(path.parent) as fd:
        _checked(path)
        flags = os.O_RDWR | os.O_CREAT if guard else os.O_RDONLY
        flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
        raw = os.open(path if fd is None else path.name, flags, 0o600, dir_fd=fd)
        with os.fdopen(raw, "r+b" if guard else "rb") as stream:
            _verify(path, os.fstat(raw))
            yield stream


def _read_text(path):
    with _opened(path) as source:
        return source.read().decode("utf-8")


def _remove(path, expected):
    with _pinned(path.parent) as fd:
        _verify(path, expected)
        os.unlink(path if fd is None else path.name, dir_fd=fd)


@contextmanager
def _staged(path, *, before_publish=None):
    """Keep cleanup and publication tied to the created file and parent."""
    with _pinned(path.parent, create=True) as fd:
        previous = _checked(path)
        if fd is None:
            raw, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
            temp = Path(name)
        else:
            temp = path.with_name(f".{uuid.uuid4().hex}.tmp")
            raw = os.open(temp.name, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=fd)
        identity = os.fstat(raw)
        published = False
        try:
            with os.fdopen(raw, "wb") as stream:
                yield stream
                stream.flush()
                if previous and fd is not None:
                    os.fchmod(raw, stat.S_IMODE(previous.st_mode))
                os.fsync(raw)
            if before_publish is not None:
                before_publish()
            _verify(temp, identity)
            if previous:
                _verify(path, previous)
            elif _checked(path) is not None:
                raise StorageSecurityError(f"Unexpected storage entry: {path}")
            if fd is None:
                os.replace(temp, path)
            else:
                _verify(path.parent, os.fstat(fd), True)
                os.replace(temp.name, path.name, src_dir_fd=fd, dst_dir_fd=fd)
            published = True
        finally:
            if not published:
                try:
                    _remove(temp, identity)
                except (OSError, StorageSecurityError):
                    pass
