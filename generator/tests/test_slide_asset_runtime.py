from __future__ import annotations

import ast
import copy
from hashlib import sha256
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
sys.path.insert(0, str(RUNTIME))

import slide_asset_runtime as assets  # noqa: E402
import slide_geometry_policy  # noqa: E402
import runtime_config  # noqa: E402


PROJECT_GENERATOR = RUNTIME / "project_generator.py"


def load_point_of_use_binder(root: Path):
    source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
    names = {
        "apply_format_variant",
        "_bind_effective_slide_assets_for_point_of_use",
    }
    nodes = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    if {node.name for node in nodes} != names:
        raise AssertionError("point-of-use binder source is incomplete")
    namespace = {
        "Path": Path,
        "ROOT": root,
        "copy": copy,
        "runtime_config": runtime_config,
        "slide_asset_runtime": assets,
        "slide_geometry_policy": slide_geometry_policy,
    }
    module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["_bind_effective_slide_assets_for_point_of_use"]


def load_cached_decoder(decoder):
    source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == "load_rgb_cached"
    )
    namespace = {
        "_IMAGE_CACHE": {},
        "hero": types.SimpleNamespace(load_rgb_bytes=decoder),
        "np": types.SimpleNamespace(ndarray=object),
        "runtime_config": types.SimpleNamespace(
            ConfigurationError=runtime_config.ConfigurationError,
            enforce_stabilization_execution_lock=lambda **_kwargs: None,
        ),
        "slide_asset_runtime": assets,
    }
    module = ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[]))
    exec(compile(module, str(PROJECT_GENERATOR), "exec"), namespace)
    return namespace["load_rgb_cached"], namespace["_IMAGE_CACHE"]


class AlwaysEqual:
    def __eq__(self, _other: object) -> bool:
        return True


