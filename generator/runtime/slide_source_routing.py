from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json


class SlideSourceRoutingError(ValueError):
    """A fixed, value-free failure at the logical slide/source boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


ROUTING_VERSION = "1.0"
ROUTING_STATUS = "LOGICAL_SLIDE_SOURCE_ROUTING_LOCKED_NO_IO"

PROJECT_INVALID = "SSR001_PROJECT_INVALID"
ROUTE_INVALID = "SSR002_ROUTE_INVALID"
PLAN_INVALID = "SSR003_PLAN_INVALID"
SLIDE_NOT_FOUND = "SSR004_SLIDE_NOT_FOUND"

SHARED_ARTWORK_PIXELS = "SHARED_ARTWORK_PIXELS"
EXACT_SIZE_GEOMETRY_EVIDENCE = "EXACT_SIZE_GEOMETRY_EVIDENCE"
SOURCE_INDEPENDENT = "SOURCE_INDEPENDENT"

LOGICAL_SLIDE_IDS = tuple(f"{index:02d}" for index in range(1, 12))
SHARED_ARTWORK_CONSUMER_IDS = ("01", "02", "03", "04", "05", "09", "10")
EXACT_SIZE_EVIDENCE_IDS = ("06",)
SOURCE_INDEPENDENT_IDS = ("07", "08", "11")

_FORBIDDEN_CALLER_ROUTE_KEYS = frozenset(
    {
        "source_kind",
        "source_route",
        "shared_artwork_source",
        "exact_size_source",
        "source_independent",
    }
)

_ALLOWED_RENDERERS_BY_SLIDE = {
    "01": frozenset({"hero_uv", "artwork_crops"}),
    "02": frozenset({"artwork_quads", "artwork_crops"}),
    "03": frozenset({"artwork_quads", "artwork_crops"}),
    "04": frozenset({"artwork_quads", "artwork_crops"}),
    "05": frozenset({"artwork_crops"}),
    "06": frozenset({"sizes_hmos"}),
    "07": frozenset({"verified_fact_guard"}),
    "08": frozenset({"verified_fact_guard"}),
    "09": frozenset({"artwork_crops"}),
    "10": frozenset({"artwork_crops"}),
    "11": frozenset({"support_hmos"}),
}

_GEOMETRY_READY_RENDERERS_BY_SLIDE = {
    **_ALLOWED_RENDERERS_BY_SLIDE,
    "01": frozenset({"artwork_crops"}),
    "02": frozenset({"artwork_crops"}),
    "03": frozenset({"artwork_crops"}),
    "04": frozenset({"artwork_crops"}),
}


def _error(code: str) -> SlideSourceRoutingError:
    return SlideSourceRoutingError(code)


def _source_kind(slide_id: str) -> str:
    if slide_id in SHARED_ARTWORK_CONSUMER_IDS:
        return SHARED_ARTWORK_PIXELS
    if slide_id in EXACT_SIZE_EVIDENCE_IDS:
        return EXACT_SIZE_GEOMETRY_EVIDENCE
    if slide_id in SOURCE_INDEPENDENT_IDS:
        return SOURCE_INDEPENDENT
    raise _error(SLIDE_NOT_FOUND)


@dataclass(frozen=True, slots=True)
class SlideSourceRoute:
    slide_id: str
    renderer: str
    source_kind: str
    shared_artwork_required: bool
    exact_size_geometry_evidence_required: bool
    source_independent: bool
    renderer_prerequisite_satisfied: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


@dataclass(frozen=True, slots=True)
class SlideSourceRoutingPlan:
    version: str
    status: str
    routes: tuple[SlideSourceRoute, ...]
    plan_digest: str
    shared_artwork_consumer_count: int
    exact_size_evidence_count: int
    source_independent_count: int
    renderer_prerequisite_count: int
    renderer_partition_compatible: bool
    routing_integration_ready: bool
    decode_execution_allowed: bool
    render_execution_allowed: bool
    release_execution_allowed: bool


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and value == value.casefold()
        and all(character in "0123456789abcdef" for character in value)
    )


def _route_payload(route: SlideSourceRoute) -> dict[str, object]:
    return {
        "slide_id": route.slide_id,
        "renderer": route.renderer,
        "source_kind": route.source_kind,
        "shared_artwork_required": route.shared_artwork_required,
        "exact_size_geometry_evidence_required": (
            route.exact_size_geometry_evidence_required
        ),
        "source_independent": route.source_independent,
        "renderer_prerequisite_satisfied": (
            route.renderer_prerequisite_satisfied
        ),
        "decode_execution_allowed": route.decode_execution_allowed,
        "render_execution_allowed": route.render_execution_allowed,
        "release_execution_allowed": route.release_execution_allowed,
    }


def _plan_digest(routes: tuple[SlideSourceRoute, ...]) -> str:
    payload = {
        "version": ROUTING_VERSION,
        "status": ROUTING_STATUS,
        "routes": [_route_payload(route) for route in routes],
        "renderer_partition_compatible": all(
            route.renderer_prerequisite_satisfied for route in routes
        ),
        "routing_integration_ready": False,
        "decode_execution_allowed": False,
        "render_execution_allowed": False,
        "release_execution_allowed": False,
    }
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return sha256(encoded).hexdigest()


def _route(slide_id: str, renderer: str) -> SlideSourceRoute:
    kind = _source_kind(slide_id)
    return SlideSourceRoute(
        slide_id=slide_id,
        renderer=renderer,
        source_kind=kind,
        shared_artwork_required=kind == SHARED_ARTWORK_PIXELS,
        exact_size_geometry_evidence_required=(
            kind == EXACT_SIZE_GEOMETRY_EVIDENCE
        ),
        source_independent=kind == SOURCE_INDEPENDENT,
        renderer_prerequisite_satisfied=(
            renderer in _GEOMETRY_READY_RENDERERS_BY_SLIDE[slide_id]
        ),
        decode_execution_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )


def _routes_from_project(project: object) -> tuple[SlideSourceRoute, ...]:
    if type(project) is not dict or type(project.get("slides")) is not list:
        raise _error(PROJECT_INVALID)
    slides = project["slides"]
    if len(slides) != len(LOGICAL_SLIDE_IDS):
        raise _error(PROJECT_INVALID)
    renderer_by_id: dict[str, str] = {}
    for slide in slides:
        if type(slide) is not dict:
            raise _error(PROJECT_INVALID)
        if _FORBIDDEN_CALLER_ROUTE_KEYS.intersection(slide):
            raise _error(PROJECT_INVALID)
        slide_id = slide.get("id")
        renderer = slide.get("renderer")
        if (
            type(slide_id) is not str
            or slide_id not in LOGICAL_SLIDE_IDS
            or slide_id in renderer_by_id
            or type(renderer) is not str
            or slide.get("enabled") is not True
        ):
            raise _error(PROJECT_INVALID)
        allowed = _ALLOWED_RENDERERS_BY_SLIDE[slide_id]
        if renderer not in allowed:
            raise _error(ROUTE_INVALID)
        renderer_by_id[slide_id] = renderer
    if tuple(sorted(renderer_by_id)) != LOGICAL_SLIDE_IDS:
        raise _error(PROJECT_INVALID)
    return tuple(
        _route(slide_id, renderer_by_id[slide_id])
        for slide_id in LOGICAL_SLIDE_IDS
    )


def plan_slide_source_routing(project: object) -> SlideSourceRoutingPlan:
    """Derive the fixed 7/shared + 1/evidence + 3/source-free routing."""

    routes = _routes_from_project(project)
    plan = SlideSourceRoutingPlan(
        version=ROUTING_VERSION,
        status=ROUTING_STATUS,
        routes=routes,
        plan_digest=_plan_digest(routes),
        shared_artwork_consumer_count=len(SHARED_ARTWORK_CONSUMER_IDS),
        exact_size_evidence_count=len(EXACT_SIZE_EVIDENCE_IDS),
        source_independent_count=len(SOURCE_INDEPENDENT_IDS),
        renderer_prerequisite_count=sum(
            route.renderer_prerequisite_satisfied for route in routes
        ),
        renderer_partition_compatible=all(
            route.renderer_prerequisite_satisfied for route in routes
        ),
        routing_integration_ready=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )
    return validate_slide_source_routing_plan(plan, project=project)


def _route_shape_valid(route: object) -> bool:
    if type(route) is not SlideSourceRoute:
        return False
    try:
        expected_kind = _source_kind(route.slide_id)
        return (
            type(route.slide_id) is str
            and route.slide_id in LOGICAL_SLIDE_IDS
            and type(route.renderer) is str
            and route.renderer in _ALLOWED_RENDERERS_BY_SLIDE[route.slide_id]
            and type(route.source_kind) is str
            and route.source_kind == expected_kind
            and route.shared_artwork_required
            is (expected_kind == SHARED_ARTWORK_PIXELS)
            and route.exact_size_geometry_evidence_required
            is (expected_kind == EXACT_SIZE_GEOMETRY_EVIDENCE)
            and route.source_independent
            is (expected_kind == SOURCE_INDEPENDENT)
            and route.renderer_prerequisite_satisfied
            is (
                route.renderer
                in _GEOMETRY_READY_RENDERERS_BY_SLIDE[route.slide_id]
            )
            and route.decode_execution_allowed is False
            and route.render_execution_allowed is False
            and route.release_execution_allowed is False
        )
    except Exception:
        return False


def validate_slide_source_routing_plan(
    value: object,
    *,
    project: object,
) -> SlideSourceRoutingPlan:
    """Recompute routing from project bytes and reject transported drift."""

    if type(value) is not SlideSourceRoutingPlan:
        raise _error(PLAN_INVALID)
    plan = value
    try:
        if (
            type(plan.version) is not str
            or plan.version != ROUTING_VERSION
            or type(plan.status) is not str
            or plan.status != ROUTING_STATUS
            or type(plan.routes) is not tuple
            or len(plan.routes) != len(LOGICAL_SLIDE_IDS)
            or not all(_route_shape_valid(route) for route in plan.routes)
            or tuple(route.slide_id for route in plan.routes)
            != LOGICAL_SLIDE_IDS
            or not _valid_digest(plan.plan_digest)
            or plan.plan_digest != _plan_digest(plan.routes)
            or type(plan.shared_artwork_consumer_count) is not int
            or plan.shared_artwork_consumer_count
            != len(SHARED_ARTWORK_CONSUMER_IDS)
            or type(plan.exact_size_evidence_count) is not int
            or plan.exact_size_evidence_count != len(EXACT_SIZE_EVIDENCE_IDS)
            or type(plan.source_independent_count) is not int
            or plan.source_independent_count != len(SOURCE_INDEPENDENT_IDS)
            or type(plan.renderer_prerequisite_count) is not int
            or plan.renderer_prerequisite_count
            != sum(
                route.renderer_prerequisite_satisfied
                for route in plan.routes
            )
            or plan.renderer_partition_compatible
            is not all(
                route.renderer_prerequisite_satisfied
                for route in plan.routes
            )
            or plan.routing_integration_ready is not False
            or plan.decode_execution_allowed is not False
            or plan.render_execution_allowed is not False
            or plan.release_execution_allowed is not False
        ):
            raise _error(PLAN_INVALID)
    except SlideSourceRoutingError:
        raise
    except Exception:
        raise _error(PLAN_INVALID) from None
    rebuilt = _rebuild_without_recursion(project)
    if plan != rebuilt:
        raise _error(PLAN_INVALID)
    return plan


def _rebuild_without_recursion(project: object) -> SlideSourceRoutingPlan:
    routes = _routes_from_project(project)
    return SlideSourceRoutingPlan(
        version=ROUTING_VERSION,
        status=ROUTING_STATUS,
        routes=routes,
        plan_digest=_plan_digest(routes),
        shared_artwork_consumer_count=len(SHARED_ARTWORK_CONSUMER_IDS),
        exact_size_evidence_count=len(EXACT_SIZE_EVIDENCE_IDS),
        source_independent_count=len(SOURCE_INDEPENDENT_IDS),
        renderer_prerequisite_count=sum(
            route.renderer_prerequisite_satisfied for route in routes
        ),
        renderer_partition_compatible=all(
            route.renderer_prerequisite_satisfied for route in routes
        ),
        routing_integration_ready=False,
        decode_execution_allowed=False,
        render_execution_allowed=False,
        release_execution_allowed=False,
    )


def source_kind_for_slide(
    plan: SlideSourceRoutingPlan,
    *,
    slide_id: str,
    project: object,
) -> str:
    if type(slide_id) is not str:
        raise _error(SLIDE_NOT_FOUND)
    validated = validate_slide_source_routing_plan(plan, project=project)
    matches = [route for route in validated.routes if route.slide_id == slide_id]
    if len(matches) != 1:
        raise _error(SLIDE_NOT_FOUND)
    return matches[0].source_kind
