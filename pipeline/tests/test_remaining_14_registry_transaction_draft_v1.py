from __future__ import annotations

import ast
from dataclasses import replace
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = ROOT / "pipeline"
if str(PIPELINE) not in sys.path:
    sys.path.insert(0, str(PIPELINE))

import remaining_14_registry_transaction_draft_v1 as draft_module  # noqa: E402


class Remaining14RegistryTransactionDraftTests(unittest.TestCase):
    def test_exact_draft_has_all_rows_and_no_write_authority(self) -> None:
        draft = draft_module.build_transaction_draft()
        self.assertEqual(len(draft.products), 14)
        self.assertEqual(len(draft.passports), 14)
        self.assertEqual(len(draft.skus), 84)
        self.assertEqual(len(draft.ledger_skeletons), 112)
        self.assertEqual(len(draft.history_skeletons), 126)
        self.assertEqual(len(draft.marketplace_links), 84)
        self.assertFalse(draft.approved_registry_write_authority)
        self.assertFalse(draft.identifiers_reserved)

    def test_every_authority_dependent_field_is_still_empty(self) -> None:
        draft = draft_module.build_transaction_draft()
        self.assertTrue(all(row["Creation Date"] is None for row in draft.products))
        self.assertTrue(all(row["Change Basis"] is None for row in draft.products))
        self.assertTrue(all(row["Verification Date"] is None for row in draft.passports))
        self.assertTrue(all(row["Source Evidence"] is None for row in draft.passports))
        self.assertTrue(all(row["Event Date"] is None for row in draft.ledger_skeletons))
        self.assertTrue(
            all(row["Authorization Reference"] is None for row in draft.history_skeletons)
        )

    def test_cross_link_or_authority_mutation_fails_closed(self) -> None:
        draft = draft_module.build_transaction_draft()
        changed_sku = dict(draft.skus[0])
        changed_sku["Passport ID"] = "PASS-999999"
        bad_link = replace(draft, skus=(changed_sku, *draft.skus[1:]))
        with self.assertRaises(draft_module.DraftError):
            draft_module.verify_transaction_draft(bad_link)

        bad_authority = replace(draft, approved_registry_write_authority=True)
        with self.assertRaises(draft_module.DraftError):
            draft_module.verify_transaction_draft(bad_authority)

    def test_module_has_no_write_process_network_or_workbook_surface(self) -> None:
        source_path = PIPELINE / "remaining_14_registry_transaction_draft_v1.py"
        tree = ast.parse(source_path.read_text(encoding="utf-8"))
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden_calls = {
            "write_text", "write_bytes", "unlink", "mkdir", "replace",
            "save", "run", "Popen", "urlopen", "connect",
        }
        self.assertFalse(called & forbidden_calls)
        imported = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertNotIn("openpyxl", imported)
        self.assertNotIn("@oai/artifact-tool", imported)


if __name__ == "__main__":
    unittest.main()
