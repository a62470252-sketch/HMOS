from __future__ import annotations

import ast
import hashlib
import json
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[2]
ACTIVE_RUNTIME = REPOSITORY / "generator" / "runtime"
RESCUE = REPOSITORY / "stabilization" / "rescue" / "herogenerator-9.2.9-source"


class SourceIntegrityTests(unittest.TestCase):
    def test_active_python_sources_parse(self) -> None:
        paths = sorted(ACTIVE_RUNTIME.rglob("*.py"))
        self.assertGreaterEqual(len(paths), 10)
        for path in paths:
            with self.subTest(path=path.relative_to(REPOSITORY).as_posix()):
                ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))

    def test_immutable_rescue_still_matches_manifest(self) -> None:
        manifest = json.loads(
            (RESCUE / "SOURCE_SNAPSHOT_MANIFEST.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["file_count"], 250)
        self.assertEqual(len(manifest["files"]), 250)
        for item in manifest["files"]:
            path = RESCUE / Path(item["relative_path"])
            with self.subTest(path=item["relative_path"]):
                self.assertTrue(path.is_file())
                self.assertEqual(path.stat().st_size, item["bytes"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), item["sha256"])


if __name__ == "__main__":
    unittest.main()
