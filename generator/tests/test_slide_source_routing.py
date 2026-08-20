from __future__ import annotations

import ast
import copy
from dataclasses import FrozenInstanceError, replace
import json
from pathlib import Path
import sys
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
MODULE_PATH = RUNTIME / "slide_source_routing.py"
PROJECT_GENERATOR_PATH = RUNTIME / "project_generator.py"
SIZE_QA_PATH = (
    RUNTIME.parents[1]
    / "HOLSTORY_AI_KNOWLEDGE"
    / "06_HOLSTORY_QA"
    / "Approved"
    / "HOLSTORY_Size_Layout_QA_Checklist_v1.3.md"
)
sys.path.insert(0, str(RUNTIME))

import slide_source_routing as subject  # noqa: E402


def project() -> dict[str, object]:
    return json.loads(PROJECT_PATH.read_text(encoding="utf-8"))


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(subject.SlideSourceRoutingError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SlideSourceRoutingTests(unittest.TestCase):
    def test_project_generator_non_pixel_partition_matches_routing_contract(self) -> None:
        tree = ast.parse(
            PROJECT_GENERATOR_PATH.read_text(encoding="utf-8-sig"),
            filename=str(PROJECT_GENERATOR_PATH),
        )
        assignment = next(
            node
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name)
                and target.id == "NON_ARTWORK_PIXEL_SLIDE_IDS"
                for target in node.targets
            )
        )
        self.assertIsInstance(assignment.value, ast.Call)
        literal = assignment.value.args[0]
        self.assertIsInstance(literal, ast.Set)
        actual = frozenset(
            element.value
            for element in literal.elts
            if isinstance(element, ast.Constant) and type(element.value) is str
        )
        self.assertEqual(
            actual,
            frozenset(
                (*subject.EXACT_SIZE_EVIDENCE_IDS, *subject.SOURCE_INDEPENDENT_IDS)
            ),
        )

    def test_current_project_has_exact_source_partition_and_compatible_renderers(self) -> None:
        value = project()
        plan = subject.plan_slide_source_routing(value)
        self.assertIs(
            subject.validate_slide_source_routing_plan(plan, project=value),
            plan,
        )
        self.assertEqual(plan.shared_artwork_consumer_count, 7)
        self.assertEqual(plan.exact_size_evidence_count, 1)
        self.assertEqual(plan.source_independent_count, 3)
        self.assertEqual(plan.renderer_prerequisite_count, 11)
        self.assertTrue(plan.renderer_partition_compatible)
        self.assertFalse(plan.routing_integration_ready)
        self.assertEqual(
            tuple(route.slide_id for route in plan.routes),
            subject.LOGICAL_SLIDE_IDS,
        )
        by_kind = {
            kind: tuple(
                route.slide_id
                for route in plan.routes
                if route.source_kind == kind
            )
            for kind in (
                subject.SHARED_ARTWORK_PIXELS,
                subject.EXACT_SIZE_GEOMETRY_EVIDENCE,
                subject.SOURCE_INDEPENDENT,
            )
        }
        self.assertEqual(
            by_kind[subject.SHARED_ARTWORK_PIXELS],
            subject.SHARED_ARTWORK_CONSUMER_IDS,
        )
        self.assertEqual(
            by_kind[subject.EXACT_SIZE_GEOMETRY_EVIDENCE],
            subject.EXACT_SIZE_EVIDENCE_IDS,
        )
        self.assertEqual(
            by_kind[subject.SOURCE_INDEPENDENT],
            subject.SOURCE_INDEPENDENT_IDS,
        )
        self.assertFalse(plan.decode_execution_allowed)
        self.assertFalse(plan.render_execution_allowed)
        self.assertFalse(plan.release_execution_allowed)

    def test_slide_06_uses_size_evidence_but_never_artwork_pixels(self) -> None:
        value = project()
        plan = subject.plan_slide_source_routing(value)
        route = next(route for route in plan.routes if route.slide_id == "06")
        self.assertEqual(
            route.source_kind,
            subject.EXACT_SIZE_GEOMETRY_EVIDENCE,
        )
        self.assertTrue(route.exact_size_geometry_evidence_required)
        self.assertFalse(route.shared_artwork_required)
        self.assertFalse(route.source_independent)
        self.assertNotIn("PIXELS", route.source_kind)
        self.assertFalse(route.decode_execution_allowed)

    def test_slide_06_no_pixel_route_is_anchored_to_approved_size_qa(self) -> None:
        authority = SIZE_QA_PATH.read_text(encoding="utf-8")
        qa_12 = next(line for line in authority.splitlines() if "QA-SIZE-12" in line)
        qa_24 = next(line for line in authority.splitlines() if "QA-SIZE-24" in line)
        for line in (qa_12, qa_24):
            self.assertIn("Artwork", line)
            self.assertIn("отсутств", line.casefold())

    def test_source_independent_slides_never_inherit_artwork(self) -> None:
        value = project()
        plan = subject.plan_slide_source_routing(value)
        for slide_id in subject.SOURCE_INDEPENDENT_IDS:
            with self.subTest(slide_id=slide_id):
                route = next(
                    route for route in plan.routes if route.slide_id == slide_id
                )
                self.assertTrue(route.source_independent)
                self.assertFalse(route.shared_artwork_required)
                self.assertFalse(route.exact_size_geometry_evidence_required)
                self.assertEqual(
                    subject.source_kind_for_slide(
                        plan,
                        slide_id=slide_id,
                        project=value,
                    ),
                    subject.SOURCE_INDEPENDENT,
                )

    def test_project_order_is_not_routing_authority(self) -> None:
        value = project()
        expected = subject.plan_slide_source_routing(value)
        reordered = copy.deepcopy(value)
        reordered["slides"] = list(reversed(reordered["slides"]))
        self.assertEqual(
            subject.plan_slide_source_routing(reordered),
            expected,
        )

    def test_missing_duplicate_unknown_disabled_and_wrong_renderer_fail(self) -> None:
        base = project()
        hostile: list[tuple[str, dict[str, object]]] = []

        missing = copy.deepcopy(base)
        missing["slides"] = missing["slides"][:-1]
        hostile.append((subject.PROJECT_INVALID, missing))

        duplicate = copy.deepcopy(base)
        duplicate["slides"][-1]["id"] = "10"
        hostile.append((subject.PROJECT_INVALID, duplicate))

        unknown = copy.deepcopy(base)
        unknown["slides"][-1]["id"] = "12"
        hostile.append((subject.PROJECT_INVALID, unknown))

        disabled = copy.deepcopy(base)
        disabled["slides"][0]["enabled"] = False
        hostile.append((subject.PROJECT_INVALID, disabled))

        wrong_renderer = copy.deepcopy(base)
        wrong_renderer["slides"][5]["renderer"] = "artwork_crops"
        hostile.append((subject.ROUTE_INVALID, wrong_renderer))

        for code, candidate in hostile:
            with self.subTest(code=code):
                assert_code(
                    self,
                    code,
                    lambda candidate=candidate: subject.plan_slide_source_routing(
                        candidate
                    ),
                )

    def test_caller_cannot_inject_route_or_source_flags(self) -> None:
        for field, value_to_inject in (
            ("source_kind", subject.SOURCE_INDEPENDENT),
            ("source_route", "caller"),
            ("shared_artwork_source", True),
            ("exact_size_source", True),
            ("source_independent", True),
        ):
            with self.subTest(field=field):
                candidate = project()
                candidate["slides"][0][field] = value_to_inject
                assert_code(
                    self,
                    subject.PROJECT_INVALID,
                    lambda candidate=candidate: subject.plan_slide_source_routing(
                        candidate
                    ),
                )

    def test_geometry_neutral_future_renderers_keep_same_source_partition(self) -> None:
        value = project()
        expected = subject.plan_slide_source_routing(value)
        future = copy.deepcopy(value)
        by_id = {slide["id"]: slide for slide in future["slides"]}
        for slide_id in ("01", "02", "03", "04"):
            by_id[slide_id]["renderer"] = "artwork_crops"
        actual = subject.plan_slide_source_routing(future)
        self.assertEqual(
            tuple(route.source_kind for route in actual.routes),
            tuple(route.source_kind for route in expected.routes),
        )
        self.assertEqual(actual.renderer_prerequisite_count, 11)
        self.assertTrue(actual.renderer_partition_compatible)
        self.assertFalse(actual.routing_integration_ready)
        self.assertFalse(expected.routing_integration_ready)

    def test_transported_plan_mutations_fail_closed(self) -> None:
        value = project()
        for field, hostile in (
            ("version", object()),
            ("status", object()),
            ("plan_digest", "0" * 64),
            ("shared_artwork_consumer_count", True),
            ("exact_size_evidence_count", 2),
            ("renderer_prerequisite_count", 10),
            ("renderer_partition_compatible", False),
            ("routing_integration_ready", True),
            ("decode_execution_allowed", True),
        ):
            with self.subTest(field=field):
                plan = subject.plan_slide_source_routing(value)
                object.__setattr__(plan, field, hostile)
                assert_code(
                    self,
                    subject.PLAN_INVALID,
                    lambda plan=plan: subject.validate_slide_source_routing_plan(
                        plan,
                        project=value,
                    ),
                )

        plan = subject.plan_slide_source_routing(value)
        changed = replace(plan.routes[0], source_kind=subject.SOURCE_INDEPENDENT)
        object.__setattr__(plan, "routes", (changed,) + plan.routes[1:])
        assert_code(
            self,
            subject.PLAN_INVALID,
            lambda: subject.validate_slide_source_routing_plan(
                plan,
                project=value,
            ),
        )

    def test_project_drift_invalidates_existing_plan(self) -> None:
        value = project()
        plan = subject.plan_slide_source_routing(value)
        changed = copy.deepcopy(value)
        by_id = {slide["id"]: slide for slide in changed["slides"]}
        by_id["02"]["renderer"] = "artwork_quads"
        assert_code(
            self,
            subject.PLAN_INVALID,
            lambda: subject.validate_slide_source_routing_plan(
                plan,
                project=changed,
            ),
        )

    def test_unknown_output_and_hostile_identity_have_fixed_codes(self) -> None:
        value = project()
        plan = subject.plan_slide_source_routing(value)
        for slide_id in ("00", "06-28x35", 6, None, object()):
            with self.subTest(kind=type(slide_id).__name__):
                assert_code(
                    self,
                    subject.SLIDE_NOT_FOUND,
                    lambda slide_id=slide_id: subject.source_kind_for_slide(
                        plan,
                        slide_id=slide_id,  # type: ignore[arg-type]
                        project=value,
                    ),
                )

    def test_routes_are_immutable_and_module_has_no_effect_surface(self) -> None:
        plan = subject.plan_slide_source_routing(project())
        with self.assertRaises(FrozenInstanceError):
            plan.render_execution_allowed = True  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            plan.routes[0].source_kind = subject.SOURCE_INDEPENDENT  # type: ignore[misc]

        text = MODULE_PATH.read_text(encoding="utf-8")
        tree = ast.parse(text)
        imported_roots = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertTrue(
            imported_roots.isdisjoint(
                {
                    "cv2",
                    "PIL",
                    "numpy",
                    "pathlib",
                    "os",
                    "socket",
                    "subprocess",
                    "urllib",
                }
            )
        )
        calls = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attribute_calls = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(
            (calls | attribute_calls).isdisjoint(
                {
                    "open",
                    "read_bytes",
                    "write_bytes",
                    "write_text",
                    "mkdir",
                    "load_rgb",
                    "render",
                    "imdecode",
                    "Popen",
                    "run",
                }
            )
        )
        self.assertNotIn("project_generator", text)


if __name__ == "__main__":
    unittest.main()
