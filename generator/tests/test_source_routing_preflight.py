from __future__ import annotations

from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
sys.path.insert(0, str(RUNTIME))

import source_routing_preflight as subject  # noqa: E402

from generator.tests.shared_artwork_source_test_support import (  # noqa: E402
    build_fixture as build_shared_fixture,
    valid_catalog,
    write_json,
)
from generator.tests.test_source_locator_runtime import (  # noqa: E402
    build_fixture as build_size_fixture,
)


def tree_fingerprint(root: Path) -> tuple[tuple[str, int, int], ...]:
    return tuple(
        (str(path.relative_to(root)), path.stat().st_size, path.stat().st_mtime_ns)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    )


def build_inputs(root: Path):
    artwork_id = "SYNTHETIC-ROUTING-PREFLIGHT"
    (root / "shared").mkdir()
    (root / "size").mkdir()
    _, _, shared_locator, _, _ = build_shared_fixture(
        root / "shared",
        artwork_id=artwork_id,
    )
    _, _, size_locator, _ = build_size_fixture(
        root / "size",
        artwork_id=artwork_id,
    )
    product = root / "product_data.local.json"
    write_json(product, valid_catalog(artwork_id))
    return product, shared_locator, size_locator


class SourceRoutingPreflightTests(unittest.TestCase):
    def test_realistic_combined_preflight_is_aggregate_only_and_no_write(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            product, shared, size = build_inputs(root)
            before = tree_fingerprint(root)
            result = subject.run_source_routing_preflight(
                product_data=product,
                shared_source_locator=shared,
                size_source_locator=size,
            )
            after = tree_fingerprint(root)
        self.assertEqual(before, after)
        self.assertEqual(result["status"], subject.PREFLIGHT_STATUS)
        self.assertEqual(result["output_count"], 16)
        self.assertEqual(result["shared_artwork_output_count"], 7)
        self.assertEqual(result["exact_size_evidence_output_count"], 6)
        self.assertEqual(result["source_independent_output_count"], 3)
        self.assertTrue(result["source_mapping_complete"])
        self.assertTrue(result["geometry_policy_validation_required"])
        self.assertFalse(result["source_content_reviewed"])
        self.assertFalse(result["source_provenance_approved"])
        self.assertFalse(result["visual_qa_passed"])
        self.assertFalse(result["decode_execution_allowed"])
        self.assertFalse(result["render_execution_allowed"])
        self.assertFalse(result["release_execution_allowed"])
        rendered = json.dumps(result, sort_keys=True)
        self.assertNotIn("synthetic-routing-preflight", rendered.casefold())
        self.assertNotIn(str(root).casefold(), rendered.casefold())

    def test_wrong_shared_or_size_source_fails_with_fixed_code(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            product, shared, size = build_inputs(root)
            shared.write_text("{}", encoding="utf-8")
            with self.assertRaises(subject.SourceRoutingPreflightError) as caught:
                subject.run_source_routing_preflight(
                    product_data=product,
                    shared_source_locator=shared,
                    size_source_locator=size,
                )
            self.assertEqual(caught.exception.code, subject.SHARED_SOURCE_INVALID)
            self.assertEqual(str(caught.exception), subject.SHARED_SOURCE_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            product, shared, size = build_inputs(root)
            size.write_text("{}", encoding="utf-8")
            with self.assertRaises(subject.SourceRoutingPreflightError) as caught:
                subject.run_source_routing_preflight(
                    product_data=product,
                    shared_source_locator=shared,
                    size_source_locator=size,
                )
            self.assertEqual(caught.exception.code, subject.SIZE_SOURCE_INVALID)

    def test_cli_argument_failure_is_redacted(self) -> None:
        sentinel = "PRIVATE-LOCAL-PATH-SENTINEL"
        stderr = StringIO()
        with redirect_stderr(stderr):
            code = subject.main(["--unknown", sentinel])
        self.assertEqual(code, 2)
        rendered = stderr.getvalue()
        self.assertIn(subject.ARGUMENTS_INVALID, rendered)
        self.assertNotIn(sentinel, rendered)


if __name__ == "__main__":
    unittest.main()
