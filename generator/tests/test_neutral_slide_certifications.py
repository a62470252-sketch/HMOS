from __future__ import annotations

import ast
import copy
import hashlib
import json
import struct
import sys
import unittest
import zlib
from pathlib import Path


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
PROJECT_GENERATOR_PATH = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import slide_geometry_policy as policy  # noqa: E402


EXPECTED_TEMPLATE_HASHES = {
    "01": "d15a1c8dfb913bc09db91e13032d738635356eba5a8398f7686795cbff508f20",
    "02": "24572131b845fbadc4f702563cb969abf1d31e2ea832f8635f2d8d9779274708",
    "03": "6139b12183fb2c664f919d10ef9aa64aa35432ea0fe7e2d9c7ce030003e7268d",
    "04": "d08c4cc33484e8236f5af3185ee883f6319f31d2e0ba52520b9a4122d049b670",
    "05": "e178f4cb8dcea793dcb9c75f499a84c0fb73e95fa6e94209db0e5aaeed6ed0e7",
    "07": "1f736a9c16547494336dc1505fee1a092daa57987adafffd2c15f97e9994f1ad",
    "08": "4d127d592161bc033f7df9149fbd5b54947c7a64badb1fb4fcaa140a4a6928ee",
    "09": "1097e0ba806c4719a9aea908e5f2b50d1a52c529434ca46613eb1d3feb8528c3",
    "10": "356a79a05a14a8d92ee4c8b0904baff183c6ecac64e85e26120c8af1c2a866b4",
    "11": "c4a03442269379ddf934b114a75443a20b618ca0128a65112e79806cab9b2bec",
}
EXPECTED_CERTIFICATES = {
    "01": "dce6ea4f27caeef6c4884a073ba61d9a8cf91e290a3c3f0a630b5eadcf50938d",
    "02": "33f6079844fb04af7b378a4e74334aad4f5d42f3c274f07824c4172858d6d483",
    "03": "e0e2f7ad3b1ea88fce2e701737333b41b059ab18b3f71530a1f1aafc277f3d9f",
    "04": "331ce538b3c6e026cf0c4be61c0fc5cfaf71b50e4bd20cdf70541d9aed281655",
    "05": "18b37264674f17ffe77327d417b4cfe5c4dddd7dad5d0090494ca35c17821dfb",
    "07": "3020a53053fa7234763844a0cf0f2b30d2b996dba6019ab5ee531617db893d51",
    "08": "a4804e2f7863d6b3f80ec1dc186c98acfb9ea5f830887f75b7dc0584f3c870d8",
    "09": "04250b93aa3ae0fe82ae96e499f6e5642902704f9a1d7630b124a12f8a880f60",
    "10": "f5ef34f9622698db6443c9a4500caf038a085f81309224ca1b815a9f9368fb3d",
    "11": "a3f5851a3871472f48546b54701a19c9e2b2c2fbd2176e5b39a2597471d8a6e9",
}


def load_project() -> dict[str, object]:
    value = json.loads(PROJECT_PATH.read_text(encoding="utf-8-sig"))
    if type(value) is not dict:
        raise AssertionError("project base must be an object")
    return value


def certified_effective(slide_id: str) -> dict[str, object]:
    project = load_project()
    slides = project.get("slides")
    if type(slides) is not list:
        raise AssertionError("project slides must be a list")
    slide = next(
        item
        for item in slides
        if type(item) is dict and item.get("id") == slide_id
    )
    effective = policy.effective_slide_for_format(slide, "vertical")
    effective[policy.RESOLVED_TEMPLATE_SHA256_KEY] = EXPECTED_TEMPLATE_HASHES[
        slide_id
    ]
    return effective


