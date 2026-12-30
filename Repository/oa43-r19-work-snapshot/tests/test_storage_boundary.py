"""Regression cases for project storage with synthetic temporary projects."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from src.steps.storage.atomic import list_backups
from src.steps.storage.boundary import _staged
from src.steps.storage.exceptions import StorageError, UnsupportedSchemaVersionError
from src.steps.storage.project_io import Project, ProjectLock, migrate_project_data, save_project


class StorageBoundary(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.song = self.root / "song.stepsproj"

    def test_multiple_names_rejected(self):
        lock = ProjectLock(self.song)
        original = self.root / "original"
        original.write_bytes(b"keep")
        for path in (lock._guard_path, lock.lock_path, self.song):
            path.hardlink_to(original)
            with self.assertRaises(StorageError):
                save_project(Project(), self.song)
            self.assertEqual(original.read_bytes(), b"keep")
            path.unlink()

    def test_changed_destination(self):
        with self.assertRaises(StorageError):
            with _staged(self.song) as stream:
                stream.write(b"draft")
                self.song.write_bytes(b"other writer")
        self.assertEqual(self.song.read_bytes(), b"other writer")

    @unittest.skipUnless(os.name == "nt", "Windows junction")
    def test_junction(self):
        save_project(Project(), self.song)
        before = self.song.read_bytes()
        dest = self.root / "other"
        dest.mkdir()
        link = self.root / ".steps_backups"
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(dest)],
                       check=True, capture_output=True)
        for action in (lambda: list_backups(self.song), lambda: save_project(Project(), self.song)):
            with self.assertRaises(StorageError):
                action()
        self.assertEqual(self.song.read_bytes(), before)
        self.assertEqual(list(dest.iterdir()), [])

    def test_lost_ownership_blocks_publication(self):
        from unittest.mock import patch
        from src.steps.storage import atomic

        save_project(Project(), self.song)
        original = self.song.read_bytes()
        backup = atomic._copy_backup
        lock = ProjectLock(self.song)

        def lose_token(path):
            result = backup(path)
            lock.lock_path.write_text("{}")
            return result

        with patch.object(atomic, "_copy_backup", lose_token), self.assertRaises(StorageError):
            save_project(Project(), self.song)
        self.assertEqual(self.song.read_bytes(), original)
        self.assertEqual(list_backups(self.song), [])
        self.assertEqual(lock.lock_path.read_text(), "{}")

    def test_version(self):
        for version in ("1.x.y", "01.0.0", "1.0.0\n", "1.-1.0", "1..", "١.0.0", "2.0.0"):
            with self.assertRaises(UnsupportedSchemaVersionError):
                migrate_project_data({"title": "Song", "schema_version": version})

    def test_invalid_retention_preserves_project_and_generations(self):
        save_project(Project(title="A"), self.song)
        save_project(Project(title="B"), self.song)
        def snapshot():
            return {p: p.read_bytes() for p in (self.song, *list_backups(self.song))}
        before = snapshot()
        for value in (False, 0.5, float("nan"), "0", None, -1):
            with self.subTest(value=value), self.assertRaises(StorageError):
                save_project(Project(title="C"), self.song, max_backups=value)
            self.assertEqual(snapshot(), before)

    def test_backup_copy_failure_keeps_previous_generation(self):
        from unittest.mock import patch
        save_project(Project(title="A"), self.song)
        save_project(Project(title="B"), self.song)
        before = {p: p.read_bytes() for p in (self.song, *list_backups(self.song))}
        with patch("src.steps.storage.atomic.shutil.copyfileobj", side_effect=OSError("disk full")):
            with self.assertRaises(StorageError):
                save_project(Project(title="C"), self.song, max_backups=1)
        self.assertEqual(before, {p: p.read_bytes() for p in (self.song, *list_backups(self.song))})
        self.assertFalse(list(self.root.rglob("*.tmp")))
