"""
STEPS Storage Core: Atomic File Persistence & Backup Rotation.

Guarantees:
- Zero data loss during crash or sudden shutdown (write to temp file, fsync, atomic rename)
- Multi-generation backup rotation
- Path safety against directory traversal attacks
"""

from __future__ import annotations

import json
import os
import re
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from .boundary import _checked, _opened, _remove, _staged
from .exceptions import StorageError, StorageSecurityError


def validate_path_safety(path: Path | str, base_dir: Optional[Path | str] = None) -> Path:
    """
    Validates that a path does not escape into forbidden system directories
    via path traversal ('../') or malformed components.
    """
    p = Path(path)
    # Check for path traversal substrings
    parts = p.parts
    if any(part == ".." for part in parts):
        raise StorageSecurityError(f"Path traversal detected in path: {path!r}")

    resolved = p.absolute()
    if os.name == "nt" and (":" in p.name or p.name.endswith((" ", "."))):
        raise StorageSecurityError("Ambiguous project filename")
    for parent in reversed(resolved.parents):
        _checked(parent, True)
    _checked(resolved)
    if base_dir is not None:
        base_resolved = Path(base_dir).resolve()
        try:
            resolved.relative_to(base_resolved)
        except ValueError:
            raise StorageSecurityError(f"Path {resolved} escapes allowed base directory {base_resolved}")

    return resolved


BACKUP_DIR_NAME = ".steps_backups"
_CURRENT_BACKUP_DIR = "by-filename"
_BACKUP_TIMESTAMP = re.compile(r"\d{8}_\d{6}_\d{6}")


def _backup_timestamp(backup: Path, key: str) -> Optional[str]:
    """Return the timestamp of ``<key>.<timestamp>.bak`` or None for any other file."""
    name = backup.name
    prefix, suffix = f"{key}.", ".bak"
    if not (name.startswith(prefix) and name.endswith(suffix)):
        return None
    stamp = name[len(prefix):-len(suffix)]
    return stamp if _BACKUP_TIMESTAMP.fullmatch(stamp) else None


def _backups_for_key(backup_dir: Path, key: str) -> List[tuple[str, Path]]:
    """List exact backups for one key, oldest first, ordered by their name timestamp.

    The timestamp in the name is authoritative. ``shutil.copy2`` keeps the
    source modification time, so backups taken within the file system's time
    resolution cannot be ordered by ``st_mtime``.
    """
    for parent in reversed(backup_dir.absolute().parents):
        _checked(parent, True)
    if _checked(backup_dir, True) is None:
        return []
    found = []
    for candidate in backup_dir.iterdir():
        stamp = _backup_timestamp(candidate, key)
        if stamp is not None and _checked(candidate) is not None:
            found.append((stamp, candidate))
    return sorted(found)


def _validate_retention(value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise StorageError("Backup retention must be a non-negative integer.")


def rotate_backups(backup_dir: Path, file_stem: str, max_backups: int = 5) -> None:
    """Remove the oldest backups of one key if their count exceeds max_backups.

    Only files named exactly ``<file_stem>.<timestamp>.bak`` are considered, so
    a project called ``song`` never rotates away the backups of ``song.v2``.
    """
    _validate_retention(max_backups)
    backups = [(path, _checked(path)) for _stamp, path in _backups_for_key(Path(backup_dir), file_stem)]
    while len(backups) > max_backups:
        oldest, identity = backups.pop(0)
        if identity is None:
            continue
        try:
            _remove(oldest, identity)
        except OSError:
            pass


def create_backup_copy(target_path: Path, max_backups: int = 5) -> Optional[Path]:
    """Create a timestamped backup and rotate previous generations."""
    _validate_retention(max_backups)
    backup_path = _copy_backup(target_path)
    if backup_path is not None:
        rotate_backups(backup_path.parent, target_path.name, max_backups=max_backups)
    return backup_path


def _copy_backup(target_path: Path) -> Optional[Path]:
    target_path = validate_path_safety(target_path)
    info = _checked(target_path)
    if not info or info.st_size == 0:
        return None

    backup_dir = target_path.parent / BACKUP_DIR_NAME / _CURRENT_BACKUP_DIR
    _backups_for_key(backup_dir, target_path.name)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    backup_path = backup_dir / f"{target_path.name}.{timestamp}.bak"
    while backup_path.exists():
        # Two backups within one clock tick must not overwrite each other.
        time.sleep(0.000001)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
        backup_path = backup_dir / f"{target_path.name}.{timestamp}.bak"
    with _staged(backup_path) as target, _opened(target_path) as source:
        shutil.copyfileobj(source, target)
    _fsync_directory(backup_dir)
    _fsync_directory(backup_dir.parent)
    return backup_path


def list_backups(target_path: Path) -> List[Path]:
    """Returns existing backup files for target_path, newest first.

    Legacy stem keys can coincide with another project's complete filename.
    Only the dedicated directory establishes which naming rule was used.
    """
    target_path = Path(target_path)
    backup_dir = target_path.parent / BACKUP_DIR_NAME / _CURRENT_BACKUP_DIR
    return [path for _stamp, path in reversed(_backups_for_key(backup_dir, target_path.name))]


def _fsync_directory(directory: Path) -> None:
    """Persist a completed rename where the platform supports directory fsync."""
    if os.name == "nt":
        return
    try:
        fd = os.open(directory, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)


def atomic_write_json(
    target_path: Path | str,
    data: Dict[str, Any],
    indent: int = 2,
    max_backups: int = 5,
    base_dir: Optional[Path | str] = None,
    *, _before_publish=None,
) -> Path:
    """
    Atomically writes a JSON dictionary to target_path:
    1. Validates path safety
    2. Writes and synchronizes a temp file in the same directory
    3. Backs up the existing file
    4. Atomically replaces the project, then rotates the backup history
    """
    resolved_target = validate_path_safety(target_path, base_dir=base_dir)
    try:
        # Serialize before touching the disk: a failed serialization must
        # neither create a backup nor rotate an older generation away.
        payload = json.dumps(data, indent=indent, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise StorageError(f"Project data cannot be written as JSON: {exc}") from exc

    _validate_retention(max_backups)
    backup_path = None
    backup_identity = None
    try:
        with _staged(resolved_target, before_publish=_before_publish) as target:
            target.write(payload)
            target.flush()
            os.fsync(target.fileno())
            backup_path = _copy_backup(resolved_target)
            if backup_path:
                backup_identity = _checked(backup_path)
    except (OSError, StorageError) as exc:
        if backup_identity:
            try:
                _remove(backup_path, backup_identity)
            except (OSError, StorageSecurityError):
                pass
        if isinstance(exc, StorageError):
            raise
        raise StorageError(f"Failed to atomically write {resolved_target}: {exc}") from exc

    _fsync_directory(resolved_target.parent)
    if backup_path is not None:
        try:
            rotate_backups(backup_path.parent, resolved_target.name, max_backups=max_backups)
        except (OSError, StorageSecurityError):
            # The save is already committed. Leave extra generations for the next save.
            pass
    return resolved_target
