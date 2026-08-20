from __future__ import annotations

import ast
import copy
import dataclasses
import pickle
from pathlib import Path
import sys
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "shared_artwork_source_authority.py"
sys.path.insert(0, str(RUNTIME))

import shared_artwork_source_authority as authority  # noqa: E402
from shared_artwork_source_test_support import physical_plan  # noqa: E402


class AlwaysEqual:
    def __eq__(self, _other: object) -> bool:
        return True


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(
        authority.SharedArtworkSourceAuthorityError
    ) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SharedArtworkSourceAuthorityTests(unittest.TestCase):
    def test_valid_authority_is_identity_private_and_all_approval_flags_false(self) -> None:
        sentinel = "SYNTHETIC-PRIVATE-ARTWORK-AUTHORITY"
        plan = physical_plan(artwork_id=sentinel)
        result = authority.plan_shared_artwork_identity(plan)
        checked = authority.validate_shared_artwork_identity_authority(
            result,
            physical_format_plan=plan,
        )
        self.assertIsNot(result, checked)
        self.assertTrue(checked.exact_artwork_format_identity_bound)
        self.assertFalse(checked.source_content_reviewed)
        self.assertFalse(checked.source_provenance_approved)
        self.assertFalse(checked.visual_qa_passed)
        self.assertFalse(checked.decode_execution_allowed)
        self.assertFalse(checked.render_execution_allowed)
        self.assertFalse(checked.release_execution_allowed)
        rendered = repr(checked)
        self.assertNotIn(sentinel, rendered)
        self.assertNotIn("VERTICAL", rendered)
        self.assertNotIn(checked._identity_commitment_sha256, rendered)

    def test_exact_pair_match_uses_no_normalization(self) -> None:
        plan = physical_plan(artwork_id="SYNTHETIC-CaSe-é")
        result = authority.plan_shared_artwork_identity(plan)
        matched = authority.require_exact_artwork_format_identity(
            result,
            physical_format_plan=plan,
            artwork_id="SYNTHETIC-CaSe-é",
            format_code="VERTICAL",
        )
        self.assertTrue(matched.exact_artwork_format_identity_bound)
        for near_value in (
            "synthetic-case-é",
            " SYNTHETIC-CaSe-é",
            "SYNTHETIC-CaSe-e\u0301",
        ):
            with self.subTest(near_value=near_value):
                assert_code(
                    self,
                    authority.IDENTITY_MISMATCH,
                    lambda value=near_value: authority.require_exact_artwork_format_identity(
                        result,
                        physical_format_plan=plan,
                        artwork_id=value,
                        format_code="VERTICAL",
                    ),
                )
        assert_code(
            self,
            authority.IDENTITY_MISMATCH,
            lambda: authority.require_exact_artwork_format_identity(
                result,
                physical_format_plan=plan,
                artwork_id=plan.artwork_id,
                format_code="vertical",
            ),
        )

    def test_authority_cannot_be_rebound_to_another_artwork(self) -> None:
        first = physical_plan(artwork_id="SYNTHETIC-A")
        second = physical_plan(artwork_id="SYNTHETIC-B")
        result = authority.plan_shared_artwork_identity(first)
        assert_code(
            self,
            authority.INTERNAL_INVARIANT_FAILED,
            lambda: authority.validate_shared_artwork_identity_authority(
                result,
                physical_format_plan=second,
            ),
        )

    def test_invalid_physical_plan_and_invalid_unicode_fail_with_fixed_codes(self) -> None:
        assert_code(
            self,
            authority.PHYSICAL_PLAN_INVALID,
            lambda: authority.plan_shared_artwork_identity(object()),
        )
        surrogate = physical_plan(artwork_id="SYNTHETIC-\ud800")
        assert_code(
            self,
            authority.IDENTITY_INVALID,
            lambda: authority.plan_shared_artwork_identity(surrogate),
        )

    def test_public_and_private_hostile_mutation_fail_closed(self) -> None:
        fields = {
            "version": "9",
            "status": AlwaysEqual(),
            "source_role": "OTHER",
            "exact_artwork_format_identity_bound": 1,
            "source_content_reviewed": True,
            "source_provenance_approved": True,
            "visual_qa_passed": True,
            "decode_execution_allowed": True,
            "render_execution_allowed": True,
            "release_execution_allowed": True,
            "_identity_commitment_sha256": "0" * 64,
            "_capability": object(),
        }
        plan = physical_plan()
        for field, replacement in fields.items():
            with self.subTest(field=field):
                result = authority.plan_shared_artwork_identity(plan)
                object.__setattr__(result, field, replacement)
                assert_code(
                    self,
                    authority.INTERNAL_INVARIANT_FAILED,
                    lambda value=result: authority.validate_shared_artwork_identity_authority(
                        value,
                        physical_format_plan=plan,
                    ),
                )

    def test_deleted_slot_and_counterfeit_instance_fail_closed(self) -> None:
        plan = physical_plan()
        result = authority.plan_shared_artwork_identity(plan)
        object.__delattr__(result, "status")
        assert_code(
            self,
            authority.INTERNAL_INVARIANT_FAILED,
            lambda: authority.validate_shared_artwork_identity_authority(
                result,
                physical_format_plan=plan,
            ),
        )
        counterfeit = object.__new__(authority.SharedArtworkIdentityAuthority)
        assert_code(
            self,
            authority.INTERNAL_INVARIANT_FAILED,
            lambda: authority.validate_shared_artwork_identity_authority(
                counterfeit,
                physical_format_plan=plan,
            ),
        )

    def test_ordinary_assignment_and_generic_serialization_are_denied(self) -> None:
        result = authority.plan_shared_artwork_identity(physical_plan())
        with self.assertRaises(dataclasses.FrozenInstanceError):
            result.status = "OTHER"  # type: ignore[misc]
        for operation in (
            lambda: copy.copy(result),
            lambda: pickle.dumps(result),
            lambda: dataclasses.asdict(result),  # type: ignore[arg-type]
        ):
            with self.subTest(operation=operation):
                with self.assertRaises(TypeError):
                    operation()
        self.assertIs(copy.deepcopy(result), result)

    def test_safe_summary_is_aggregate_only_and_rejects_mutation(self) -> None:
        sentinel = "SYNTHETIC-SECRET-SUMMARY"
        result = authority.plan_shared_artwork_identity(
            physical_plan(artwork_id=sentinel)
        )
        summary = authority.safe_shared_artwork_authority_summary(result)
        rendered = repr(summary)
        self.assertNotIn(sentinel, rendered)
        self.assertNotIn("identity_commitment", rendered)
        self.assertNotIn("format_code", rendered)
        self.assertNotIn("VERTICAL", rendered)
        self.assertFalse(summary["decode_execution_allowed"])
        object.__setattr__(result, "status", sentinel)
        self.assertNotIn(sentinel, repr(result))
        assert_code(
            self,
            authority.INTERNAL_INVARIANT_FAILED,
            lambda: authority.safe_shared_artwork_authority_summary(result),
        )

    def test_authority_object_has_no_size_sku_wb_or_path_fields(self) -> None:
        forbidden = {
            "size_cm",
            "sizes_cm",
            "selected_size_cm",
            "seller_article",
            "sku",
            "wb_article",
            "barcode",
            "path",
            "source_root",
            "format_code",
            "artwork_id",
        }
        self.assertTrue(
            forbidden.isdisjoint(authority.SharedArtworkIdentityAuthority.__slots__)
        )

    def test_authority_module_is_pure_standard_library_and_no_io(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        called_names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                called_names.add(node.func.id)
        self.assertTrue(
            imported.issubset({"__future__", "dataclasses", "hashlib", "json", "data_authority"})
        )
        self.assertTrue(
            {"open", "print", "exec", "eval", "compile"}.isdisjoint(called_names)
        )


if __name__ == "__main__":
    unittest.main()
