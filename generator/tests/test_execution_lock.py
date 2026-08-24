from __future__ import annotations

import ast
import types
import unittest
from pathlib import Path


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT = RUNTIME / "project_generator.py"
HERO = RUNTIME / "hero.py"
RASTER_GEOMETRY = RUNTIME / "raster_geometry.py"
SLIDE_GEOMETRY_POLICY = RUNTIME / "slide_geometry_policy.py"
SOURCE_GEOMETRY_AUTHORITY = RUNTIME / "source_geometry_authority.py"
SOURCE_LOCATOR_RUNTIME = RUNTIME / "source_locator_runtime.py"
SLIDE_ASSET_RUNTIME = RUNTIME / "slide_asset_runtime.py"
TOOLS = RUNTIME / "tools"


def function_source(path: Path, name: str) -> str:
    source = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(source, filename=str(path))
    node = next(
        item
        for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == name
    )
    segment = ast.get_source_segment(source, node)
    if segment is None:
        raise AssertionError(f"source segment unavailable for {name}")
    return segment


class ExecutionLockTests(unittest.TestCase):
    def test_project_lock_precedes_config_selection(self) -> None:
        source = function_source(PROJECT, "main")
        lock = source.index("enforce_stabilization_execution_lock")
        source_stage = source.index("prepare_batch_source_stage")
        config = source.index("resolve_bundle")
        self.assertLess(lock, config)
        self.assertLess(lock, source_stage)

    def test_source_stage_entry_is_validation_only_and_rejects_fast_workers(self) -> None:
        source = function_source(PROJECT, "_validate_source_stage_request")
        node = ast.parse(source).body[0]
        namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                one_local_preview_source_stage_active=lambda *_args: False,
                controlled_stage_1_source_stage_active=lambda *_args: False,
                controlled_stage_5_source_stage_active=lambda *_args: False,
                controlled_stage_15_source_stage_active=lambda *_args: False,
                local_release_candidate_15_source_stage_active=lambda *_args: False,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])),
                str(PROJECT),
                "exec",
            ),
            namespace,
        )
        validate = namespace["_validate_source_stage_request"]

        def request(**changes: object) -> types.SimpleNamespace:
            values = {
                "source_stage_index": object(),
                "validate_config_only": True,
                "fast_bulk": False,
                "fast_force": False,
                "workers": 0,
                "mode": "preview",
                "preflight_only": False,
                "ocr": False,
                "approve_baseline": False,
                "debug": False,
                "brand_verified": False,
                "slides": "",
                "artworks": "",
                "limit": 0,
                "product_data": None,
                "visual_config": None,
                "project_config": None,
                "project_overlay": None,
                "runtime_root": None,
            }
            values.update(changes)
            return types.SimpleNamespace(**values)

        self.assertEqual(validate(request()), "validation")
        self.assertIsNone(validate(request(source_stage_index=None)))
        for changes in (
            {"validate_config_only": False},
            {"fast_bulk": True},
            {"fast_force": True},
            {"workers": 1},
            {"mode": "release"},
            {"preflight_only": True},
            {"product_data": object()},
            {"visual_config": object()},
            {"project_config": object()},
            {"project_overlay": object()},
            {"runtime_root": object()},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate(request(**changes))

        one_shot_namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                ONE_LOCAL_PREVIEW_OUTPUT_IDS=(
                    "01",
                    "02",
                    "03",
                    "04",
                    "05",
                    "06-28x35",
                    "07",
                    "08",
                    "09",
                    "10",
                    "11",
                ),
                CONTROLLED_STAGE_1_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_ARTWORK_IDS=(),
                CONTROLLED_STAGE_15_OUTPUT_IDS=(),
                CONTROLLED_STAGE_15_ARTWORK_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS=(),
                one_local_preview_source_stage_active=lambda *_args: True,
                controlled_stage_1_source_stage_active=lambda *_args: False,
                controlled_stage_5_source_stage_active=lambda *_args: False,
                controlled_stage_15_source_stage_active=lambda *_args: False,
                local_release_candidate_15_source_stage_active=lambda *_args: False,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            one_shot_namespace,
        )
        validate_one_shot = one_shot_namespace[
            "_validate_source_stage_request"
        ]
        one_shot = request(
            validate_config_only=False,
            product_data=object(),
            project_overlay=object(),
            runtime_root=object(),
            artworks="1042",
            slides="01,02,03,04,05,06-28x35,07,08,09,10,11",
        )
        self.assertEqual(validate_one_shot(one_shot), "one-local-preview")
        with self.assertRaises(ValueError):
            validate_one_shot(
                request(
                    validate_config_only=False,
                    product_data=object(),
                    project_overlay=object(),
                    runtime_root=object(),
                    artworks="1042",
                    slides="01,02",
                )
            )

        controlled_output_ids = (
            "01",
            "02",
            "03",
            "04",
            "05",
            "06-28x35",
            "06-35x44",
            "06-44x55",
            "06-55x70",
            "06-80x100",
            "06-100x120",
            "07",
            "08",
            "09",
            "10",
            "11",
        )
        controlled_namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                ONE_LOCAL_PREVIEW_OUTPUT_IDS=(),
                CONTROLLED_STAGE_1_OUTPUT_IDS=controlled_output_ids,
                CONTROLLED_STAGE_5_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_ARTWORK_IDS=(),
                CONTROLLED_STAGE_15_OUTPUT_IDS=(),
                CONTROLLED_STAGE_15_ARTWORK_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS=(),
                one_local_preview_source_stage_active=lambda *_args: False,
                controlled_stage_1_source_stage_active=lambda *_args: True,
                controlled_stage_5_source_stage_active=lambda *_args: False,
                controlled_stage_15_source_stage_active=lambda *_args: False,
                local_release_candidate_15_source_stage_active=lambda *_args: False,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            controlled_namespace,
        )
        validate_controlled = controlled_namespace[
            "_validate_source_stage_request"
        ]
        controlled = request(
            validate_config_only=False,
            product_data=object(),
            project_overlay=object(),
            runtime_root=object(),
            artworks="1042",
            slides=",".join(controlled_output_ids),
        )
        self.assertEqual(validate_controlled(controlled), "controlled-stage-1")
        with self.assertRaises(ValueError):
            validate_controlled(
                request(
                    validate_config_only=False,
                    product_data=object(),
                    project_overlay=object(),
                    runtime_root=object(),
                    artworks="1042",
                    slides="01,02",
                )
            )

        stage_5_namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                ONE_LOCAL_PREVIEW_OUTPUT_IDS=(),
                CONTROLLED_STAGE_1_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_OUTPUT_IDS=controlled_output_ids,
                CONTROLLED_STAGE_5_ARTWORK_IDS=(
                    "1048", "1042", "1047", "1050", "1043"
                ),
                CONTROLLED_STAGE_15_OUTPUT_IDS=(),
                CONTROLLED_STAGE_15_ARTWORK_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS=(),
                one_local_preview_source_stage_active=lambda *_args: False,
                controlled_stage_1_source_stage_active=lambda *_args: False,
                controlled_stage_5_source_stage_active=lambda *_args: True,
                controlled_stage_15_source_stage_active=lambda *_args: False,
                local_release_candidate_15_source_stage_active=lambda *_args: False,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            stage_5_namespace,
        )
        validate_stage_5 = stage_5_namespace["_validate_source_stage_request"]
        stage_5 = request(
            validate_config_only=False,
            product_data=object(),
            project_overlay=object(),
            runtime_root=object(),
            artworks="1048,1042,1047,1050,1043",
            slides=",".join(controlled_output_ids),
        )
        self.assertEqual(validate_stage_5(stage_5), "controlled-stage-5")
        with self.assertRaises(ValueError):
            validate_stage_5(
                request(
                    validate_config_only=False,
                    product_data=object(),
                    project_overlay=object(),
                    runtime_root=object(),
                    artworks="1042,1048,1047,1050,1043",
                    slides=",".join(controlled_output_ids),
                )
            )

        stage_15_artwork_ids = (
            "518", "510", "525", "512", "966", "1101", "2008", "1136",
            "396", "598", "1048", "1042", "1047", "1050", "1043",
        )
        stage_15_namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                ONE_LOCAL_PREVIEW_OUTPUT_IDS=(),
                CONTROLLED_STAGE_1_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_ARTWORK_IDS=(),
                CONTROLLED_STAGE_15_OUTPUT_IDS=controlled_output_ids,
                CONTROLLED_STAGE_15_ARTWORK_IDS=stage_15_artwork_ids,
                LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS=(),
                one_local_preview_source_stage_active=lambda *_args: False,
                controlled_stage_1_source_stage_active=lambda *_args: False,
                controlled_stage_5_source_stage_active=lambda *_args: False,
                controlled_stage_15_source_stage_active=lambda *_args: True,
                local_release_candidate_15_source_stage_active=lambda *_args: False,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            stage_15_namespace,
        )
        validate_stage_15 = stage_15_namespace["_validate_source_stage_request"]
        stage_15 = request(
            validate_config_only=False,
            product_data=object(),
            project_overlay=object(),
            runtime_root=object(),
            artworks=",".join(stage_15_artwork_ids),
            slides=",".join(controlled_output_ids),
        )
        self.assertEqual(validate_stage_15(stage_15), "controlled-stage-15")
        with self.assertRaises(ValueError):
            validate_stage_15(
                request(
                    validate_config_only=False,
                    product_data=object(),
                    project_overlay=object(),
                    runtime_root=object(),
                    artworks=",".join(reversed(stage_15_artwork_ids)),
                    slides=",".join(controlled_output_ids),
                )
            )

        release_candidate_namespace = {
            "argparse": types.SimpleNamespace(Namespace=object),
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=ValueError,
                ONE_LOCAL_PREVIEW_OUTPUT_IDS=(),
                CONTROLLED_STAGE_1_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_OUTPUT_IDS=(),
                CONTROLLED_STAGE_5_ARTWORK_IDS=(),
                CONTROLLED_STAGE_15_OUTPUT_IDS=(),
                CONTROLLED_STAGE_15_ARTWORK_IDS=(),
                LOCAL_RELEASE_CANDIDATE_15_OUTPUT_IDS=controlled_output_ids,
                LOCAL_RELEASE_CANDIDATE_15_ARTWORK_IDS=stage_15_artwork_ids,
                one_local_preview_source_stage_active=lambda *_args: False,
                controlled_stage_1_source_stage_active=lambda *_args: False,
                controlled_stage_5_source_stage_active=lambda *_args: False,
                controlled_stage_15_source_stage_active=lambda *_args: False,
                local_release_candidate_15_source_stage_active=lambda *_args: True,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            release_candidate_namespace,
        )
        validate_release_candidate = release_candidate_namespace[
            "_validate_source_stage_request"
        ]
        release_candidate = request(
            validate_config_only=False,
            product_data=object(),
            project_overlay=object(),
            runtime_root=object(),
            artworks=",".join(stage_15_artwork_ids),
            slides=",".join(controlled_output_ids),
        )
        self.assertEqual(
            validate_release_candidate(release_candidate),
            "local-release-candidate-15",
        )

        project_source = PROJECT.read_text(encoding="utf-8-sig")
        self.assertIn("import batch_source_stage_preflight", project_source)
        self.assertIn("import generator_source_integration", project_source)
        self.assertIn('"--source-stage-index"', project_source)

    def test_process_source_integration_is_closed_and_precedes_execution(self) -> None:
        helper_source = function_source(
            PROJECT,
            "_validate_runtime_generator_source_integration",
        )
        helper_node = ast.parse(helper_source).body[0]

        class IntegrationError(ValueError):
            pass

        entries = tuple(
            types.SimpleNamespace(output_id=f"OUT-{index:02d}")
            for index in range(16)
        )
        valid_plan = types.SimpleNamespace(
            entries=entries,
            source_mapping_complete=True,
            geometry_policy_fingerprints_transport_bound=True,
            geometry_policy_validation_required=True,
            point_of_use_reader_prepared=True,
            process_artwork_boundary_connected=False,
            ordinary_entry_source_selection_connected=False,
            point_of_use_reverification_required=True,
            decode_execution_allowed=False,
            render_execution_allowed=False,
            preview_execution_allowed=False,
            wb_action_allowed=False,
            release_execution_allowed=False,
            push_allowed=False,
        )
        integration = types.SimpleNamespace(
            GeneratorSourceIntegrationPlan=object,
            validate_generator_source_integration=lambda value, **_kwargs: value,
        )
        namespace = {
            "generator_source_integration": integration,
            "data_authority": types.SimpleNamespace(PhysicalFormatPlan=object),
            "size_slide_geometry": types.SimpleNamespace(
                SizeSlideGeometrySet=object,
                ExpandedSizeSlideBinding=object,
            ),
            "runtime_config": types.SimpleNamespace(
                ConfigurationError=IntegrationError,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(
                    ast.Module(body=[helper_node], type_ignores=[])
                ),
                str(PROJECT),
                "exec",
            ),
            namespace,
        )
        validate = namespace["_validate_runtime_generator_source_integration"]
        fingerprints = {
            entry.output_id: f"{index:064x}"
            for index, entry in enumerate(entries, start=1)
        }
        self.assertIs(
            validate(
                valid_plan,
                logical_project={},
                runtime_format_plan=object(),
                geometry_set=object(),
                expanded_bindings=(),
                expected_policy_fingerprints=fingerprints,
            ),
            valid_plan,
        )
        with self.assertRaisesRegex(
            IntegrationError,
            "generator source integration failed process boundary validation",
        ):
            validate(
                None,
                logical_project={},
                runtime_format_plan=object(),
                geometry_set=object(),
                expanded_bindings=(),
                expected_policy_fingerprints=fingerprints,
            )
        valid_plan.render_execution_allowed = True
        with self.assertRaisesRegex(
            IntegrationError,
            "generator source integration failed process boundary validation",
        ):
            validate(
                valid_plan,
                logical_project={},
                runtime_format_plan=object(),
                geometry_set=object(),
                expanded_bindings=(),
                expected_policy_fingerprints=fingerprints,
            )
        valid_plan.render_execution_allowed = False
        integration.validate_generator_source_integration = (
            lambda _value, **_kwargs: (_ for _ in ()).throw(
                RuntimeError("private locator must not escape")
            )
        )
        with self.assertRaises(IntegrationError) as captured:
            validate(
                valid_plan,
                logical_project={},
                runtime_format_plan=object(),
                geometry_set=object(),
                expanded_bindings=(),
                expected_policy_fingerprints=fingerprints,
            )
        self.assertEqual(
            str(captured.exception),
            "generator source integration failed process boundary validation",
        )
        self.assertNotIn("private locator", str(captured.exception))

        process = function_source(PROJECT, "process_artwork")
        source_validation = process.index(
            "_validate_runtime_generator_source_integration"
        )
        validation_lock = process.index("validate_config_only=True")
        validation_return = process.index("return 0", validation_lock)
        lock = process.index("validate_config_only=False")
        image_read = process.index("hero.load_rgb")
        payload_read = process.index("read_verified_shared_artwork_payload")
        payload_decode = process.index("hero.load_rgb_bytes")
        output_creation = process.index("art_output.mkdir")
        self.assertLess(source_validation, validation_lock)
        self.assertLess(validation_lock, validation_return)
        self.assertLess(validation_return, lock)
        self.assertLess(lock, payload_read)
        self.assertLess(payload_read, payload_decode)
        self.assertLess(lock, image_read)
        self.assertLess(lock, output_creation)
        self.assertNotIn("read_verified_shared_artwork_payload", helper_source)
        self.assertNotIn(".open(", helper_source)
        self.assertNotIn("mkdir(", helper_source)

    def test_artwork_1042_stage_reaches_only_process_no_render_branch(self) -> None:
        source = function_source(
            PROJECT,
            "_validate_artwork_1042_source_stage_at_process_boundary",
        )
        node = ast.parse(source).body[0]
        entries = tuple(
            types.SimpleNamespace(output_id=f"OUT-{index:02d}")
            for index in range(16)
        )
        policy = {entry.output_id: f"{index:064x}" for index, entry in enumerate(entries)}
        physical = types.SimpleNamespace(artwork_id="1042")
        exact_geometry = object()
        expanded_bindings = (object(),)
        prepared = types.SimpleNamespace(
            physical_format_plan=physical,
            geometry_set=object(),
            expanded_bindings=expanded_bindings,
            source_handoff=object(),
        )
        integration_plan = object()
        process_calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

        def process_probe(*args: object, **kwargs: object) -> int:
            process_calls.append((args, kwargs))
            return 0

        namespace = {
            "Path": Path,
            "RUNTIME_ROOT": RUNTIME / ".runtime",
            "SOURCE_STAGE_PROCESS_VALIDATION_ARTWORK_ID": "1042",
            "batch_source_stage_preflight": types.SimpleNamespace(
                prepared_routing_for_artwork=lambda *_args, **_kwargs: prepared,
                validated_product_for_artwork=lambda *_args, **_kwargs: {
                    "size_variants": []
                },
            ),
            "registry_records": lambda *_args, **_kwargs: {},
            "load_marketplace_copy_approval": lambda *_args, **_kwargs: {},
            "load_size_slide_seller_article_approval": (
                lambda *_args, **_kwargs: {}
            ),
            "product_for_artwork": (
                lambda _catalog, _artwork, _registry, _approval, _size_approval: {
                    "size_variants": []
                }
            ),
            "validate_applied_marketplace_copy": lambda _product: None,
            "data_authority": types.SimpleNamespace(
                validate_physical_format_plan=lambda value: value,
            ),
            "geometry_authority": types.SimpleNamespace(
                EXPECTED_GEOMETRY_PROVENANCE={},
                plan_exact_geometry=lambda *_args, **_kwargs: exact_geometry,
            ),
            "_prevalidate_slide_geometry_contract": (
                lambda *_args, **_kwargs: ({"06": "f" * 64}, {})
            ),
            "expand_project_for_product": lambda *_args, **_kwargs: {},
            "_prevalidate_expanded_size_slide_geometry": (
                lambda *_args, **_kwargs: (policy, expanded_bindings)
            ),
            "slide_geometry_policy": types.SimpleNamespace(
                EXACT_SIZE_SLIDE_ID="06",
            ),
            "generator_source_integration": types.SimpleNamespace(
                bind_generator_source_integration=(
                    lambda *_args, **_kwargs: integration_plan
                ),
                safe_generator_source_summary=lambda _value: {
                    "output_count": 16,
                    "source_mapping_complete": True,
                    "process_artwork_boundary_connected": False,
                    "ordinary_entry_source_selection_connected": False,
                    "decode_execution_allowed": False,
                    "render_execution_allowed": False,
                    "preview_execution_allowed": False,
                    "wb_action_allowed": False,
                    "release_execution_allowed": False,
                    "push_allowed": False,
                },
            ),
            "process_artwork": process_probe,
            "runtime_config": types.SimpleNamespace(ConfigurationError=ValueError),
        }
        exec(
            compile(
                ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])),
                str(PROJECT),
                "exec",
            ),
            namespace,
        )
        namespace["_validate_artwork_1042_source_stage_at_process_boundary"](
            stage_plan=object(),
            stage_index=Path("stage15.local.json"),
            project={},
            visual_cfg={},
            references=Path("references"),
            repository=Path("repository"),
        )
        self.assertEqual(len(process_calls), 1)
        args, kwargs = process_calls[0]
        self.assertEqual(args[0], Path("1042.png"))
        self.assertIs(kwargs["source_integration_plan"], integration_plan)
        self.assertEqual(kwargs["source_integration_logical_project"], {})
        self.assertIs(kwargs["source_integration_validation_only"], True)
        self.assertNotIn("read_verified_shared_artwork_payload", source)

    def test_source_stage_requires_exact_tracked_base_bundle(self) -> None:
        source = function_source(PROJECT, "_validate_source_stage_bundle")
        node = ast.parse(source).body[0]
        namespace = {
            "ROOT": RUNTIME,
            "runtime_config": types.SimpleNamespace(
                ConfigBundle=object,
                ConfigurationError=ValueError,
            ),
        }
        exec(
            compile(
                ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])),
                str(PROJECT),
                "exec",
            ),
            namespace,
        )
        validate = namespace["_validate_source_stage_bundle"]

        def bundle(**changes: object) -> types.SimpleNamespace:
            values = {
                "visual": types.SimpleNamespace(
                    path=(RUNTIME / "config.base.json").resolve(),
                ),
                "project": types.SimpleNamespace(
                    path=(RUNTIME / "project.base.json").resolve(),
                ),
                "project_overlay": types.SimpleNamespace(path=None),
                "product_data": types.SimpleNamespace(
                    path=RUNTIME / "product_data.local.json",
                    source="default",
                ),
                "runtime_root": (RUNTIME / ".runtime").resolve(),
            }
            values.update(changes)
            return types.SimpleNamespace(**values)

        self.assertIsNone(validate(bundle()))
        for changes in (
            {
                "visual": types.SimpleNamespace(
                    path=(RUNTIME / "other.json").resolve(),
                )
            },
            {"project_overlay": types.SimpleNamespace(path=object())},
            {
                "product_data": types.SimpleNamespace(
                    path=object(),
                    source="environment",
                )
            },
            {"runtime_root": RUNTIME.resolve()},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate(bundle(**changes))

    def test_standalone_hero_lock_precedes_runtime_or_config_selection(self) -> None:
        source = function_source(HERO, "main")
        lock = source.index("enforce_stabilization_execution_lock")
        runtime = source.index("select_runtime_root")
        config = source.index("load_config")
        self.assertLess(lock, runtime)
        self.assertLess(lock, config)

    def test_fast_worker_receives_selected_runtime_root(self) -> None:
        initializer = function_source(PROJECT, "_init_fast_worker")
        main = function_source(PROJECT, "main")
        self.assertIn('RUNTIME_ROOT = Path(context["runtime_root"]).resolve()', initializer)
        self.assertIn('"runtime_root": str(RUNTIME_ROOT)', main)

    def test_product_loader_invokes_authority_schema(self) -> None:
        source = function_source(PROJECT, "load_product_catalog")
        self.assertIn("data_authority.validate_product_catalog", source)
        self.assertIn("object_pairs_hook=data_authority.unique_json_object", source)
        self.assertIn("ConfigurationError", source)

    def test_bound_product_plan_precedes_first_output_directory_creation(self) -> None:
        source = function_source(PROJECT, "main")
        catalog = source.index("product_catalog =")
        registry = source.index("registry = registry_records")
        bound_product = source.index("product = product_for_artwork(")
        planning = source.index("physical_format_plans")
        geometry_planning = source.index("geometry_plans")
        exact_geometry = source.index("geometry_authority.plan_exact_geometry")
        slide_policy = source.index("_prevalidate_slide_geometry_contract")
        output_creation = source.index("output_root.mkdir")
        self.assertLess(catalog, output_creation)
        self.assertLess(registry, output_creation)
        self.assertLess(bound_product, output_creation)
        self.assertLess(planning, output_creation)
        self.assertLess(geometry_planning, output_creation)
        self.assertLess(exact_geometry, output_creation)
        self.assertLess(slide_policy, output_creation)

    def test_prevalidated_product_and_plan_reach_every_render_path(self) -> None:
        main = function_source(PROJECT, "main")
        worker = function_source(PROJECT, "_fast_render_worker")
        self.assertIn("prevalidated_products_by_artwork", main)
        self.assertIn("prevalidated_projects_by_artwork", main)
        self.assertEqual(main.count("product = product_for_artwork("), 1)
        self.assertIn('"product": copy.deepcopy(product)', main)
        self.assertIn('"physical_format_plan": physical_format_plans[art_path.stem]', main)
        self.assertIn('"exact_geometry_plan": geometry_plans[art_path.stem]', main)
        self.assertNotIn('"product_catalog": product_catalog', main)
        self.assertNotIn('"registry": registry', main)
        self.assertIn('job["product"]', worker)
        self.assertIn('job["physical_format_plan"]', worker)
        self.assertIn('job["exact_geometry_plan"]', worker)

    def test_point_of_use_asset_gate_precedes_image_and_output_io(self) -> None:
        process = function_source(PROJECT, "process_artwork")
        lock = process.index("enforce_stabilization_execution_lock")
        binding = process.index("_bind_effective_slide_assets_for_point_of_use")
        shared_policy = process.index("_validate_runtime_shared_slide_handoff")
        image_read = process.index("hero.load_rgb")
        output_creation = process.index("art_output.mkdir")
        self.assertLess(lock, binding)
        self.assertLess(binding, shared_policy)
        self.assertLess(shared_policy, image_read)
        self.assertLess(shared_policy, output_creation)
        self.assertLess(binding, image_read)
        self.assertLess(binding, output_creation)

        cached = function_source(PROJECT, "load_rgb_cached")
        self.assertIn("validate_slide_asset_handle", cached)
        self.assertIn("read_verified_slide_asset_bytes", cached)
        self.assertIn("hero.load_rgb_bytes(payload.content)", cached)
        self.assertNotIn("hero.load_rgb(path)", cached)
        self.assertLess(
            cached.index("enforce_stabilization_execution_lock"),
            cached.index("read_verified_slide_asset_bytes"),
        )

        decoder = function_source(HERO, "load_rgb_bytes")
        self.assertIn("BytesIO(content)", decoder)
        self.assertNotIn("Path(", decoder)

        boundary = SLIDE_ASSET_RUNTIME.read_text(encoding="utf-8-sig")
        self.assertNotIn("import cv2", boundary)
        self.assertNotIn("import hero", boundary)
        self.assertNotIn("render_execution_allowed=True", boundary)
        self.assertNotIn("release_execution_allowed=True", boundary)

    def test_process_routes_bound_format_and_keeps_source_shape_as_telemetry(self) -> None:
        source = function_source(PROJECT, "process_artwork")
        self.assertIn("data_authority.plan_physical_format", source)
        self.assertIn("geometry_authority.plan_exact_geometry", source)
        self.assertIn("bound_format_profile", source)
        self.assertIn("raster_geometry.plan_raster_partition", source)
        self.assertNotIn("classify_artwork_format(artwork", source)
        self.assertIn('composition_profile["source_artwork_format"]', source)
        geometry = source.index("geometry_authority.plan_exact_geometry")
        image_read = source.index("hero.load_rgb")
        execution_lock = source.index("enforce_stabilization_execution_lock")
        raster_partition = source.index("raster_geometry.plan_raster_partition")
        output_creation = source.index("art_output.mkdir")
        self.assertLess(geometry, image_read)
        self.assertLess(execution_lock, image_read)
        self.assertLess(image_read, raster_partition)
        self.assertLess(raster_partition, output_creation)
        self.assertLess(geometry, output_creation)

    def test_visual_loader_uses_duplicate_safe_runtime_loader(self) -> None:
        source = function_source(HERO, "load_config")
        self.assertIn("runtime_config.load_json_object(selection)", source)

    def test_geometry_payload_is_in_every_fast_fingerprint(self) -> None:
        source = function_source(PROJECT, "_fast_slide_fingerprint")
        self.assertIn("geometry_authority.canonical_geometry_payload", source)
        self.assertIn('"exact_geometry_payload_version"', source)
        self.assertIn('"exact_geometry_payload"', source)
        self.assertIn('"raster_partition_contract_version"', source)
        self.assertIn('"slide_geometry_policy_version"', source)
        self.assertIn('"slide_geometry_policy_fingerprint"', source)
        self.assertNotIn("fingerprint_product.pop", source)
        self.assertNotIn('for field in ("size_variants"', source)

    def test_new_geometry_layers_remain_pure_and_no_render(self) -> None:
        for path in (
            RASTER_GEOMETRY,
            SLIDE_GEOMETRY_POLICY,
            SOURCE_GEOMETRY_AUTHORITY,
        ):
            source = path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=str(path))
            imports = {
                alias.name.split(".", 1)[0]
                for node in ast.walk(tree)
                if isinstance(node, ast.Import)
                for alias in node.names
            }
            imports.update(
                node.module.split(".", 1)[0]
                for node in ast.walk(tree)
                if isinstance(node, ast.ImportFrom) and node.module
            )
            self.assertTrue(
                imports.isdisjoint(
                    {"cv2", "numpy", "PIL", "os", "pathlib", "subprocess"}
                )
            )
            self.assertNotIn("render_execution_allowed=True", source)
            self.assertNotIn("release_execution_allowed=True", source)

    def test_local_source_locator_is_not_connected_to_renderer_execution(self) -> None:
        project = PROJECT.read_text(encoding="utf-8-sig")
        source = SOURCE_LOCATOR_RUNTIME.read_text(encoding="utf-8-sig")
        self.assertNotIn("source_locator_runtime", project)
        self.assertIn("os.getenv(LOCATOR_ENV)", source)
        self.assertNotIn("os.environ", source)
        for forbidden in (
            "import cv2",
            "import hero",
            "import project_generator",
            ".write_bytes(",
            ".write_text(",
            ".mkdir(",
            "render_execution_allowed=True",
            "release_execution_allowed=True",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)

    def test_square_source_cannot_override_vertical_bound_product(self) -> None:
        source = PROJECT.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(PROJECT))
        required = {"classify_artwork_format_ratio", "bound_format_profile"}
        nodes = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name in required
        ]
        self.assertEqual({node.name for node in nodes}, required)
        module = ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))
        namespace = {
            "data_authority": types.SimpleNamespace(PhysicalFormatPlan=object),
        }
        exec(compile(module, str(PROJECT), "exec"), namespace)
        plan = types.SimpleNamespace(
            scene_key="vertical",
            format_code="VERTICAL",
            orientation="Portrait",
            status="ACCEPTED_MATRIX_BOUND",
        )
        profile = namespace["bound_format_profile"](
            plan,
            source_aspect_ratio=1.0,
        )
        self.assertEqual(profile["key"], "vertical")
        self.assertEqual(profile["source_artwork_format"]["key"], "square")
        self.assertFalse(profile["source_format_matches_binding"])

    def test_nonvertical_format_never_falls_back_to_base_scene(self) -> None:
        source = function_source(PROJECT, "apply_format_variant")
        self.assertIn('if format_key != "vertical"', source)
        self.assertIn("approved format-specific scene is unavailable", source)
        self.assertNotIn("FORMAT_NOT_APPLICABLE", source)

    def test_configuration_entrypoints_use_redacted_cli_wrapper(self) -> None:
        for path in (
            PROJECT,
            HERO,
            RUNTIME / "hero_approval_editor.py",
            RUNTIME / "card_approval_editor.py",
        ):
            with self.subTest(path=path.name):
                source = path.read_text(encoding="utf-8-sig")
                self.assertIn("runtime_config.run_cli_safely(main)", source)

    def test_active_runtime_excludes_launchers_and_has_nested_quarantine_rule(self) -> None:
        self.assertEqual(list(RUNTIME.glob("*.bat")), [])
        instructions = (RUNTIME / "AGENTS.md").read_text(encoding="utf-8-sig")
        quarantine = (RUNTIME / "LEGACY_FILES_QUARANTINE.md").read_text(
            encoding="utf-8-sig"
        )
        for marker in (
            "README_HMOS_V*.md",
            "GEOMETRY_LOCKED.txt",
            "QUICK_START_RU.txt",
            "VERSION.json",
            "EVIDENCE_ONLY",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, instructions)
                self.assertIn(marker, quarantine)

    def test_mutating_cli_utilities_and_ocr_are_technically_locked(self) -> None:
        tool_names = (
            "make_template_contact_sheet.py",
            "make_wrap_closeup_sheet.py",
            "normalize_clean_plate.py",
            "verify_deterministic_exports.py",
            "verify_source_bleed_gallery_wrap.py",
        )
        for name in tool_names:
            with self.subTest(name=name):
                main_source = function_source(TOOLS / name, "main")
                main_node = ast.parse(main_source).body[0]
                first_statement = main_node.body[0]
                self.assertEqual(ast.unparse(first_statement), "block_tool_execution()")
        emit_source = function_source(TOOLS / "verify_deterministic_exports.py", "emit")
        emit_node = ast.parse(emit_source).body[0]
        self.assertEqual(ast.unparse(emit_node.body[0]), "block_tool_execution()")
        ocr_source = (RUNTIME / "windows_ocr.ps1").read_text(encoding="utf-8-sig")
        self.assertLess(
            ocr_source.index("Windows OCR execution is blocked"),
            ocr_source.index("Add-Type"),
        )


if __name__ == "__main__":
    unittest.main()