class SlideAssetRuntimeTests(unittest.TestCase):
    def make_asset(self, root: Path, content: bytes = b"SYNTHETIC-PNG-BYTES") -> Path:
        path = root / "template.png"
        path.write_bytes(content)
        return path

    def test_pin_and_point_of_use_return_exact_hidden_bytes(self) -> None:
        sentinel = b"SYNTHETIC-POINT-OF-USE-BYTES"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root, sentinel)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
            )
            payload = assets.read_verified_slide_asset_bytes(handle)
        self.assertEqual(handle.sha256, sha256(sentinel).hexdigest())
        self.assertEqual(payload.content, sentinel)
        self.assertTrue(payload.point_of_use_bytes_verified)
        self.assertFalse(payload.render_execution_allowed)
        self.assertFalse(payload.release_execution_allowed)
        self.assertIs(copy.deepcopy(handle), handle)
        self.assertIs(copy.deepcopy(payload), payload)

    def test_expected_digest_is_required_before_any_path_access(self) -> None:
        missing = Path("SYNTHETIC-NONEXISTENT-ASSET-ROOT")
        with self.assertRaises(assets.SlideAssetError) as caught:
            assets.bind_expected_slide_asset(
                base=missing,
                relative_path="template.png",
                role="template",
                expected_sha256=None,
            )
        self.assertEqual(caught.exception.code, assets.ASSET_EXPECTED_DIGEST_INVALID)
        self.assertNotIn("SYNTHETIC", str(caught.exception))

    def test_expected_digest_matches_and_changed_bytes_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            path = self.make_asset(root, b"VERSION-ONE")
            expected = sha256(b"VERSION-ONE").hexdigest()
            handle = assets.bind_expected_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
                expected_sha256=expected,
            )
            path.write_bytes(b"VERSION-TWO")
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.read_verified_slide_asset_bytes(handle)
        self.assertEqual(caught.exception.code, assets.ASSET_BYTES_CHANGED)

    def test_changed_before_binding_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root, b"CURRENT")
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.bind_expected_slide_asset(
                    base=root,
                    relative_path="template.png",
                    role="template",
                    expected_sha256=sha256(b"OLD").hexdigest(),
                )
        self.assertEqual(caught.exception.code, assets.ASSET_BYTES_CHANGED)

    def test_deleted_asset_is_rejected_at_point_of_use(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            path = self.make_asset(root)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
            )
            path.unlink()
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.read_verified_slide_asset_bytes(handle)
        self.assertEqual(caught.exception.code, assets.ASSET_BYTES_CHANGED)

    def test_path_format_role_and_base_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root)
            cases = (
                ({"base": root, "relative_path": "../template.png", "role": "template"}, assets.ASSET_PATH_INVALID),
                ({"base": root, "relative_path": str((root / "template.png").resolve()), "role": "template"}, assets.ASSET_PATH_INVALID),
                ({"base": root, "relative_path": " template.png", "role": "template"}, assets.ASSET_PATH_INVALID),
                ({"base": root, "relative_path": "CON.png", "role": "template"}, assets.ASSET_PATH_INVALID),
                ({"base": root, "relative_path": "folder./template.png", "role": "template"}, assets.ASSET_PATH_INVALID),
                ({"base": root, "relative_path": "template.jpg", "role": "template"}, assets.ASSET_FORMAT_UNSUPPORTED),
                ({"base": root, "relative_path": "template.png", "role": "other"}, assets.ASSET_INPUT_INVALID),
                ({"base": str(root), "relative_path": "template.png", "role": "template"}, assets.ASSET_BASE_INVALID),
            )
            for arguments, code in cases:
                with self.subTest(code=code):
                    with self.assertRaises(assets.SlideAssetError) as caught:
                        assets.pin_slide_asset(**arguments)
                    self.assertEqual(caught.exception.code, code)

    def test_empty_and_oversize_assets_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            path = self.make_asset(root, b"")
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.pin_slide_asset(
                    base=root,
                    relative_path="template.png",
                    role="template",
                )
            self.assertEqual(caught.exception.code, assets.ASSET_PATH_UNSAFE)
            path.write_bytes(b"1234")
            original = assets.MAX_ASSET_BYTES
            try:
                assets.MAX_ASSET_BYTES = 3
                with self.assertRaises(assets.SlideAssetError) as caught:
                    assets.pin_slide_asset(
                        base=root,
                        relative_path="template.png",
                        role="template",
                    )
                self.assertEqual(caught.exception.code, assets.ASSET_PATH_UNSAFE)
            finally:
                assets.MAX_ASSET_BYTES = original

    def test_symlink_asset_is_rejected_when_supported(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            target = root / "target.png"
            target.write_bytes(b"TARGET")
            link = root / "template.png"
            try:
                os.symlink(target, link)
            except OSError:
                synthetic_status = type(
                    "SyntheticReparseStatus",
                    (),
                    {"st_mode": 0, "st_file_attributes": 0x400},
                )()
                self.assertTrue(
                    assets._is_reparse_point(link, synthetic_status)
                )
                return
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.pin_slide_asset(
                    base=root,
                    relative_path="template.png",
                    role="template",
                )
            self.assertEqual(caught.exception.code, assets.ASSET_PATH_UNSAFE)

    def test_safe_repr_and_summary_hide_path_digest_and_content(self) -> None:
        sentinel = b"SYNTHETIC-SECRET-LIKE-PAYLOAD"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            path = self.make_asset(root, sentinel)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="lighting_template",
            )
            payload = assets.read_verified_slide_asset_bytes(handle)
            summary = assets.safe_slide_asset_summary(handle)
            visible = repr(handle) + repr(payload) + repr(summary)
            self.assertNotIn(str(root), visible)
            self.assertNotIn(path.name, visible)
            self.assertNotIn(handle.sha256, visible)
            self.assertNotIn(sentinel.decode("ascii"), visible)
            self.assertNotIn("content", summary)
            self.assertNotIn("sha256", summary)

    def test_forged_handle_storage_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
            )
            object.__setattr__(handle, "sha256", AlwaysEqual())
            with self.assertRaises(assets.SlideAssetError) as caught:
                assets.validate_slide_asset_handle(handle)
        self.assertEqual(caught.exception.code, assets.ASSET_INTERNAL_INVARIANT)

    def test_constructor_and_mutation_are_blocked(self) -> None:
        with self.assertRaises(TypeError):
            assets.VerifiedSlideAssetHandle()
        with self.assertRaises(TypeError):
            assets.VerifiedSlideAssetPayload()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
            )
            with self.assertRaises(AttributeError):
                handle.role = "lighting_template"

    def test_generator_binder_requires_preflight_hash_and_returns_handles(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            content = b"SYNTHETIC-TEMPLATE"
            self.make_asset(root, content)
            binder = load_point_of_use_binder(root)
            slide = {
                "id": "05",
                "name": "SYNTHETIC",
                "enabled": True,
                "renderer": "static",
                "template": "template.png",
                "template_scope": "local",
                "_format_key": "vertical",
                slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY: sha256(
                    content
                ).hexdigest(),
            }
            effective, selection, template, lighting = binder(
                slide,
                format_profile={
                    "key": "vertical",
                    "source": "accepted_matrix_binding",
                },
                references=root,
            )
            self.assertEqual(effective["id"], "05")
            self.assertEqual(selection["status"], "PREVALIDATED_EFFECTIVE_SCENE")
            self.assertEqual(template.sha256, sha256(content).hexdigest())
            self.assertIsNone(lighting)

            missing = dict(slide)
            missing.pop(slide_geometry_policy.RESOLVED_TEMPLATE_SHA256_KEY)
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                binder(
                    missing,
                    format_profile={"key": "vertical"},
                    references=root,
                )
            self.assertEqual(
                str(caught.exception),
                "slide asset failed point-of-use byte verification",
            )

    def test_generator_binder_blocks_artwork_selected_template_variants(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            binder = load_point_of_use_binder(root)
            slide = {
                "id": "05",
                "name": "SYNTHETIC",
                "enabled": True,
                "renderer": "static",
                "template": "missing.png",
                "template_variants": [{"template": "other.png"}],
            }
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                binder(
                    slide,
                    format_profile={"key": "vertical"},
                    references=root,
                )
            self.assertEqual(
                str(caught.exception),
                "artwork-selected template variants are blocked by asset preflight",
            )

    def test_decoder_failure_is_value_free_and_does_not_populate_cache(self) -> None:
        sentinel = "SYNTHETIC-DECODER-SENTINEL"

        def fail_decoder(_content: bytes) -> object:
            raise RuntimeError(sentinel)

        decoder, cache = load_cached_decoder(fail_decoder)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.make_asset(root)
            handle = assets.pin_slide_asset(
                base=root,
                relative_path="template.png",
                role="template",
            )
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                decoder(handle)
        self.assertEqual(
            str(caught.exception),
            "verified slide asset could not be decoded",
        )
        self.assertNotIn(sentinel, str(caught.exception))
        self.assertEqual(cache, {})


if __name__ == "__main__":
    unittest.main()
