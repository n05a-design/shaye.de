"""Private manifest coverage without reading real owner data."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from handover import differences, inventory, selected


class HandoverTest(unittest.TestCase):
    def test_scope(self):
        for name in ("studio-private", "studio-private-gen-next.stage-X", "studio-intake-abc",
                     "backup-X", "living", "register", "SHAYE-Belege-DRAFT-123.json", "public"):
            self.assertTrue(selected(name))
        for name in ("studio-private-4336", "studio-fixture-50000", "venv", "windows-node_modules"):
            self.assertFalse(selected(name))

    @patch("handover.git", side_effect=lambda root, *args: "sha256" if "--show-object-format" in args else "test")
    def test_empty_changed_and_conflict(self, _git):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            (root / "content").mkdir()
            (root / "package.json").write_text('{"name":"shaye-foundation"}')
            store = root / ".local/studio-private"
            store.mkdir(parents=True)
            empty = inventory(root)
            self.assertEqual(empty["files"][".local/studio-private"], "directory")
            row = store / "1.json"
            row.write_bytes(b"first")
            first = inventory(root)
            self.assertEqual(differences(empty, first)["onlyPeer"], [".local/studio-private/1.json"])
            row.write_bytes(b"second")
            current = inventory(root)
            self.assertEqual(differences(current, first)["changed"], [".local/studio-private/1.json"])
            self.assertFalse(any(differences(current, current).values()))
            self.assertTrue(differences(current, dict(current, head="other"))["gitChanged"])
            if sys.platform != "win32":
                (store / "2.json").symlink_to(row)
                with self.assertRaises(ValueError):
                    inventory(root)


if __name__ == "__main__":
    unittest.main()
