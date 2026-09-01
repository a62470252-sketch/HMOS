from __future__ import annotations

import ast
from copy import deepcopy
import importlib.util
from itertools import combinations
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "pipeline" / "validate_catalog_grouping_v1.py"
SPEC = importlib.util.spec_from_file_location("catalog_grouping", SOURCE)
assert SPEC is not None and SPEC.loader is not None
subject = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(subject)


def _source_sku(
    artwork_key: str,
    exact_size: str,
    orientation: str,
    row: int,
) -> dict[str, object]:
    seller_type = next(
        prefix
        for prefix in ("КИД", "КИП", "КТ", "КИ")
        if artwork_key.startswith(prefix)
    )
    return {
        "seller_article": f"{artwork_key}({exact_size})",
        "wb_article": f"WB-{row}",
        "barcode": f"460000000{row:04d}",
        "artwork_key": artwork_key,
        "seller_type": seller_type,
        "exact_size": exact_size,
        "orientation": orientation,
        "orientation_evidence_ref": f"review:orientation:{row}",
        "source_filename": "source.xlsx",
        "source_row": row,
    }


def _member(article: str) -> dict[str, object]:
    return {
        "seller_article": article,
        "group_profile_id": None,
        "category_layout_id": None,
    }


def _pairs(articles: list[str]) -> list[dict[str, object]]:
    return [
        {
            "left_seller_article": left,
            "right_seller_article": right,
            "search_intent_compatible": True,
            "visual_subject_compatible": True,
            "evidence_ref": f"review:{index}",
        }
        for index, (left, right) in enumerate(combinations(articles, 2), start=1)
    ]


def _small_review(size: int) -> dict[str, object] | None:
    if size >= subject.PREFERRED_GROUP_MEMBER_COUNT:
        return None
    return {
        "reason": "Релевантных кандидатов меньше целевого размера.",
        "candidate_review_complete": True,
        "irrelevant_fillers_rejected": True,
        "evidence_ref": "review:small-group",
    }


def _group(
    group_id: str,
    seller_type: str,
    exact_size: str,
    orientation: str,
    articles: list[str],
) -> dict[str, object]:
    return {
        "wb_group_id": group_id,
        "seller_type": seller_type,
        "exact_size": exact_size,
        "orientation": orientation,
        "members": [_member(article) for article in articles],
        "pairwise_compatibility": _pairs(articles),
        "small_group_review": _small_review(len(articles)),
    }


def _seal_receipt(receipt: dict[str, object]) -> None:
    receipt["receipt_sha256"] = subject.compute_receipt_sha256(receipt)


def _seal_manifest(manifest: dict[str, object]) -> None:
    manifest["manifest_sha256"] = subject.compute_manifest_sha256(manifest)


