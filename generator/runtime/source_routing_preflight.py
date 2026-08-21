from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
import json
from pathlib import Path
import sys

RUNTIME_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_ROOT.parents[1]
if str(RUNTIME_ROOT) not in sys.path:
    sys.path.insert(0, str(RUNTIME_ROOT))

import data_authority
import geometry_authority
import runtime_config
import shared_artwork_source_authority
import shared_artwork_source_locator
import size_slide_geometry
import size_slide_source_handoff
import source_locator_runtime
import source_routing_handoff


class SourceRoutingPreflightError(ValueError):
    """Fixed, value-free failure for the combined local-source preflight."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SourceRoutingPreflightError(ARGUMENTS_INVALID)


PREFLIGHT_VERSION = "1.0"
PREFLIGHT_STATUS = "SOURCE_ROUTING_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"

ARGUMENTS_INVALID = "SRP001_ARGUMENTS_INVALID"
PRODUCT_DATA_INVALID = "SRP002_PRODUCT_DATA_INVALID"
PROJECT_INVALID = "SRP003_PROJECT_INVALID"
SHARED_SOURCE_INVALID = "SRP004_SHARED_SOURCE_INVALID"
SIZE_SOURCE_INVALID = "SRP005_SIZE_SOURCE_INVALID"
ROUTING_INVALID = "SRP006_ROUTING_INVALID"
UNEXPECTED_FAILURE = "SRP007_UNEXPECTED_FAILURE"


def _deny_serialization(*_args: object, **_kwargs: object) -> object:
    raise SourceRoutingPreflightError(ROUTING_INVALID)


@dataclass(frozen=True, slots=True, repr=False)
class PreparedSourceRouting:
    """Opaque prepared routing objects for one exact Artwork."""

    artwork_id: str
    physical_format_plan: data_authority.PhysicalFormatPlan
    shared_authority: (
        shared_artwork_source_authority.SharedArtworkIdentityAuthority
    )
    shared_locator_plan: (
        shared_artwork_source_locator.SharedArtworkSourceLocatorPlan
    )
    geometry_set: size_slide_geometry.SizeSlideGeometrySet
    expanded_bindings: tuple[
        size_slide_geometry.ExpandedSizeSlideBinding, ...
    ]
    size_handoff: size_slide_source_handoff.SizeSlideSourceHandoff
    source_handoff: source_routing_handoff.SourceRoutingHandoff
    shared_locator_source: str
    size_locator_source: str

    __copy__ = _deny_serialization
    __reduce__ = _deny_serialization
    __reduce_ex__ = _deny_serialization
    __getstate__ = _deny_serialization

    def __deepcopy__(self, _memo: object) -> PreparedSourceRouting:
        return self

    def __repr__(self) -> str:
        return (
            "PreparedSourceRouting("
            "output_count=16, "
            "source_mapping_complete=True, "
            "decode_execution_allowed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )


def _error(code: str) -> SourceRoutingPreflightError:
    return SourceRoutingPreflightError(code)


def _product_selection(value: str | Path | None) -> runtime_config.ConfigSelection:
    try:
        return runtime_config.select_config(
            name="product data",
            source_root=RUNTIME_ROOT,
            explicit=value,
            environment_name=runtime_config.PRODUCT_DATA_ENV,
            default_name="product_data.local.json",
            required=True,
        )
    except Exception:
        raise _error(PRODUCT_DATA_INVALID) from None


def _load_product_catalog(
    selection: runtime_config.ConfigSelection,
) -> tuple[dict[str, object], str, dict[str, object]]:
    try:
        catalog = data_authority.validate_product_catalog(
            runtime_config.load_json_object(selection)
        )
        artworks = catalog.get("artworks")
        if type(artworks) is not dict or len(artworks) != 1:
            raise _error(PRODUCT_DATA_INVALID)
        artwork_id = next(iter(artworks))
        product = artworks[artwork_id]
        if type(artwork_id) is not str or type(product) is not dict:
            raise _error(PRODUCT_DATA_INVALID)
        return catalog, artwork_id, product
    except SourceRoutingPreflightError:
        raise
    except Exception:
        raise _error(PRODUCT_DATA_INVALID) from None


def _load_project() -> dict[str, object]:
    selection = runtime_config.ConfigSelection(
        name="project",
        path=RUNTIME_ROOT / "project.base.json",
        source="tracked-base",
    )
    try:
        return runtime_config.load_json_object(selection)
    except Exception:
        raise _error(PROJECT_INVALID) from None


def _expanded_size_bindings(
    *,
    project: dict[str, object],
    product: dict[str, object],
    physical: data_authority.PhysicalFormatPlan,
    geometry_set: size_slide_geometry.SizeSlideGeometrySet,
) -> tuple[size_slide_geometry.ExpandedSizeSlideBinding, ...]:
    try:
        slides = project.get("slides")
        if type(slides) is not list:
            raise _error(PROJECT_INVALID)
        size_slides = [
            slide
            for slide in slides
            if type(slide) is dict and slide.get("id") == "06"
        ]
        variants = product.get("size_variants")
        if len(size_slides) != 1 or type(variants) is not list or len(variants) != 6:
            raise _error(PROJECT_INVALID)
        by_size: dict[tuple[int, int], dict[str, object]] = {}
        for variant in variants:
            if type(variant) is not dict:
                raise _error(PROJECT_INVALID)
            width = variant.get("width_cm")
            height = variant.get("height_cm")
            if (
                type(width) is not int
                or width <= 0
                or type(height) is not int
                or height <= 0
                or (width, height) in by_size
            ):
                raise _error(PROJECT_INVALID)
            by_size[(width, height)] = variant
        if set(by_size) != set(physical.sizes_cm):
            raise _error(PROJECT_INVALID)
        expanded_slides: list[dict[str, object]] = []
        for width, height in physical.sizes_cm:
            slide = deepcopy(size_slides[0])
            slide["render_id"] = f"06-{width}x{height}"
            slide["current_size_variant"] = by_size[(width, height)]
            expanded_slides.append(slide)
        return size_slide_geometry.bind_expanded_size_slides(
            {"slides": expanded_slides},
            geometry_set,
            expected_variants=variants,
        )
    except SourceRoutingPreflightError:
        raise
    except Exception:
        raise _error(PROJECT_INVALID) from None


def prepare_source_routing_for_product(
    *,
    artwork_id: str,
    product: dict[str, object],
    project: dict[str, object],
    shared_source_locator: str | Path,
    size_source_locator: str | Path,
) -> PreparedSourceRouting:
    """Build the exact opaque 16-output routing for one validated product."""

    if type(artwork_id) is not str or type(product) is not dict:
        raise _error(PRODUCT_DATA_INVALID)
    try:
        physical = data_authority.plan_physical_format(
            product,
            artwork_id=artwork_id,
        )
    except Exception:
        raise _error(PRODUCT_DATA_INVALID) from None
    authority = shared_artwork_source_authority.plan_shared_artwork_identity(
        physical
    )
    try:
        shared_selection = (
            shared_artwork_source_locator.select_shared_artwork_source_locator(
                shared_source_locator
            )
        )
        shared_plan = (
            shared_artwork_source_locator.validate_shared_artwork_source_locator(
                shared_selection,
                authority=authority,
                physical_format_plan=physical,
                repository_root=REPOSITORY_ROOT,
            )
        )
    except Exception:
        raise _error(SHARED_SOURCE_INVALID) from None
    try:
        size_selection = source_locator_runtime.select_source_locator_path(
            size_source_locator
        )
        size_plan = source_locator_runtime.validate_per_size_source_locator(
            size_selection,
            physical_format_plan=physical,
            repository_root=REPOSITORY_ROOT,
        )
        geometry_set = size_slide_geometry.plan_size_slide_geometry_set(
            physical,
            provenance=dict(geometry_authority.EXPECTED_GEOMETRY_PROVENANCE),
        )
        expanded = _expanded_size_bindings(
            project=project,
            product=product,
            physical=physical,
            geometry_set=geometry_set,
        )
        size_handoff = size_slide_source_handoff.bind_size_slide_sources(
            size_plan,
            geometry_set,
            expanded,
        )
    except SourceRoutingPreflightError:
        raise
    except Exception:
        raise _error(SIZE_SOURCE_INVALID) from None
    try:
        handoff = source_routing_handoff.bind_source_routing_handoff(
            project=project,
            physical_format_plan=physical,
            shared_authority=authority,
            shared_locator_plan=shared_plan,
            size_handoff=size_handoff,
            geometry_set=geometry_set,
            expanded_bindings=expanded,
        )
        source_routing_handoff.validate_source_routing_handoff(
            handoff,
            project=project,
            physical_format_plan=physical,
            shared_authority=authority,
            geometry_set=geometry_set,
            expanded_bindings=expanded,
        )
    except Exception:
        raise _error(ROUTING_INVALID) from None
    return PreparedSourceRouting(
        artwork_id=artwork_id,
        physical_format_plan=physical,
        shared_authority=authority,
        shared_locator_plan=shared_plan,
        geometry_set=geometry_set,
        expanded_bindings=expanded,
        size_handoff=size_handoff,
        source_handoff=handoff,
        shared_locator_source=shared_selection.source,
        size_locator_source=size_selection.source,
    )


def run_source_routing_preflight(
    *,
    product_data: str | Path | None,
    shared_source_locator: str | Path | None,
    size_source_locator: str | Path | None,
) -> dict[str, object]:
    """Validate both local source channels and bind all outputs without decode."""

    selection = _product_selection(product_data)
    _catalog, artwork_id, product = _load_product_catalog(selection)
    project = _load_project()
    prepared = prepare_source_routing_for_product(
        artwork_id=artwork_id,
        product=product,
        project=project,
        shared_source_locator=shared_source_locator,
        size_source_locator=size_source_locator,
    )
    summary = source_routing_handoff.safe_source_routing_summary(
        prepared.source_handoff
    )
    return {
        "version": PREFLIGHT_VERSION,
        "status": PREFLIGHT_STATUS,
        "product_data_source": selection.source,
        "shared_source_locator_source": prepared.shared_locator_source,
        "size_source_locator_source": prepared.size_locator_source,
        **{
            key: summary[key]
            for key in (
                "output_count",
                "shared_artwork_output_count",
                "exact_size_evidence_output_count",
                "source_independent_output_count",
                "source_mapping_complete",
                "geometry_policy_validation_required",
                "point_of_use_reverification_required",
                "source_content_reviewed",
                "source_provenance_approved",
                "visual_qa_passed",
                "decode_execution_allowed",
                "render_execution_allowed",
                "release_execution_allowed",
            )
        },
    }


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description=(
            "Validate shared and six-size source routing without decode or render"
        ),
        allow_abbrev=False,
    )
    parser.add_argument("--product-data", type=Path)
    parser.add_argument("--shared-source-locator", type=Path)
    parser.add_argument("--size-source-locator", type=Path)
    return parser


def _main(argv: list[str] | None) -> int:
    args = _parser().parse_args(argv)
    result = run_source_routing_preflight(
        product_data=args.product_data,
        shared_source_locator=args.shared_source_locator,
        size_source_locator=args.size_source_locator,
    )
    print(
        json.dumps(
            result,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except SourceRoutingPreflightError as error:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": UNEXPECTED_FAILURE},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
