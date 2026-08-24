from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


REPOSITORY = Path(__file__).resolve().parents[2]
SOURCE = REPOSITORY / "pipeline" / "verify_artwork_1042_marketplace_copy_correction_request_v1.py"
REQUEST = REPOSITORY / "pipeline" / "artwork_1042_marketplace_copy_correction_request_v1.json"
SPEC = importlib.util.spec_from_file_location("marketplace_copy_request_v1", SOURCE)
assert SPEC is not None and SPEC.loader is not None
verification = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verification)


class Artwork1042MarketplaceCopyRequestTests(unittest.TestCase):
    def test_exact_request_is_preparation_only(self) -> None:
        result = verification.verify_marketplace_copy_request(REPOSITORY)
        self.assertEqual(result["status"], "USER_APPROVAL_REQUIRED_NO_ACTIVE_CHANGE")
        self.assertEqual(result["confirmed_fact_count"], 15)
        self.assertEqual(result["proposed_slide_count"], 4)
        self.assertIs(result["approval_required"], True)
        for field in (
            "active_configuration_changed",
            "preview_executed",
            "render_executed",
            "wb_action_executed",
            "release_executed",
            "push_executed",
        ):
            self.assertIs(result[field], False)

    def test_marketplace_name_and_seller_article_are_distinct(self) -> None:
        request = json.loads(REQUEST.read_text(encoding="utf-8"))
        changes = {item["slide_id"]: item for item in request["proposed_changes"]}
        self.assertEqual(request["confirmed_facts"]["seller_article"], "КИ1042(28х35)")
        self.assertEqual(
            changes["01"]["marketplace_name_selected_size"],
            "Картина на стену Городская улица на холсте 28×35 см",
        )
        self.assertIsNone(request["confirmed_facts"]["wb_article"])

    def test_mutated_copy_fails_closed(self) -> None:
        request = json.loads(REQUEST.read_text(encoding="utf-8"))
        request["proposed_changes"][0]["wb_picture_value"] = "архитектура"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            path.write_text(json.dumps(request, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(verification.MarketplaceCopyRequestError) as raised:
                verification.verify_marketplace_copy_request(REPOSITORY, path)
        self.assertEqual(raised.exception.code, "MCR001_REQUEST_INVALID")

    def test_verifier_has_no_write_render_network_or_process_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        called_names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        called_attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "open", "write_text", "write_bytes", "mkdir", "unlink", "run",
            "Popen", "urlopen", "render", "decode", "imread", "load_rgb",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