def _package(
    group_specs: list[tuple[str, str, str, str, list[str]]] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    if group_specs is None:
        group_specs = [
            ("WB-G-V", "КИ", "28х35", "vertical", ["КИ101", "КИ102", "КИ103"]),
            ("WB-G-H", "КИ", "28х35", "horizontal", ["КИ201", "КИ202", "КИ203"]),
            ("WB-G-S", "КИ", "40х40", "square", ["КИ301", "КИ302", "КИ303"]),
            ("WB-G-D", "КИД", "28х35", "vertical", ["КИД401", "КИД402", "КИД403"]),
        ]
    source_skus: list[dict[str, object]] = []
    groups: list[dict[str, object]] = []
    row = 5
    for group_id, seller_type, size, orientation, artworks in group_specs:
        articles: list[str] = []
        for artwork in artworks:
            self_type = next(
                prefix
                for prefix in ("КИД", "КИП", "КТ", "КИ")
                if artwork.startswith(prefix)
            )
            if self_type != seller_type:
                raise AssertionError("fixture seller type mismatch")
            record = _source_sku(artwork, size, orientation, row)
            source_skus.append(record)
            articles.append(str(record["seller_article"]))
            row += 1
        groups.append(_group(group_id, seller_type, size, orientation, articles))

    receipt: dict[str, object] = {
        "schema_version": "1.0",
        "receipt_id": "SOURCE-RECEIPT-1",
        "intended_source_pipeline": subject.INTENDED_SOURCE_PIPELINE,
        "intended_source_pipeline_sha256": (
            subject.INTENDED_SOURCE_PIPELINE_SHA256
        ),
        "reader_mode": "full-workbook",
        "closed_source_set": True,
        "immutable_bytes_captured": True,
        "file_count": 1,
        "files": [
            {
                "filename": "source.xlsx",
                "byte_size": 123456,
                "sha256": "b" * 64,
                "product_sheet": "Картины интерьерные",
                "header_row": 3,
                "instruction_row": 4,
                "first_data_row": 5,
                "required_headers": [
                    "Артикул продавца",
                    "Артикул WB",
                    "Баркод",
                ],
                "expected_row_count": len(source_skus),
                "actual_row_count": len(source_skus),
            }
        ],
        "global_identity_uniqueness_verified": True,
        "seller_article_identity_preserved_as_text": True,
        "wb_article_identity_preserved_as_text": True,
        "barcode_identity_preserved_as_text": True,
        "eligible_skus": source_skus,
        "receipt_sha256": "0" * 64,
    }
    _seal_receipt(receipt)
    tail_ids = [
        str(group["wb_group_id"])
        for group in groups
        if len(group["members"]) <= 2
    ]
    manifest: dict[str, object] = {
        "schema_version": "1.0",
        "manifest_id": "CATALOG-GROUPING-1",
        "source_receipt_id": receipt["receipt_id"],
        "source_receipt_sha256": receipt["receipt_sha256"],
        "eligible_seller_articles": [
            record["seller_article"] for record in source_skus
        ],
        "groups": groups,
        "balance_review": {
            "catalog_balanced": True,
            "evidence_ref": "review:catalog-balance",
            "tail_group_exceptions": [
                {
                    "wb_group_id": group_id,
                    "reason": "Доказанное исключение для малого закрытого scope.",
                    "owner_review_ref": "review:tail-exception",
                }
                for group_id in tail_ids
            ],
        },
        "manifest_sha256": "0" * 64,
    }
    _seal_manifest(manifest)
    return manifest, receipt


def _reseal_package(
    manifest: dict[str, object],
    receipt: dict[str, object],
) -> None:
    _seal_receipt(receipt)
    manifest["source_receipt_sha256"] = receipt["receipt_sha256"]
    _seal_manifest(manifest)


class CatalogGroupingTests(unittest.TestCase):
    def assert_invalid(
        self,
        manifest: object,
        receipt: object,
    ) -> None:
        with self.assertRaises(subject.CatalogGroupingError) as caught:
            subject.validate_catalog_grouping(manifest, receipt)
        self.assertEqual(caught.exception.code, subject.ERROR_CODE)

    def test_complete_formal_package_passes_without_real_catalog_pass(self) -> None:
        manifest, receipt = _package()
        result = subject.validate_catalog_grouping(manifest, receipt)
        self.assertEqual(
            result["status"],
            "PASS_FORMAL_CATALOG_GROUPING_CONSISTENCY",
        )
        self.assertEqual(result["version"], "1.0")
        self.assertEqual(result["eligible_sku_count"], 12)
        self.assertEqual(result["group_count"], 4)
        self.assertTrue(result["declared_eligible_scope_fully_covered"])
        self.assertTrue(result["exactly_one_group_per_declared_sku_verified"])
        self.assertTrue(result["complete_pairwise_compatibility_records_present"])
        self.assertTrue(result["small_group_review_records_present"])
        self.assertTrue(result["catalog_balance_review_record_present"])
        self.assertTrue(result["size_specific_neighbor_sets_distinct_verified"])
        self.assertTrue(result["source_receipt_internal_consistency_verified"])
        self.assertFalse(result["source_receipt_provenance_verified"])
        self.assertTrue(
            result["source_receipt_provenance_generation_still_required"]
        )
        self.assertFalse(result["real_catalog_pass_achieved"])
        self.assertTrue(result["orientation_evidence_references_present"])
        self.assertTrue(result["manual_business_truth_review_still_required"])
        self.assertFalse(result["files_written"])
        self.assertFalse(result["wb_action_executed"])

    def test_orientation_size_and_type_mixing_fail_closed(self) -> None:
        for field, value in (
            ("orientation", "horizontal"),
            ("exact_size", "35х44"),
            ("seller_type", "КИД"),
        ):
            with self.subTest(field=field):
                manifest, receipt = _package()
                manifest["groups"][0][field] = value
                _seal_manifest(manifest)
                self.assert_invalid(manifest, receipt)

    def test_same_non_square_size_accepts_vertical_and_horizontal_evidence(self) -> None:
        for orientation in ("vertical", "horizontal"):
            with self.subTest(orientation=orientation):
                specs = [
                    (
                        f"WB-{orientation}",
                        "КИ",
                        "28х35",
                        orientation,
                        ["КИ1", "КИ2", "КИ3"],
                    )
                ]
                manifest, receipt = _package(specs)
                result = subject.validate_catalog_grouping(manifest, receipt)
                self.assertTrue(
                    result["group_type_size_orientation_homogeneity_verified"]
                )

    def test_vertical_and_horizontal_of_one_exact_size_cannot_mix(self) -> None:
        specs = [
            ("WB-MIX", "КИ", "28х35", "vertical", ["КИ1", "КИ2", "КИ3"])
        ]
        manifest, receipt = _package(specs)
        receipt["eligible_skus"][1]["orientation"] = "horizontal"
        receipt["eligible_skus"][1]["orientation_evidence_ref"] = (
            "review:orientation:horizontal"
        )
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

    def test_orientation_requires_explicit_evidence_reference(self) -> None:
        manifest, receipt = _package()
        receipt["eligible_skus"][0].pop("orientation_evidence_ref")
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

    def test_square_size_requires_square_and_non_square_rejects_square(self) -> None:
        square_specs = [
            ("WB-SQUARE", "КИ", "40х40", "square", ["КИ1", "КИ2", "КИ3"])
        ]
        manifest, receipt = _package(square_specs)
        subject.validate_catalog_grouping(manifest, receipt)

        manifest, receipt = _package(square_specs)
        receipt["eligible_skus"][0]["orientation"] = "vertical"
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

        non_square_specs = [
            ("WB-NON-SQUARE", "КИ", "28х35", "square", ["КИ1", "КИ2", "КИ3"])
        ]
        manifest, receipt = _package(non_square_specs)
        self.assert_invalid(manifest, receipt)

    def test_missing_duplicate_and_noneligible_membership_fail_closed(self) -> None:
        for mutation in ("missing", "duplicate", "noneligible"):
            with self.subTest(mutation=mutation):
                manifest, receipt = _package()
                group = manifest["groups"][0]
                if mutation == "missing":
                    group["members"].pop()
                elif mutation == "duplicate":
                    group["members"].append(deepcopy(group["members"][0]))
                else:
                    group["members"][0]["seller_article"] = "КИ999(28х35)"
                articles = [item["seller_article"] for item in group["members"]]
                group["pairwise_compatibility"] = _pairs(articles)
                _seal_manifest(manifest)
                self.assert_invalid(manifest, receipt)

    def test_pairwise_review_must_be_complete_unique_and_positive(self) -> None:
        for mutation in ("missing", "duplicate", "negative", "self"):
            with self.subTest(mutation=mutation):
                manifest, receipt = _package()
                pairs = manifest["groups"][0]["pairwise_compatibility"]
                if mutation == "missing":
                    pairs.pop()
                elif mutation == "duplicate":
                    pairs[-1] = deepcopy(pairs[0])
                elif mutation == "negative":
                    pairs[0]["visual_subject_compatible"] = False
                else:
                    pairs[0]["right_seller_article"] = pairs[0]["left_seller_article"]
                _seal_manifest(manifest)
                self.assert_invalid(manifest, receipt)

    def test_target_twenty_eight_is_metric_and_maximum_thirty_is_blocking(self) -> None:
        for count in (28, 30):
            specs = [
                (
                    "WB-G",
                    "КИ",
                    "28х35",
                    "vertical",
                    [f"КИ{1000 + index}" for index in range(count)],
                )
            ]
            manifest, receipt = _package(specs)
            result = subject.validate_catalog_grouping(manifest, receipt)
            self.assertEqual(result["group_member_counts"], [count])
            self.assertEqual(result["groups_at_preferred_count"], int(count == 28))

        specs = [
            (
                "WB-G",
                "КИ",
                "28х35",
                "vertical",
                [f"КИ{2000 + index}" for index in range(31)],
            )
        ]
        manifest, receipt = _package(specs)
        self.assert_invalid(manifest, receipt)

    def test_small_group_requires_reason_candidate_review_and_no_fillers(self) -> None:
        for mutation in ("missing", "candidate", "filler"):
            with self.subTest(mutation=mutation):
                manifest, receipt = _package()
                review = manifest["groups"][0]["small_group_review"]
                if mutation == "missing":
                    manifest["groups"][0]["small_group_review"] = None
                elif mutation == "candidate":
                    review["candidate_review_complete"] = False
                else:
                    review["irrelevant_fillers_rejected"] = False
                _seal_manifest(manifest)
                self.assert_invalid(manifest, receipt)

    def test_tail_of_one_or_two_requires_exact_owner_review_exception(self) -> None:
        specs = [("WB-TAIL", "КИ", "28х35", "vertical", ["КИ1", "КИ2"])]
        manifest, receipt = _package(specs)
        subject.validate_catalog_grouping(manifest, receipt)
        manifest["balance_review"]["tail_group_exceptions"] = []
        _seal_manifest(manifest)
        self.assert_invalid(manifest, receipt)

    def test_balance_review_is_mandatory_and_exact(self) -> None:
        manifest, receipt = _package()
        manifest["balance_review"]["catalog_balanced"] = False
        _seal_manifest(manifest)
        self.assert_invalid(manifest, receipt)

    def test_receipt_schema_declarations_are_hash_bound_and_row_exact(self) -> None:
        mutations = (
            ("reader_mode", "streaming"),
            ("closed_source_set", False),
            ("immutable_bytes_captured", False),
        )
        for field, value in mutations:
            with self.subTest(field=field):
                manifest, receipt = _package()
                receipt[field] = value
                _reseal_package(manifest, receipt)
                self.assert_invalid(manifest, receipt)

        manifest, receipt = _package()
        receipt["files"][0]["actual_row_count"] += 1
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

        manifest, receipt = _package()
        receipt["intended_source_pipeline_sha256"] = "a" * 64
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

    def test_seller_wb_and_barcode_identities_are_text_unique_and_distinct(self) -> None:
        for field, value in (
            ("wb_article", 123),
            ("barcode", 4600000000000),
        ):
            with self.subTest(field=field):
                manifest, receipt = _package()
                receipt["eligible_skus"][0][field] = value
                _reseal_package(manifest, receipt)
                self.assert_invalid(manifest, receipt)

        manifest, receipt = _package()
        receipt["eligible_skus"][0]["wb_article"] = receipt["eligible_skus"][0][
            "seller_article"
        ]
        _reseal_package(manifest, receipt)
        self.assert_invalid(manifest, receipt)

    def test_manifest_and_receipt_digests_fail_closed_on_drift(self) -> None:
        manifest, receipt = _package()
        receipt["receipt_id"] = "CHANGED"
        self.assert_invalid(manifest, receipt)

        manifest, receipt = _package()
        manifest["manifest_id"] = "CHANGED"
        self.assert_invalid(manifest, receipt)

    def test_group_profile_and_category_layout_are_separate_explicit_fields(self) -> None:
        manifest, receipt = _package()
        member = manifest["groups"][0]["members"][0]
        member.pop("group_profile_id")
        _seal_manifest(manifest)
        self.assert_invalid(manifest, receipt)

        manifest, receipt = _package()
        member = manifest["groups"][0]["members"][0]
        member["group_profile_id"] = manifest["groups"][0]["wb_group_id"]
        _seal_manifest(manifest)
        self.assert_invalid(manifest, receipt)

    def test_neighbor_sets_for_two_sizes_of_one_artwork_must_not_be_copies(self) -> None:
        copied_specs = [
            ("WB-A", "КИ", "28х35", "vertical", ["КИ1", "КИ2"]),
            ("WB-B", "КИ", "35х44", "vertical", ["КИ1", "КИ2"]),
        ]
        manifest, receipt = _package(copied_specs)
        self.assert_invalid(manifest, receipt)

        independent_specs = [
            ("WB-A", "КИ", "28х35", "vertical", ["КИ1", "КИ2"]),
            ("WB-B", "КИ", "35х44", "vertical", ["КИ1", "КИ3"]),
        ]
        manifest, receipt = _package(independent_specs)
        result = subject.validate_catalog_grouping(manifest, receipt)
        self.assertTrue(result["size_specific_neighbor_sets_distinct_verified"])

    def test_module_has_no_file_excel_network_or_mutation_surface(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertFalse(
            imported
            & {
                "openpyxl",
                "pandas",
                "requests",
                "urllib",
                "socket",
                "subprocess",
                "shutil",
                "pathlib",
            }
        )
        forbidden_calls = {
            "open",
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "remove",
            "run",
            "Popen",
            "urlopen",
            "load_workbook",
        }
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
        self.assertFalse(forbidden_calls & called_names)
        self.assertFalse(forbidden_calls & called_attributes)


if __name__ == "__main__":
    unittest.main()
