from __future__ import annotations

import ast
import copy
import hashlib
import inspect
import sys
import unittest
from dataclasses import FrozenInstanceError, replace
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "source_geometry_authority.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import source_geometry_authority as source_authority  # noqa: E402


DEFAULT_SIZES = (
    (10, 20),
    (20, 30),
    (30, 40),
    (35, 44),
    (40, 50),
    (50, 60),
)
SAME_RATIO_SIZES = (
    (10, 20),
    (20, 40),
    (30, 60),
    (40, 80),
    (50, 100),
    (60, 120),
)


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def physical_plan(
    sizes: tuple[tuple[int, int], ...] = DEFAULT_SIZES,
) -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id="SYNTHETIC-ARTWORK",
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=sizes,
        selected_size_cm=sizes[0],
        release_execution_allowed=False,
    )


def digest_for(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def evidence_for(
    sizes: tuple[tuple[int, int], ...] = DEFAULT_SIZES,
    *,
    shared_digest: str | None = None,
    shared_extent: tuple[int, int] | None = None,
) -> tuple[source_authority.SourceRasterEvidence, ...]:
    records = []
    for width_cm, height_cm in sizes:
        extent = shared_extent or (width_cm * 10, height_cm * 10)
        records.append(
            source_authority.SourceRasterEvidence(
                size_cm=(width_cm, height_cm),
                source_sha256=(
                    shared_digest
                    if shared_digest is not None
                    else digest_for(f"SYNTHETIC-{width_cm}-{height_cm}")
                ),
                source_extent_px=extent,
                source_role=source_authority.SOURCE_EVIDENCE_ROLE,
            )
        )
    return tuple(records)


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(
        source_authority.SourceGeometryAuthorityError
    ) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SourceGeometryAuthorityTests(unittest.TestCase):
    def test_six_exact_sizes_receive_six_geometry_and_raster_plans(self) -> None:
        plan = source_authority.plan_per_size_source_geometry(
            physical_plan(),
            source_evidence=evidence_for(),
        )
        self.assertEqual(plan.version, source_authority.SOURCE_GEOMETRY_VERSION)
        self.assertEqual(plan.status, source_authority.SOURCE_EVIDENCE_STATUS)
        self.assertEqual(plan.sizes_cm, DEFAULT_SIZES)
        self.assertEqual(tuple(item.size_cm for item in plan.entries), DEFAULT_SIZES)
        self.assertEqual(plan.distinct_source_digest_count, 6)
        for item in plan.entries:
            self.assertEqual(
                item.raster_partition.full_size_cm,
                item.size_cm,
            )
            self.assertTrue(item.raster_partition.source_physical_aspect_exact)
            self.assertEqual(len(item.raster_partition.rectangles), 9)
            self.assertRegex(item.exact_geometry_payload_sha256, r"^[0-9a-f]{64}$")
            self.assertRegex(item.raster_partition_payload_sha256, r"^[0-9a-f]{64}$")

    def test_one_source_digest_can_be_reused_only_with_consistent_metadata(self) -> None:
        shared_digest = digest_for("SYNTHETIC-SHARED-SOURCE")
        plan = source_authority.plan_per_size_source_geometry(
            physical_plan(SAME_RATIO_SIZES),
            source_evidence=evidence_for(
                SAME_RATIO_SIZES,
                shared_digest=shared_digest,
                shared_extent=(600, 1200),
            ),
        )
        self.assertEqual(plan.distinct_source_digest_count, 1)
        self.assertEqual(
            {item.source_sha256 for item in plan.entries},
            {shared_digest},
        )
        self.assertEqual(
            len({item.raster_partition_payload_sha256 for item in plan.entries}),
            6,
        )

        conflicting = list(
            evidence_for(
                SAME_RATIO_SIZES,
                shared_digest=shared_digest,
                shared_extent=(600, 1200),
            )
        )
        conflicting[1] = replace(conflicting[1], source_extent_px=(300, 600))
        assert_code(
            self,
            source_authority.SOURCE_METADATA_CONFLICT,
            lambda: source_authority.plan_per_size_source_geometry(
                physical_plan(SAME_RATIO_SIZES),
                source_evidence=tuple(conflicting),
            ),
        )

    def test_evidence_order_is_not_authority_and_output_is_deterministic(self) -> None:
        forward = evidence_for()
        first = source_authority.plan_per_size_source_geometry(
            physical_plan(),
            source_evidence=forward,
        )
        second = source_authority.plan_per_size_source_geometry(
            copy.deepcopy(physical_plan()),
            source_evidence=tuple(reversed(forward)),
        )
        self.assertEqual(first, second)

    def test_evidence_container_count_and_exact_type_fail_closed(self) -> None:
        valid = evidence_for()
        defects = (
            list(valid),
            valid[:-1],
            valid + (valid[-1],),
            tuple(object() if index == 2 else item for index, item in enumerate(valid)),
        )
        for defect in defects:
            with self.subTest(defect_type=type(defect).__name__):
                assert_code(
                    self,
                    source_authority.INVALID_EVIDENCE_SET,
                    lambda defect=defect: source_authority.plan_per_size_source_geometry(
                        physical_plan(),
                        source_evidence=defect,  # type: ignore[arg-type]
                    ),
                )

    def test_size_set_must_equal_the_six_bound_sizes(self) -> None:
        valid = list(evidence_for())
        wrong = replace(valid[-1], size_cm=(51, 61))
        duplicate = replace(valid[-1], size_cm=valid[0].size_cm)
        for defect in (tuple(valid[:-1] + [wrong]), tuple(valid[:-1] + [duplicate])):
            assert_code(
                self,
                source_authority.SIZE_SET_MISMATCH,
                lambda defect=defect: source_authority.plan_per_size_source_geometry(
                    physical_plan(),
                    source_evidence=defect,
                ),
            )

    def test_digest_and_role_are_exact_without_normalization(self) -> None:
        valid = list(evidence_for())
        defects = (
            replace(valid[0], source_sha256="A" * 64),
            replace(valid[0], source_sha256="a" * 63),
            replace(valid[0], source_sha256=AlwaysEqual()),  # type: ignore[arg-type]
        )
        for defect in defects:
            candidate = (defect,) + tuple(valid[1:])
            assert_code(
                self,
                source_authority.SOURCE_DIGEST_INVALID,
                lambda candidate=candidate: source_authority.plan_per_size_source_geometry(
                    physical_plan(),
                    source_evidence=candidate,
                ),
            )

        wrong_role = (replace(valid[0], source_role="OTHER"),) + tuple(valid[1:])
        assert_code(
            self,
            source_authority.INVALID_EVIDENCE_SET,
            lambda: source_authority.plan_per_size_source_geometry(
                physical_plan(),
                source_evidence=wrong_role,
            ),
        )

    def test_source_extent_must_match_each_exact_physical_ratio(self) -> None:
        valid = list(evidence_for())
        valid[3] = replace(valid[3], source_extent_px=(350, 441))
        assert_code(
            self,
            source_authority.RASTER_INCOMPATIBLE,
            lambda: source_authority.plan_per_size_source_geometry(
                physical_plan(),
                source_evidence=tuple(valid),
            ),
        )

    def test_forged_physical_handoff_is_rejected_before_evidence_use(self) -> None:
        defects = (
            object(),
            replace(physical_plan(), scene_key=AlwaysEqual()),  # type: ignore[arg-type]
            replace(physical_plan(), release_execution_allowed=True),
        )
        for defect in defects:
            assert_code(
                self,
                source_authority.INVALID_PHYSICAL_PLAN,
                lambda defect=defect: source_authority.plan_per_size_source_geometry(
                    defect,  # type: ignore[arg-type]
                    source_evidence=evidence_for(),
                ),
            )

    def test_plan_is_deeply_immutable_and_never_claims_provenance_or_qa(self) -> None:
        physical = physical_plan()
        evidence = evidence_for()
        physical_before = copy.deepcopy(physical)
        evidence_before = copy.deepcopy(evidence)
        plan = source_authority.plan_per_size_source_geometry(
            physical,
            source_evidence=evidence,
        )
        self.assertEqual(physical, physical_before)
        self.assertEqual(evidence, evidence_before)
        self.assertTrue(plan.exact_size_set_validated)
        self.assertTrue(plan.exact_raster_aspects_validated)
        self.assertFalse(plan.source_locator_validated)
        self.assertFalse(plan.source_content_reviewed)
        self.assertTrue(plan.visual_qa_required)
        self.assertFalse(plan.visual_qa_passed)
        self.assertFalse(plan.render_execution_allowed)
        self.assertFalse(plan.release_execution_allowed)
        with self.assertRaises(FrozenInstanceError):
            plan.source_content_reviewed = True  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            plan.entries[0].source_extent_px = (1, 1)  # type: ignore[misc]

    def test_output_omits_raw_business_identity_and_local_paths(self) -> None:
        fields = set(source_authority.PerSizeSourceGeometryPlan.__dataclass_fields__)
        entry_fields = set(
            source_authority.PerSizeRasterCompatibility.__dataclass_fields__
        )
        forbidden = {
            "artwork_id",
            "group_profile_id",
            "seller_article",
            "wb_article",
            "barcode",
            "path",
            "source_path",
            "locator",
        }
        self.assertTrue(fields.isdisjoint(forbidden))
        self.assertTrue(entry_fields.isdisjoint(forbidden))

    def test_hashes_change_when_source_or_raster_evidence_changes(self) -> None:
        base = source_authority.plan_per_size_source_geometry(
            physical_plan(SAME_RATIO_SIZES),
            source_evidence=evidence_for(SAME_RATIO_SIZES),
        )
        changed_hash_evidence = list(evidence_for(SAME_RATIO_SIZES))
        changed_hash_evidence[0] = replace(
            changed_hash_evidence[0],
            source_sha256=digest_for("SYNTHETIC-CHANGED"),
        )
        changed_hash = source_authority.plan_per_size_source_geometry(
            physical_plan(SAME_RATIO_SIZES),
            source_evidence=tuple(changed_hash_evidence),
        )
        changed_extent_evidence = tuple(
            replace(item, source_extent_px=(600, 1200))
            for item in evidence_for(SAME_RATIO_SIZES)
        )
        changed_extent = source_authority.plan_per_size_source_geometry(
            physical_plan(SAME_RATIO_SIZES),
            source_evidence=changed_extent_evidence,
        )
        self.assertNotEqual(
            base.entries[0].source_sha256,
            changed_hash.entries[0].source_sha256,
        )
        self.assertNotEqual(
            base.entries[0].raster_partition_payload_sha256,
            changed_extent.entries[0].raster_partition_payload_sha256,
        )

    def test_errors_are_fixed_codes_and_do_not_echo_evidence(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-SOURCE-SENTINEL"
        evidence = list(evidence_for())
        evidence[0] = replace(evidence[0], source_sha256=sentinel)
        with self.assertRaises(
            source_authority.SourceGeometryAuthorityError
        ) as caught:
            source_authority.plan_per_size_source_geometry(
                physical_plan(),
                source_evidence=tuple(evidence),
            )
        self.assertEqual(caught.exception.code, source_authority.SOURCE_DIGEST_INVALID)
        self.assertNotIn(sentinel, str(caught.exception))
        for code in (
            source_authority.INVALID_PHYSICAL_PLAN,
            source_authority.INVALID_EVIDENCE_SET,
            source_authority.SIZE_SET_MISMATCH,
            source_authority.SOURCE_DIGEST_INVALID,
            source_authority.SOURCE_METADATA_CONFLICT,
            source_authority.RASTER_INCOMPATIBLE,
            source_authority.INTERNAL_INVARIANT_FAILED,
        ):
            self.assertRegex(code, r"^SG\d{3}_[A-Z_]+$")

    def test_api_is_stdlib_only_and_has_no_io_or_renderer_surface(self) -> None:
        signature = inspect.signature(
            source_authority.plan_per_size_source_geometry
        )
        self.assertEqual(
            tuple(signature.parameters),
            ("physical_format_plan", "source_evidence"),
        )
        self.assertEqual(
            signature.parameters["source_evidence"].kind,
            inspect.Parameter.KEYWORD_ONLY,
        )
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".", 1)[0])
        self.assertTrue(
            imports.isdisjoint(
                {
                    "cv2",
                    "numpy",
                    "PIL",
                    "os",
                    "pathlib",
                    "subprocess",
                    "io",
                    "logging",
                }
            )
        )
        for forbidden in (
            "open(",
            "Path(",
            "getenv(",
            "environ",
            "print(",
            "render_execution_allowed=True",
            "release_execution_allowed=True",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)


if __name__ == "__main__":
    unittest.main()
