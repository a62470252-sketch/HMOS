from __future__ import annotations

import ast
import copy
import hashlib
import inspect
import json
import sys
import tempfile
import unittest
from collections import UserDict
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from types import MappingProxyType


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "slide_geometry_policy.py"
PROJECT_PATH = RUNTIME / "project.base.json"
PROJECT_GENERATOR_PATH = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import geometry_authority  # noqa: E402
import slide_asset_runtime  # noqa: E402
import slide_geometry_policy as policy  # noqa: E402


def physical_plan(selected: tuple[int, int] = (35, 44)) -> data_authority.PhysicalFormatPlan:
    sizes = ((10, 20), (20, 30), (30, 40), (35, 44), (40, 50), (50, 60))
    if selected not in sizes:
        raise AssertionError("synthetic selected size must be in the six-size set")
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
        selected_size_cm=selected,
        release_execution_allowed=False,
    )


def exact_plan(
    selected: tuple[int, int] = (35, 44),
) -> geometry_authority.ExactGeometryPlan:
    return geometry_authority.plan_exact_geometry(
        physical_plan(selected),
        provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
    )


def effective(
    slide_id: str,
    renderer: str,
    *,
    declared: str | None = None,
    placements: list[dict[str, object]] | None = None,
    **extra: object,
) -> dict[str, object]:
    slide: dict[str, object] = {
        "id": slide_id,
        "name": "SYNTHETIC",
        "enabled": True,
        "renderer": renderer,
        "_format_key": "vertical",
    }
    if declared is not None:
        slide[policy.DECLARATION_KEY] = declared
    if placements is not None:
        slide["placements"] = placements
    slide.update(extra)
    return slide


def neutral_candidate(slide_id: str = "08") -> dict[str, object]:
    return effective(
        slide_id,
        "artwork_crops",
        declared=policy.GEOMETRY_NEUTRAL,
        placements=[
            {
                "quad": [[0, 0], [1, 0], [1, 1], [0, 1]],
                "crop_role": "source_detail",
            }
        ],
    )


def exact_slide() -> dict[str, object]:
    return effective(
        "06",
        "sizes_hmos",
        declared=policy.EXACT_SKU_GEOMETRY,
    )


def strict_json_text(text: str) -> dict[str, object]:
    def reject_duplicates(
        pairs: list[tuple[str, object]],
    ) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    value = json.loads(text, object_pairs_hook=reject_duplicates)
    if type(value) is not dict:
        raise ValueError("top level must be an object")
    return value


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def load_generator_slide_helpers(root: Path):
    source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR_PATH))
    names = {
        "_effective_slide_with_verified_asset_hashes",
        "_prevalidate_slide_geometry_contract",
    }
    nodes = [
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name in names
    ]
    if {item.name for item in nodes} != names:
        raise AssertionError("generator slide helpers are incomplete")
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    namespace = {
        "Path": Path,
        "ROOT": root,
        "copy": copy,
        "data_authority": data_authority,
        "geometry_authority": geometry_authority,
        "runtime_config": __import__("runtime_config"),
        "slide_asset_runtime": slide_asset_runtime,
        "slide_geometry_policy": policy,
        "file_sha256": lambda path: hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    exec(compile(module, str(PROJECT_GENERATOR_PATH), "exec"), namespace)
    return (
        namespace["_effective_slide_with_verified_asset_hashes"],
        namespace["_prevalidate_slide_geometry_contract"],
    )


def load_runtime_shared_handoff():
    source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR_PATH))
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef)
        and item.name == "_validate_runtime_shared_slide_handoff"
    )
    namespace = {
        "runtime_config": __import__("runtime_config"),
        "slide_geometry_policy": policy,
    }
    module = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    exec(compile(module, str(PROJECT_GENERATOR_PATH), "exec"), namespace)
    return namespace["_validate_runtime_shared_slide_handoff"]