class NeutralSlideCertificationTests(unittest.TestCase):
    def test_certifications_are_exact_vertical_and_no_render(self) -> None:
        self.assertEqual(
            dict(policy.PINNED_NEUTRAL_CERTIFICATIONS),
            {
                (slide_id, "vertical"): digest
                for slide_id, digest in EXPECTED_CERTIFICATES.items()
            },
        )
        for slide_id in EXPECTED_CERTIFICATES:
            with self.subTest(slide_id=slide_id):
                effective = certified_effective(slide_id)
                self.assertEqual(
                    policy.canonical_effective_slide_digest(effective),
                    EXPECTED_CERTIFICATES[slide_id],
                )
                capability = policy.classify_slide_geometry_capability(effective)
                self.assertEqual(capability.derived_class, policy.GEOMETRY_NEUTRAL)
                self.assertEqual(capability.trigger_codes, ())
                plan = policy.plan_slide_geometry_policy(effective)
                self.assertEqual(plan.status, "SLIDE_GEOMETRY_CLASSIFIED_NO_RENDER")
                self.assertEqual(plan.accepted_class, policy.GEOMETRY_NEUTRAL)
                self.assertFalse(plan.render_execution_allowed)
                self.assertFalse(plan.release_execution_allowed)
                self.assertIsNone(plan.exact_geometry_plan_digest)

    def test_local_template_bytes_match_the_pins(self) -> None:
        templates = {
            "01": RUNTIME / "layered_templates" / "01_Hero_GEOMETRY_NEUTRAL_AI_R1.png",
            "02": RUNTIME / "layered_templates" / "02_Atmosphere_GEOMETRY_NEUTRAL_AI_R1.png",
            "03": RUNTIME / "layered_templates" / "03_Interior_GEOMETRY_NEUTRAL_FLAT_EDITORIAL_AI_R2.png",
            "04": RUNTIME / "layered_templates" / "04_Palette_GEOMETRY_NEUTRAL_AI_R1.png",
            "05": RUNTIME / "layered_templates" / "05_Details_SEMANTIC_CLEAN.png",
            "07": RUNTIME / "layered_templates" / "07_Materials_GEOMETRY_NEUTRAL_AI_R2.png",
            "08": RUNTIME / "layered_templates" / "08_Completeness_GEOMETRY_NEUTRAL_AI_R1.png",
            "09": RUNTIME / "layered_templates" / "09_Gift_GEOMETRY_NEUTRAL_AI_R1.png",
            "10": RUNTIME / "layered_templates" / "10_Closing_GEOMETRY_NEUTRAL_AI_R1.png",
        }
        for slide_id, template in templates.items():
            with self.subTest(slide_id=slide_id):
                self.assertTrue(template.is_file())
                self.assertEqual(
                    hashlib.sha256(template.read_bytes()).hexdigest(),
                    EXPECTED_TEMPLATE_HASHES[slide_id],
                )

    def test_slide_07_retains_exact_unvalidated_cabx_chunk(self) -> None:
        data = (
            RUNTIME
            / "layered_templates"
            / "07_Materials_GEOMETRY_NEUTRAL_AI_R2.png"
        ).read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        position = 8
        chunks: list[tuple[bytes, int]] = []
        while position < len(data):
            length = struct.unpack(">I", data[position : position + 4])[0]
            chunk_type = data[position + 4 : position + 8]
            chunks.append((chunk_type, length))
            position += 12 + length
        self.assertEqual(chunks[0], (b"IHDR", 13))
        self.assertEqual(chunks[1], (b"caBX", 24914))
        self.assertEqual(chunks[-1], (b"IEND", 0))
        self.assertEqual(position, len(data))

    def test_slide_08_retains_exact_unvalidated_cabx_chunk(self) -> None:
        data = (
            RUNTIME
            / "layered_templates"
            / "08_Completeness_GEOMETRY_NEUTRAL_AI_R1.png"
        ).read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        position = 8
        chunks: list[tuple[bytes, int]] = []
        while position < len(data):
            self.assertLessEqual(position + 12, len(data))
            length = struct.unpack(">I", data[position : position + 4])[0]
            chunk_type = data[position + 4 : position + 8]
            body_start = position + 8
            body_end = body_start + length
            crc_end = body_end + 4
            self.assertLessEqual(crc_end, len(data))
            stored_crc = struct.unpack(">I", data[body_end:crc_end])[0]
            self.assertEqual(
                stored_crc,
                zlib.crc32(chunk_type + data[body_start:body_end]) & 0xFFFFFFFF,
            )
            chunks.append((chunk_type, length))
            position = crc_end
        self.assertEqual(chunks[0], (b"IHDR", 13))
        self.assertEqual(chunks[1], (b"caBX", 29087))
        self.assertEqual(chunks[-1], (b"IEND", 0))
        self.assertEqual(position, len(data))
        self.assertEqual(struct.unpack(">II", data[16:24]), (1086, 1448))
        self.assertEqual(data[24:26], bytes((8, 2)))

    def test_slide_09_retains_exact_unvalidated_cabx_chunk(self) -> None:
        data = (
            RUNTIME
            / "layered_templates"
            / "09_Gift_GEOMETRY_NEUTRAL_AI_R1.png"
        ).read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        position = 8
        chunks: list[tuple[bytes, int]] = []
        while position < len(data):
            self.assertLessEqual(position + 12, len(data))
            length = struct.unpack(">I", data[position : position + 4])[0]
            chunk_type = data[position + 4 : position + 8]
            body_start = position + 8
            body_end = body_start + length
            crc_end = body_end + 4
            self.assertLessEqual(crc_end, len(data))
            stored_crc = struct.unpack(">I", data[body_end:crc_end])[0]
            self.assertEqual(
                stored_crc,
                zlib.crc32(chunk_type + data[body_start:body_end]) & 0xFFFFFFFF,
            )
            chunks.append((chunk_type, length))
            position = crc_end
        self.assertEqual(chunks[0], (b"IHDR", 13))
        self.assertEqual(chunks[1], (b"caBX", 29083))
        self.assertEqual(chunks[-1], (b"IEND", 0))
        self.assertEqual(position, len(data))
        self.assertEqual(struct.unpack(">II", data[16:24]), (1086, 1448))
        self.assertEqual(data[24:26], bytes((8, 2)))
        for marker in (b"OpenAI", b"trainedAlgorithmicMedia", b"c2pa.created"):
            self.assertIn(marker, data)

    def test_slide_10_retains_exact_unvalidated_cabx_and_source_crop(self) -> None:
        final_path = (
            RUNTIME
            / "layered_templates"
            / "10_Closing_GEOMETRY_NEUTRAL_AI_R1.png"
        )
        data = final_path.read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        position = 8
        chunks: list[tuple[bytes, int]] = []
        while position < len(data):
            self.assertLessEqual(position + 12, len(data))
            length = struct.unpack(">I", data[position : position + 4])[0]
            chunk_type = data[position + 4 : position + 8]
            body_start = position + 8
            body_end = body_start + length
            crc_end = body_end + 4
            self.assertLessEqual(crc_end, len(data))
            stored_crc = struct.unpack(">I", data[body_end:crc_end])[0]
            self.assertEqual(
                stored_crc,
                zlib.crc32(chunk_type + data[body_start:body_end]) & 0xFFFFFFFF,
            )
            chunks.append((chunk_type, length))
            position = crc_end
        self.assertEqual(chunks[0], (b"IHDR", 13))
        self.assertEqual(chunks[1], (b"caBX", 29083))
        self.assertEqual(chunks[-1], (b"IEND", 0))
        self.assertEqual(position, len(data))
        self.assertEqual(struct.unpack(">II", data[16:24]), (1086, 1448))
        self.assertEqual(data[24:26], bytes((8, 2)))
        for marker in (b"OpenAI", b"trainedAlgorithmicMedia", b"c2pa.created"):
            self.assertIn(marker, data)

    def test_any_certified_config_or_template_change_blocks(self) -> None:
        for slide_id in EXPECTED_CERTIFICATES:
            base = certified_effective(slide_id)
            changed_hash = dict(base)
            changed_hash[policy.RESOLVED_TEMPLATE_SHA256_KEY] = "0" * 64
            changed_config = copy.deepcopy(base)
            changed_config["_phase12_synthetic_change"] = True
            for candidate in (changed_hash, changed_config):
                with self.subTest(slide_id=slide_id):
                    with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                        policy.classify_slide_geometry_capability(candidate)
                    self.assertEqual(
                        caught.exception.code,
                        policy.ERROR_NEUTRAL_CERTIFICATE_INVALID,
                    )

    def test_nonvertical_variants_remain_unapproved(self) -> None:
        project = load_project()
        slides = project.get("slides")
        if type(slides) is not list:
            raise AssertionError("project slides must be a list")
        by_id = {
            item["id"]: item
            for item in slides
            if type(item) is dict and type(item.get("id")) is str
        }
        for slide_id in EXPECTED_CERTIFICATES:
            for format_key in ("square", "horizontal"):
                with self.subTest(slide_id=slide_id, format_key=format_key):
                    with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                        policy.effective_slide_for_format(
                            by_id[slide_id],
                            format_key,
                        )
                    self.assertEqual(
                        caught.exception.code,
                        policy.ERROR_FORMAT_VARIANT_MISSING,
                    )

    def test_renderer_entrypoints_have_no_sku_geometry_inputs(self) -> None:
        source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(PROJECT_GENERATOR_PATH))
        functions = {
            node.name: node
            for node in tree.body
            if isinstance(node, ast.FunctionDef)
        }
        expected_parameters = {
            "render_flat_slide": (
                "template",
                "lighting_template",
                "artwork",
                "accent_rgb",
                "slide",
                "visual_cfg",
                "composition",
            ),
            "render_support_hmos": ("template",),
        }
        forbidden = {
            "exact_geometry_plan",
            "height_cm",
            "physical_format_plan",
            "product",
            "selected_size",
            "selected_size_cm",
            "size_variants",
            "width_cm",
        }
        for name, parameters in expected_parameters.items():
            node = functions[name]
            self.assertEqual(
                tuple(argument.arg for argument in node.args.args),
                parameters,
            )
            names = {
                child.id
                for child in ast.walk(node)
                if isinstance(child, ast.Name)
            }
            attributes = {
                child.attr
                for child in ast.walk(node)
                if isinstance(child, ast.Attribute)
            }
            string_literals = {
                child.value
                for child in ast.walk(node)
                if isinstance(child, ast.Constant)
                and type(child.value) is str
            }
            self.assertTrue(forbidden.isdisjoint(names | attributes | string_literals))

    def test_slide_09_is_not_reported_as_a_physical_canvas_template(self) -> None:
        source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(PROJECT_GENERATOR_PATH))
        constants = {
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and type(node.value) is str
        }
        self.assertNotIn("01|09", constants)
        self.assertNotIn("09|01", constants)
        self.assertNotIn('{"01", "09"}', source)

    def test_slides_01_to_04_use_only_reviewed_vertical_neutral_contracts(self) -> None:
        project = load_project()
        by_id = {
            item["id"]: item
            for item in project["slides"]
            if type(item) is dict and item.get("id") in {"01", "02", "03", "04"}
        }
        self.assertEqual(set(by_id), {"01", "02", "03", "04"})
        for slide_id, slide in by_id.items():
            with self.subTest(slide_id=slide_id):
                self.assertEqual(slide["renderer"], "artwork_crops")
                self.assertEqual(slide["geometry_class"], "GEOMETRY_NEUTRAL")
                self.assertEqual(slide["template_scope"], "local")
                self.assertNotIn("lighting_template", slide)
                self.assertNotIn("format_variants", slide)
                for placement in slide["placements"]:
                    self.assertEqual(placement["mask"], "rounded_rect")
                    self.assertIs(placement["smart_crop"], True)
                    self.assertEqual(placement["source_crop"], [0, 0, 1, 1])
                    self.assertEqual(placement["bevel_strength"], 0)
                    for forbidden in (
                        "right_side_quad",
                        "top_side_quad",
                        "bottom_side_quad",
                        "mount_mode",
                        "side_source_fraction",
                        "contact_shadow_opacity",
                        "cast_shadow_opacity",
                    ):
                        self.assertNotIn(forbidden, placement)
        self.assertEqual(by_id["02"]["qa_expected_texts"], ["Атмосфера"])
        self.assertEqual(by_id["03"]["qa_expected_texts"], ["Интерьер"])
        self.assertEqual(by_id["04"]["qa_expected_texts"], ["Палитра"])
        active = json.dumps(
            {
                "slides": by_id,
                "mobile": {
                    slide_id: project["mobile_reflow_profiles"][slide_id]
                    for slide_id in by_id
                },
                "desktop": {
                    slide_id: project["desktop_semantic_profiles"][slide_id]
                    for slide_id in by_id
                },
            },
            ensure_ascii=False,
        )
        for removed in (
            "Спокойствие в каждой детали",
            "Искусство, создающее уют и атмосферу.",
            "Гармонично в любом интерьере",
            "Изысканный акцент для разных пространств.",
            "Палитра, созданная для уюта",
            "Легко сочетается с современными интерьерами.",
        ):
            self.assertNotIn(removed, active)

    def test_neutral_hero_retains_the_strict_feature_guard_at_render_wiring(self) -> None:
        project = load_project()
        slide = next(item for item in project["slides"] if item.get("id") == "01")
        self.assertEqual(len(slide["feature_overlays"]), 4)
        self.assertEqual(
            {item["verified_field"] for item in slide["feature_overlays"]},
            {
                "canvas_feature_verified",
                "stretch_feature_verified",
                "print_feature_verified",
                "mounting_feature_verified",
            },
        )
        source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig")
        branch = source.split(
            'elif effective_slide["renderer"] in {"artwork_quads", "artwork_crops"}:',
            1,
        )[1].split('elif effective_slide["renderer"] == "support_hmos":', 1)[0]
        self.assertIn('if effective_slide.get("feature_overlays"):', branch)
        self.assertIn("apply_hero_feature_overlays", branch)

    def test_slide_09_active_config_contains_only_the_neutral_gift_title(self) -> None:
        project = load_project()
        active = json.dumps(
            {
                "slide": next(
                    item
                    for item in project["slides"]
                    if type(item) is dict and item.get("id") == "09"
                ),
                "mobile": project["mobile_reflow_profiles"]["09"],
                "desktop": project["desktop_semantic_profiles"]["09"],
            },
            ensure_ascii=False,
        )
        self.assertIn("Подарок", active)
        for removed in (
            "Подарок, наполненный красотой",
            "День рождения",
            "8 Марта",
            "Новоселье",
            "День матери",
        ):
            self.assertNotIn(removed, active)

    def test_slide_10_active_config_contains_only_the_brand_headline(self) -> None:
        project = load_project()
        active = json.dumps(
            {
                "slide": next(
                    item
                    for item in project["slides"]
                    if type(item) is dict and item.get("id") == "10"
                ),
                "mobile": project["mobile_reflow_profiles"]["10"],
                "desktop": project["desktop_semantic_profiles"]["10"],
            },
            ensure_ascii=False,
        )
        self.assertIn("HOLSTORY", active)
        self.assertNotIn("Дом, наполненный гармонией", active)
        self.assertNotIn("Элегантный акцент для современного интерьера", active)

    def test_certification_does_not_unlock_the_remaining_project(self) -> None:
        project = load_project()
        results = policy.audit_project_slides(project, format_key="vertical")
        by_id = {result.slide_id: result for result in results}
        self.assertTrue(any(result.status == "BLOCKED" for result in results))
        self.assertEqual(by_id["06"].status, "BLOCKED")
        self.assertEqual(
            by_id["06"].blocker_code,
            policy.ERROR_EXACT_HANDOFF_INVALID,
        )
        for slide_id in {"01", "02", "03", "04", "07"}:
            self.assertEqual(by_id[slide_id].status, "BLOCKED")


if __name__ == "__main__":
    unittest.main()
