"""Regression tests for the Konsave CLI."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


class ImportProfileTest(unittest.TestCase):
    """Tests for importing a profile archive."""

    def test_import_creates_missing_destination_parents(self):
        """Restores exported files and directories into a fresh home."""
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".cache").mkdir()
            archive = home / "sample.knsv"
            with ZipFile(archive, "w") as profile:
                profile.writestr(
                    "conf.yaml",
                    "save: {}\n"
                    "export:\n"
                    "  share:\n"
                    "    location: '$HOME/.kde/share'\n"
                    "    entries: [theme, settingsrc]\n",
                )
                profile.writestr("save/", "")
                profile.writestr("export/share/theme/metadata", "theme data")
                profile.writestr("export/share/settingsrc", "settings data")

            result = subprocess.run(
                [sys.executable, "-m", "konsave", "--import-profile", str(archive)],
                env=dict(os.environ, HOME=tmp),
                capture_output=True,
                text=True,
                check=True,
            )

            destination = home / ".kde/share"
            for entry, content in (
                ("theme/metadata", "theme data"),
                ("settingsrc", "settings data"),
            ):
                with self.subTest(entry=entry):
                    restored = destination / entry
                    self.assertTrue(restored.is_file(), result.stdout)
                    self.assertEqual(restored.read_text(encoding="utf-8"), content)


if __name__ == "__main__":
    unittest.main()