class SlideGeometryPolicyTests(unittest.TestCase):
    def test_accepted_10_plus_1_contract_is_exact(self) -> None:
        self.assertEqual(len(policy.ACCEPTED_SHARED_SLIDE_IDS), 10)
        self.assertEqual(policy.EXACT_SIZE_SLIDE_ID, "06")
        self.assertEqual(len(policy.ACCEPTED_SLIDE_IDS), 11)
        self.assertEqual(
            policy.accepted_geometry_class("06"),
            policy.EXACT_SKU_GEOMETRY,
        )
        for slide_id in policy.ACCEPTED_SHARED_SLIDE_IDS:
            self.assertEqual(
                policy.accepted_geometry_class(slide_id),
                policy.GEOMETRY_NEUTRAL,
            )

    def test_neutral_authority_is_narrowly_pinned_and_not_caller_supplied(self) -> None:
        self.assertEqual(
            dict(policy.PINNED_NEUTRAL_CERTIFICATIONS),
            {
                ("01", "vertical"): (
                    "dce6ea4f27caeef6c4884a073ba61d9a8cf91e290a3c3f0a630b5eadcf50938d"
                ),
                ("02", "vertical"): (
                    "33f6079844fb04af7b378a4e74334aad4f5d42f3c274f07824c4172858d6d483"
                ),
                ("03", "vertical"): (
                    "e0e2f7ad3b1ea88fce2e701737333b41b059ab18b3f71530a1f1aafc277f3d9f"
                ),
                ("04", "vertical"): (
                    "331ce538b3c6e026cf0c4be61c0fc5cfaf71b50e4bd20cdf70541d9aed281655"
                ),
                ("05", "vertical"): (
                    "18b37264674f17ffe77327d417b4cfe5c4dddd7dad5d0090494ca35c17821dfb"
                ),
                ("07", "vertical"): (
                    "3020a53053fa7234763844a0cf0f2b30d2b996dba6019ab5ee531617db893d51"
                ),
                ("08", "vertical"): (
                    "a4804e2f7863d6b3f80ec1dc186c98acfb9ea5f830887f75b7dc0584f3c870d8"
                ),
                ("09", "vertical"): (
                    "04250b93aa3ae0fe82ae96e499f6e5642902704f9a1d7630b124a12f8a880f60"
                ),
                ("10", "vertical"): (
                    "f5ef34f9622698db6443c9a4500caf038a085f81309224ca1b815a9f9368fb3d"
                ),
                ("11", "vertical"): (
                    "a3f5851a3871472f48546b54701a19c9e2b2c2fbd2176e5b39a2597471d8a6e9"
                ),
            },
        )
        with self.assertRaises(TypeError):
            policy.PINNED_NEUTRAL_CERTIFICATIONS[("05", "vertical")] = "a" * 64
        signature = inspect.signature(policy.classify_slide_geometry_capability)
        self.assertEqual(tuple(signature.parameters), ("effective_slide",))
        plan_signature = inspect.signature(policy.plan_slide_geometry_policy)
        self.assertNotIn("neutral_certification_digest", plan_signature.parameters)
        self.assertNotIn("exact_geometry_plan_digest", plan_signature.parameters)

    def test_effective_format_merge_matches_active_empty_variant_behavior(self) -> None:
        original = {
            "id": "05",
            "name": "BASE-NAME",
            "enabled": True,
            "renderer": "static",
            "placements": [{"value": 1}],
            "format_variants": {
                "square": {
                    "name": "IGNORED-VARIANT-NAME",
                    "template": "SYNTHETIC-SQUARE",
                    "placement_overrides": [{"value": 2}],
                },
                "horizontal": {},
            },
        }
        before = copy.deepcopy(original)
        square = policy.effective_slide_for_format(original, "square")
        self.assertEqual(original, before)
        self.assertEqual(square["name"], "BASE-NAME")
        self.assertEqual(square["template"], "SYNTHETIC-SQUARE")
        self.assertEqual(square["placements"], [{"value": 2}])
        self.assertNotIn("format_variants", square)
        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
            policy.effective_slide_for_format(original, "horizontal")
        self.assertEqual(caught.exception.code, policy.ERROR_FORMAT_VARIANT_MISSING)

    def test_enabled_renderer_and_plain_json_identity_fail_closed(self) -> None:
        for candidate, code in (
            (
                effective(
                    "06",
                    "sizes_hmos",
                    declared=policy.EXACT_SKU_GEOMETRY,
                    enabled=False,
                ),
                policy.ERROR_SLIDE_DISABLED,
            ),
            (
                effective(
                    "06",
                    " sizes_hmos ",
                    declared=policy.EXACT_SKU_GEOMETRY,
                ),
                policy.ERROR_RENDERER_INVALID,
            ),
            (
                effective(
                    "06",
                    "SIZES_HMOS",
                    declared=policy.EXACT_SKU_GEOMETRY,
                ),
                policy.ERROR_RENDERER_INVALID,
            ),
        ):
            result = policy.audit_effective_slide(
                candidate,
                physical_format_plan=physical_plan(),
                exact_geometry_plan=exact_plan(),
            )
            self.assertEqual(result.status, "BLOCKED")
            self.assertEqual(result.blocker_code, code)

        with self.assertRaisesRegex(
            policy.SlideGeometryPolicyError,
            f"^{policy.ERROR_INPUT_INVALID}$",
        ):
            policy.classify_slide_geometry_capability(UserDict(neutral_candidate()))

    def test_exact_renderers_are_independently_derived(self) -> None:
        for renderer in sorted(policy.EXACT_RENDERERS):
            with self.subTest(renderer=renderer):
                capability = policy.classify_slide_geometry_capability(
                    effective("06", renderer)
                )
                self.assertEqual(
                    capability.derived_class,
                    policy.EXACT_SKU_GEOMETRY,
                )
                self.assertIn(policy.TRIGGER_RENDERER, capability.trigger_codes)

    def test_shared_exact_capability_is_a_contract_blocker(self) -> None:
        physical = physical_plan()
        geometry = exact_plan()
        for slide_id in ("01", "02", "03", "04", "09", "10"):
            with self.subTest(slide_id=slide_id):
                audit = policy.audit_effective_slide(
                    effective(
                        slide_id,
                        "artwork_quads",
                        declared=policy.GEOMETRY_NEUTRAL,
                    ),
                    physical_format_plan=physical,
                    exact_geometry_plan=geometry,
                )
                self.assertEqual(audit.derived_class, policy.EXACT_SKU_GEOMETRY)
                self.assertEqual(
                    audit.blocker_code,
                    policy.ERROR_CLASS_CONTRACT_MISMATCH,
                )

    def test_slide_06_uses_actual_strict_geometry_handoff(self) -> None:
        first = policy.plan_slide_geometry_policy(
            exact_slide(),
            physical_format_plan=physical_plan(),
            exact_geometry_plan=exact_plan(),
        )
        repeated = policy.plan_slide_geometry_policy(
            copy.deepcopy(exact_slide()),
            physical_format_plan=copy.deepcopy(physical_plan()),
            exact_geometry_plan=copy.deepcopy(exact_plan()),
        )
        changed = policy.plan_slide_geometry_policy(
            exact_slide(),
            physical_format_plan=physical_plan((30, 40)),
            exact_geometry_plan=exact_plan((30, 40)),
        )
        self.assertEqual(first, repeated)
        self.assertRegex(first.exact_geometry_plan_digest or "", r"^[0-9a-f]{64}$")
        self.assertIsNone(first.neutral_certification_digest)
        self.assertNotEqual(first.policy_fingerprint, changed.policy_fingerprint)
        self.assertFalse(first.render_execution_allowed)
        self.assertFalse(first.release_execution_allowed)
        with self.assertRaises(FrozenInstanceError):
            first.render_execution_allowed = True  # type: ignore[misc]

    def test_forged_or_mismatched_exact_handoff_fails_closed(self) -> None:
        physical = physical_plan()
        geometry = exact_plan()
        cases = (
            (replace(physical, scene_key=AlwaysEqual()), geometry),
            (physical, replace(geometry, version=AlwaysEqual())),
            (physical_plan((30, 40)), geometry),
            (object(), geometry),
            (physical, object()),
        )
        for index, (candidate_physical, candidate_geometry) in enumerate(cases):
            with self.subTest(case=index):
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.plan_slide_geometry_policy(
                        exact_slide(),
                        physical_format_plan=candidate_physical,
                        exact_geometry_plan=candidate_geometry,
                    )
                self.assertEqual(
                    caught.exception.code,
                    policy.ERROR_EXACT_HANDOFF_INVALID,
                )

    def test_neutral_candidate_stays_unproven_despite_public_digest(self) -> None:
        slide = neutral_candidate()
        slide["id"] = "01"
        slide["_format_key"] = "square"
        candidate_digest = policy.canonical_effective_slide_digest(slide)
        capability = policy.classify_slide_geometry_capability(slide)
        self.assertEqual(
            capability.candidate_effective_slide_digest,
            candidate_digest,
        )
        self.assertEqual(capability.derived_class, policy.GEOMETRY_CLASS_UNPROVEN)
        self.assertIsNone(capability.neutral_certification_digest)
        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
            policy.plan_slide_geometry_policy(slide)
        self.assertEqual(caught.exception.code, policy.ERROR_CLASS_UNPROVEN)

    def test_future_neutral_pin_requires_exact_verified_asset_hashes(self) -> None:
        template_hash = "a" * 64
        lighting_hash = "b" * 64
        verified = neutral_candidate()
        verified["template"] = "SYNTHETIC-TEMPLATE"
        verified[policy.RESOLVED_TEMPLATE_SHA256_KEY] = template_hash
        certificate = policy.canonical_effective_slide_digest(verified)
        original = policy.PINNED_NEUTRAL_CERTIFICATIONS
        try:
            policy.PINNED_NEUTRAL_CERTIFICATIONS = MappingProxyType(
                {("08", "vertical"): certificate}
            )
            accepted = policy.classify_slide_geometry_capability(verified)
            self.assertEqual(accepted.derived_class, policy.GEOMETRY_NEUTRAL)
            self.assertEqual(accepted.neutral_certification_digest, certificate)

            for missing_or_changed in (
                neutral_candidate(),
                {
                    **verified,
                    policy.RESOLVED_TEMPLATE_SHA256_KEY: "c" * 64,
                },
            ):
                with self.subTest(case="template"):
                    with self.assertRaises(
                        policy.SlideGeometryPolicyError
                    ) as caught:
                        policy.classify_slide_geometry_capability(
                            missing_or_changed
                        )
                    self.assertEqual(
                        caught.exception.code,
                        policy.ERROR_NEUTRAL_CERTIFICATE_INVALID,
                    )

            with_lighting = {
                **verified,
                "lighting_template": "SYNTHETIC-LIGHTING",
                policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY: lighting_hash,
            }
            lighting_certificate = policy.canonical_effective_slide_digest(
                with_lighting
            )
            policy.PINNED_NEUTRAL_CERTIFICATIONS = MappingProxyType(
                {("08", "vertical"): lighting_certificate}
            )
            accepted_lighting = policy.classify_slide_geometry_capability(
                with_lighting
            )
            self.assertEqual(
                accepted_lighting.neutral_certification_digest,
                lighting_certificate,
            )
            missing_lighting_hash = dict(with_lighting)
            missing_lighting_hash.pop(
                policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY
            )
            with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                policy.classify_slide_geometry_capability(missing_lighting_hash)
            self.assertEqual(
                caught.exception.code,
                policy.ERROR_NEUTRAL_CERTIFICATE_INVALID,
            )
        finally:
            policy.PINNED_NEUTRAL_CERTIFICATIONS = original

    def test_editorial_crop_quad_is_only_neutral_capable(self) -> None:
        candidate = neutral_candidate()
        candidate["id"] = "01"
        candidate["_format_key"] = "square"
        editorial = policy.classify_slide_geometry_capability(candidate)
        unproven_quad = policy.classify_slide_geometry_capability(
            effective(
                "05",
                "artwork_crops",
                placements=[{"quad": [[0, 0], [1, 0], [1, 1], [0, 1]]}],
            )
        )
        self.assertEqual(editorial.derived_class, policy.GEOMETRY_CLASS_UNPROVEN)
        self.assertNotIn(policy.TRIGGER_DESTINATION_QUAD, editorial.trigger_codes)
        self.assertEqual(unproven_quad.derived_class, policy.EXACT_SKU_GEOMETRY)
        self.assertIn(policy.TRIGGER_DESTINATION_QUAD, unproven_quad.trigger_codes)

    def test_geometry_keys_trigger_exact(self) -> None:
        samples = {
            "physical_size_cm": policy.TRIGGER_PHYSICAL_KEY,
            "source_partition": policy.TRIGGER_SOURCE_PARTITION,
            "product_depth_cm": policy.TRIGGER_DEPTH,
            "selectedSizeCm": policy.TRIGGER_SELECTED_SIZE,
            "gallery_wrap": policy.TRIGGER_WRAP,
            "product_silhouette": policy.TRIGGER_PRODUCT_PROJECTION,
            "right_plane": policy.TRIGGER_SIDE_PLANE,
            "mount_mode": policy.TRIGGER_PRODUCT_PROJECTION,
            "shadow_offset": policy.TRIGGER_PRODUCT_FORM_SHADOW,
        }
        for key, expected in samples.items():
            with self.subTest(key=key):
                capability = policy.classify_slide_geometry_capability(
                    effective("05", "static", nested={key: "SYNTHETIC"})
                )
                self.assertEqual(capability.derived_class, policy.EXACT_SKU_GEOMETRY)
                self.assertIn(expected, capability.trigger_codes)

    def test_every_legacy_override_key_is_rejected_recursively(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-VALUE"
        for key in sorted(policy.FORBIDDEN_OVERRIDE_KEYS):
            with self.subTest(key=key):
                slide = effective("05", "static", nested=[{"deep": {key: sentinel}}])
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.classify_slide_geometry_capability(slide)
                self.assertEqual(caught.exception.code, policy.ERROR_LEGACY_OVERRIDE)
                self.assertNotIn(sentinel, str(caught.exception))
        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
            policy.classify_slide_geometry_capability(
                effective("05", "static", nested={"wrapMode": sentinel})
            )
        self.assertEqual(caught.exception.code, policy.ERROR_LEGACY_OVERRIDE)

    def test_every_legacy_or_missing_mode_is_rejected(self) -> None:
        for legacy in sorted(policy.LEGACY_MODE_STRINGS):
            with self.subTest(legacy=legacy):
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.classify_slide_geometry_capability(
                        effective("05", "static", nested={"value": legacy})
                    )
                self.assertEqual(caught.exception.code, policy.ERROR_LEGACY_MODE)
        for missing in sorted(policy.UNPROVEN_MODE_STRINGS):
            with self.subTest(missing=missing):
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.classify_slide_geometry_capability(
                        effective("05", "static", crop_mode=missing)
                    )
                self.assertEqual(caught.exception.code, policy.ERROR_LEGACY_MODE)

    def test_declaration_must_exist_use_enum_and_equal_derived(self) -> None:
        cases = (
            (effective("06", "sizes_hmos"), policy.ERROR_DECLARATION_MISSING),
            (
                effective("06", "sizes_hmos", declared="SYNTHETIC"),
                policy.ERROR_DECLARATION_INVALID,
            ),
            (
                effective("06", "sizes_hmos", declared=policy.GEOMETRY_NEUTRAL),
                policy.ERROR_DECLARATION_MISMATCH,
            ),
        )
        for slide, expected in cases:
            with self.subTest(expected=expected):
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.plan_slide_geometry_policy(
                        slide,
                        physical_format_plan=physical_plan(),
                        exact_geometry_plan=exact_plan(),
                    )
                self.assertEqual(caught.exception.code, expected)

    def test_project_slide_set_rejects_missing_duplicate_or_new_master(self) -> None:
        base_slides = [
            {
                "id": slide_id,
                "name": "SYNTHETIC",
                "enabled": True,
                "renderer": "sizes_hmos" if slide_id == "06" else "static",
            }
            for slide_id in policy.ACCEPTED_SLIDE_IDS
        ]
        projects = []
        missing = {"slides": copy.deepcopy(base_slides[:-1])}
        projects.append(missing)
        duplicate = {"slides": copy.deepcopy(base_slides)}
        duplicate["slides"][-1]["id"] = "10"
        projects.append(duplicate)
        added = {"slides": copy.deepcopy(base_slides)}
        added["slides"].append(
            {"id": "12", "name": "SYNTHETIC", "enabled": True, "renderer": "static"}
        )
        projects.append(added)
        for project in projects:
            with self.subTest(count=len(project["slides"])):
                with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                    policy.audit_project_slides(project, format_key="vertical")
                self.assertEqual(caught.exception.code, policy.ERROR_SLIDE_SET_INVALID)

    def test_project_audit_cannot_pass_unreviewed_shared_slides(self) -> None:
        slides = []
        for slide_id in policy.ACCEPTED_SLIDE_IDS:
            if slide_id == "06":
                slides.append(
                    {
                        "id": slide_id,
                        "name": "SYNTHETIC",
                        "enabled": True,
                        "renderer": "sizes_hmos",
                        policy.DECLARATION_KEY: policy.EXACT_SKU_GEOMETRY,
                    }
                )
            else:
                slides.append(
                    {
                        "id": slide_id,
                        "name": "SYNTHETIC",
                        "enabled": True,
                        "renderer": "static",
                        policy.DECLARATION_KEY: policy.GEOMETRY_NEUTRAL,
                    }
                )
        results = policy.audit_project_slides(
            {"slides": slides},
            format_key="vertical",
            physical_format_plans={"06": physical_plan()},
            exact_geometry_plans={"06": exact_plan()},
        )
        by_id = {item.slide_id: item for item in results}
        self.assertEqual(by_id["06"].status, "PASS_NO_RENDER")
        for slide_id in policy.ACCEPTED_SHARED_SLIDE_IDS:
            self.assertEqual(by_id[slide_id].status, "BLOCKED")
            expected = (
                policy.ERROR_NEUTRAL_CERTIFICATE_INVALID
                if slide_id in policy.ACCEPTED_SHARED_SLIDE_IDS
                else policy.ERROR_CLASS_UNPROVEN
            )
            self.assertEqual(by_id[slide_id].blocker_code, expected)

    def test_generator_preoutput_handoff_blocks_unproven_10_plus_1_safely(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-SLIDE-SENTINEL"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "synthetic-template.png").write_bytes(b"SYNTHETIC-TEMPLATE")
            project = {
                "slides": [
                    effective(
                        slide_id,
                        "sizes_hmos" if slide_id == "06" else "static",
                        declared=(
                            policy.EXACT_SKU_GEOMETRY
                            if slide_id == "06"
                            else policy.GEOMETRY_NEUTRAL
                        ),
                        note=sentinel,
                        template="synthetic-template.png",
                        template_scope="local",
                    )
                    for slide_id in policy.ACCEPTED_SLIDE_IDS
                ]
            }
            _, prevalidate = load_generator_slide_helpers(root)
            runtime_config = __import__("runtime_config")
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                prevalidate(project, physical_plan(), exact_plan(), root)
            self.assertEqual(
                str(caught.exception),
                "accepted 10+1 slide geometry policy remains blocked",
            )
            self.assertNotIn(sentinel, str(caught.exception))

    def test_generator_hashes_contained_effective_assets_before_policy(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            local_asset = root / "local-template.png"
            approved_asset = root / "approved-template.png"
            lighting_asset = root / "lighting.png"
            local_asset.write_bytes(b"LOCAL-V1")
            approved_asset.write_bytes(b"APPROVED-V1")
            lighting_asset.write_bytes(b"LIGHTING-V1")
            resolve_effective, _ = load_generator_slide_helpers(root)

            local = resolve_effective(
                effective(
                    "05",
                    "artwork_crops",
                    template=local_asset.name,
                    template_scope="local",
                    **{policy.RESOLVED_TEMPLATE_SHA256_KEY: "d" * 64},
                ),
                format_key="vertical",
                references=root,
            )
            self.assertEqual(
                local[policy.RESOLVED_TEMPLATE_SHA256_KEY],
                hashlib.sha256(b"LOCAL-V1").hexdigest(),
            )

            approved = resolve_effective(
                effective(
                    "11",
                    "support_hmos",
                    template=approved_asset.name,
                    lighting_template=lighting_asset.name,
                ),
                format_key="vertical",
                references=root,
            )
            self.assertEqual(
                approved[policy.RESOLVED_TEMPLATE_SHA256_KEY],
                hashlib.sha256(b"APPROVED-V1").hexdigest(),
            )
            self.assertEqual(
                approved[policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY],
                hashlib.sha256(b"LIGHTING-V1").hexdigest(),
            )

            local_asset.write_bytes(b"LOCAL-V2")
            changed = resolve_effective(
                effective(
                    "05",
                    "artwork_crops",
                    template=local_asset.name,
                    template_scope="local",
                ),
                format_key="vertical",
                references=root,
            )
            self.assertNotEqual(
                local[policy.RESOLVED_TEMPLATE_SHA256_KEY],
                changed[policy.RESOLVED_TEMPLATE_SHA256_KEY],
            )

            runtime_config = __import__("runtime_config")
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                resolve_effective(
                    effective(
                        "05",
                        "artwork_crops",
                        template="../escape.png",
                        template_scope="local",
                    ),
                    format_key="vertical",
                    references=root,
                )
            self.assertEqual(
                str(caught.exception),
                "slide geometry asset dependency could not be verified",
            )

            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                resolve_effective(
                    effective(
                        "05",
                        "artwork_crops",
                        template=local_asset.name,
                        template_scope=[],
                    ),
                    format_key="vertical",
                    references=root,
                )
            self.assertEqual(
                str(caught.exception),
                "slide geometry asset scope is invalid",
            )

    def test_prevalidation_returns_hash_bound_project_without_mutating_input(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            template = root / "template.png"
            template.write_bytes(b"SYNTHETIC-PREFLIGHT-TEMPLATE")
            slides = []
            for slide_id in policy.ACCEPTED_SLIDE_IDS:
                slides.append(
                    {
                        "id": slide_id,
                        "name": "SYNTHETIC",
                        "enabled": True,
                        "renderer": (
                            "sizes_hmos" if slide_id == "06" else "static"
                        ),
                        policy.DECLARATION_KEY: (
                            policy.EXACT_SKU_GEOMETRY
                            if slide_id == "06"
                            else policy.GEOMETRY_NEUTRAL
                        ),
                        "template": "template.png",
                        "template_scope": "local",
                        policy.RESOLVED_TEMPLATE_SHA256_KEY: "0" * 64,
                    }
                )
            project = {"slides": slides}
            before = copy.deepcopy(project)
            resolve_effective, prevalidate = load_generator_slide_helpers(root)
            certificates = {}
            for slide in slides:
                if slide["id"] == "06":
                    continue
                effective_slide = resolve_effective(
                    slide,
                    format_key="vertical",
                    references=root,
                )
                certificates[(slide["id"], "vertical")] = (
                    policy.canonical_effective_slide_digest(effective_slide)
                )
            original = policy.PINNED_NEUTRAL_CERTIFICATIONS
            try:
                policy.PINNED_NEUTRAL_CERTIFICATIONS = MappingProxyType(
                    certificates
                )
                fingerprints, prepared = prevalidate(
                    project,
                    physical_plan(),
                    exact_plan(),
                    root,
                )
            finally:
                policy.PINNED_NEUTRAL_CERTIFICATIONS = original
        self.assertEqual(project, before)
        self.assertIsNot(prepared, project)
        self.assertEqual(set(fingerprints), set(policy.ACCEPTED_SLIDE_IDS))
        expected_hash = hashlib.sha256(
            b"SYNTHETIC-PREFLIGHT-TEMPLATE"
        ).hexdigest()
        for slide in prepared["slides"]:
            self.assertEqual(
                slide[policy.RESOLVED_TEMPLATE_SHA256_KEY],
                expected_hash,
            )
            self.assertNotEqual(
                slide[policy.RESOLVED_TEMPLATE_SHA256_KEY],
                "0" * 64,
            )

    def test_runtime_shared_handoff_rejects_mutation_after_prevalidation(self) -> None:
        validate_runtime = load_runtime_shared_handoff()
        slides = {
            slide_id: effective(
                slide_id,
                "static",
                declared=policy.GEOMETRY_NEUTRAL,
                template="synthetic-template.png",
                template_scope="local",
                **{policy.RESOLVED_TEMPLATE_SHA256_KEY: "a" * 64},
            )
            for slide_id in policy.ACCEPTED_SHARED_SLIDE_IDS
        }
        certificates = MappingProxyType(
            {
                (slide_id, "vertical"):
                policy.canonical_effective_slide_digest(slide)
                for slide_id, slide in slides.items()
            }
        )
        original = policy.PINNED_NEUTRAL_CERTIFICATIONS
        try:
            policy.PINNED_NEUTRAL_CERTIFICATIONS = certificates
            fingerprints = {}
            point_of_use = {}
            for slide_id in policy.ACCEPTED_SHARED_SLIDE_IDS:
                audit = policy.audit_effective_slide(slides[slide_id])
                self.assertEqual(audit.status, "PASS_NO_RENDER")
                fingerprints[slide_id] = audit.policy_fingerprint
                point_of_use[slide_id] = (
                    slides[slide_id],
                    {},
                    object(),
                    None,
                    None,
                )
            validate_runtime(point_of_use, fingerprints)

            changed = copy.deepcopy(point_of_use)
            changed["08"][0]["verification_fields"] = [
                "package_contents_verified"
            ]
            with self.assertRaisesRegex(
                __import__("runtime_config").ConfigurationError,
                "^runtime shared slide policy diverges from prevalidation$",
            ):
                validate_runtime(changed, fingerprints)
        finally:
            policy.PINNED_NEUTRAL_CERTIFICATIONS = original

    def test_project_handoff_maps_are_plain_paired_and_exact_slide_only(self) -> None:
        project = {
            "slides": [
                effective(
                    slide_id,
                    "sizes_hmos" if slide_id == "06" else "artwork_crops",
                    declared=(
                        policy.EXACT_SKU_GEOMETRY
                        if slide_id == "06"
                        else policy.GEOMETRY_NEUTRAL
                    ),
                )
                for slide_id in policy.ACCEPTED_SLIDE_IDS
            ]
        }
        invalid_pairs = (
            (UserDict({"06": physical_plan()}), {"06": exact_plan()}),
            ({"06": physical_plan()}, UserDict({"06": exact_plan()})),
            ({"06": physical_plan()}, {}),
            ({"05": physical_plan()}, {"05": exact_plan()}),
        )
        for physical_map, exact_map in invalid_pairs:
            with self.assertRaisesRegex(
                policy.SlideGeometryPolicyError,
                f"^{policy.ERROR_INPUT_INVALID}$",
            ):
                policy.audit_project_slides(
                    project,
                    format_key="vertical",
                    physical_format_plans=physical_map,
                    exact_geometry_plans=exact_map,
                )

    def test_nonthrowing_audit_sanitizes_unexpected_failures(self) -> None:
        original = policy.classify_slide_geometry_capability
        try:
            def fail_unexpectedly(_value: object) -> object:
                raise RuntimeError("SYNTHETIC-SENTINEL")

            policy.classify_slide_geometry_capability = fail_unexpectedly
            result = policy.audit_effective_slide(neutral_candidate())
        finally:
            policy.classify_slide_geometry_capability = original
        self.assertEqual(result.status, "BLOCKED")
        self.assertEqual(result.blocker_code, policy.ERROR_INPUT_INVALID)
        self.assertNotIn("SENTINEL", str(result))

    def test_current_project_base_static_audit_matches_known_blockers(self) -> None:
        project = strict_json_text(PROJECT_PATH.read_text(encoding="utf-8-sig"))
        results = policy.audit_project_slides(project, format_key="vertical")
        by_id = {item.slide_id: item for item in results}
        for slide_id in {"01", "02", "03", "04"}:
            self.assertEqual(by_id[slide_id].status, "BLOCKED")
            self.assertEqual(
                by_id[slide_id].blocker_code,
                policy.ERROR_NEUTRAL_CERTIFICATE_INVALID,
            )
        self.assertEqual(by_id["07"].blocker_code, policy.ERROR_NEUTRAL_CERTIFICATE_INVALID)
        for slide_id in {"05", "08", "10", "11"}:
            self.assertEqual(
                by_id[slide_id].blocker_code,
                policy.ERROR_NEUTRAL_CERTIFICATE_INVALID,
            )
        self.assertEqual(by_id["06"].derived_class, policy.EXACT_SKU_GEOMETRY)
        self.assertEqual(by_id["06"].blocker_code, policy.ERROR_EXACT_HANDOFF_INVALID)
        self.assertEqual(set(by_id), set(policy.ACCEPTED_SLIDE_IDS))

    def test_candidate_fingerprints_are_deterministic_but_not_certificates(self) -> None:
        one = neutral_candidate()
        one["id"] = "01"
        one["_format_key"] = "square"
        two = dict(reversed(list(one.items())))
        first = policy.classify_slide_geometry_capability(one)
        second = policy.classify_slide_geometry_capability(two)
        self.assertEqual(
            first.candidate_effective_slide_digest,
            second.candidate_effective_slide_digest,
        )
        self.assertEqual(first.derived_class, policy.GEOMETRY_CLASS_UNPROVEN)
        self.assertIsNone(first.neutral_certification_digest)

    def test_invalid_values_case_collisions_and_duplicate_json_fail_redacted(self) -> None:
        invalid = effective("05", "static")
        invalid["nested"] = {"Key": "SYNTHETIC-SENSITIVE", "key": "OTHER"}
        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
            policy.classify_slide_geometry_capability(invalid)
        self.assertEqual(caught.exception.code, policy.ERROR_INPUT_INVALID)
        self.assertNotIn("SYNTHETIC-SENSITIVE", str(caught.exception))
        with self.assertRaises(ValueError):
            strict_json_text('{"slides": [], "slides": "SYNTHETIC-SENSITIVE"}')

    def test_core_is_stdlib_pure_and_has_no_path_environment_or_io_surface(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertTrue(
            imported.isdisjoint(
                {"PIL", "cv2", "io", "numpy", "os", "pathlib", "requests", "subprocess", "urllib"}
            )
        )
        for forbidden in ("Path(", "environ", "getenv(", "open(", "read_text(", "write_text("):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        self.assertEqual(
            tuple(inspect.signature(policy.plan_slide_geometry_policy).parameters),
            ("effective_slide", "physical_format_plan", "exact_geometry_plan"),
        )


if __name__ == "__main__":
    unittest.main()
