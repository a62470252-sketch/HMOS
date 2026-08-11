from __future__ import annotations

from dataclasses import FrozenInstanceError

import binding_runtime
import data_authority
import profile_size_wb_binding_applier_v1 as binding_applier


class SingleSkuPilotBindingError(ValueError):
    """A fixed, value-free selected binding failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class SingleSkuPilotBindingSelection:
    """Opaque matrix-bound selection with no identity-bearing representation."""

    __slots__ = (
        "_physical_format_plan",
        "_wb_assigned_count",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("single-SKU binding selections are created internally")

    def __setattr__(self, name: str, _value: object) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    def __repr__(self) -> str:
        return (
            "SingleSkuPilotBindingSelection("
            "bound_product_count=1, bound_size_count=6, "
            "selected_size_count=1, blocked_size_count=5, "
            "wb_assigned_count=0, wb_unassigned_count=1, "
            "render_execution_allowed_count=0, "
            "release_execution_allowed_count=0)"
        )


SELECTOR_VERSION = "1.0"
SELECTOR_STATUS = "ONE_EXACT_SKU_MATRIX_BINDING_SELECTED_NO_WRITE"
# Direct USER_CONFIRMED authority:
# decisions/2026-08-11-one-exact-sku-pilot.md
PILOT_ARTWORK_ID = "1042"
PILOT_SIZE_CM = (28, 35)
ACCEPTED_VERTICAL_SIZES_CM = (
    (28, 35),
    (35, 44),
    (44, 55),
    (55, 70),
    (80, 100),
    (100, 120),
)

REQUEST_INVALID = "SB001_REQUEST_INVALID"
MATRIX_AUTHORITY_INVALID = "SB002_MATRIX_AUTHORITY_INVALID"
EXACT_RECORD_UNAVAILABLE = "SB003_EXACT_RECORD_UNAVAILABLE"
BOUND_PRODUCT_INVALID = "SB004_BOUND_PRODUCT_INVALID"
INTERNAL_INVARIANT_FAILED = "SB005_INTERNAL_INVARIANT_FAILED"

_SELECTION_CAPABILITY = object()


def _error(code: str) -> SingleSkuPilotBindingError:
    return SingleSkuPilotBindingError(code)


def _new_selection(
    *,
    physical_format_plan: data_authority.PhysicalFormatPlan,
    wb_assigned_count: int,
) -> SingleSkuPilotBindingSelection:
    result = object.__new__(SingleSkuPilotBindingSelection)
    object.__setattr__(result, "_physical_format_plan", physical_format_plan)
    object.__setattr__(result, "_wb_assigned_count", wb_assigned_count)
    object.__setattr__(result, "_capability", _SELECTION_CAPABILITY)
    return result


def select_single_sku_pilot_binding(
    *,
    artwork_id: object,
    size_cm: object,
) -> SingleSkuPilotBindingSelection:
    """Select one exact bound matrix record without workbook or profile I/O."""

    if (
        type(artwork_id) is not str
        or artwork_id == ""
        or artwork_id.isspace()
        or type(size_cm) is not tuple
        or len(size_cm) != 2
        or any(type(part) is not int or part <= 0 for part in size_cm)
    ):
        raise _error(REQUEST_INVALID)
    requested_size = (size_cm[0], size_cm[1])
    if artwork_id != PILOT_ARTWORK_ID or requested_size != PILOT_SIZE_CM:
        raise _error(EXACT_RECORD_UNAVAILABLE)

    try:
        matrix = binding_applier._load_accepted_matrix(
            binding_applier.ACCEPTED_MATRIX_PATH
        )
        upload_records, wb_by_article = binding_applier._matrix_authoritative_records(
            matrix
        )
        bindings = binding_applier._build_bindings(
            matrix,
            upload_records,
            wb_by_article,
        )
    except (binding_runtime.BindingSafetyError, OSError, RuntimeError, ValueError):
        raise _error(MATRIX_AUTHORITY_INVALID) from None

    exact_bindings = [
        binding
        for key, binding in bindings.items()
        if type(key) is int
        and str(key) == PILOT_ARTWORK_ID
        and type(binding) is dict
    ]
    if len(exact_bindings) != 1:
        raise _error(EXACT_RECORD_UNAVAILABLE)
    binding = exact_bindings[0]
    variants = binding.get("variants")
    if type(variants) is not list:
        raise _error(MATRIX_AUTHORITY_INVALID)
    selected_variants = [
        variant
        for variant in variants
        if type(variant) is dict
        and (variant.get("width_cm"), variant.get("height_cm")) == requested_size
    ]
    if len(selected_variants) != 1:
        raise _error(EXACT_RECORD_UNAVAILABLE)
    selected_variant = selected_variants[0]
    seller_article = selected_variant.get("seller_article")
    if type(seller_article) is not str or seller_article == "" or seller_article.isspace():
        raise _error(MATRIX_AUTHORITY_INVALID)

    try:
        product = binding_applier._build_bound_product_record(
            {"seller_article": seller_article},
            binding,
            catalog_key=PILOT_ARTWORK_ID,
        )
        catalog = {
            "default": {"available_sizes": [], "size_variants": []},
            "artworks": {PILOT_ARTWORK_ID: product},
        }
        data_authority.validate_product_catalog(catalog)
        physical = data_authority.plan_physical_format(
            product,
            artwork_id=PILOT_ARTWORK_ID,
        )
    except (
        binding_runtime.BindingSafetyError,
        data_authority.DataAuthorityError,
        OSError,
        RuntimeError,
        ValueError,
    ):
        raise _error(BOUND_PRODUCT_INVALID) from None
    if (
        physical.format_code != "VERTICAL"
        or physical.artwork_id != PILOT_ARTWORK_ID
        or physical.sizes_cm != ACCEPTED_VERTICAL_SIZES_CM
        or physical.selected_size_cm != PILOT_SIZE_CM
        or physical.release_execution_allowed is not False
    ):
        raise _error(BOUND_PRODUCT_INVALID)

    wb_article = product.get("wb_article")
    barcode = product.get("barcode")
    if wb_article is not None or barcode is not None:
        raise _error(BOUND_PRODUCT_INVALID)
    return validate_single_sku_pilot_binding_selection(
        _new_selection(
            physical_format_plan=physical,
            wb_assigned_count=0,
        )
    )


def validate_single_sku_pilot_binding_selection(
    value: object,
) -> SingleSkuPilotBindingSelection:
    """Revalidate the opaque capability before an in-process consumer uses it."""

    if type(value) is not SingleSkuPilotBindingSelection:
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        capability = object.__getattribute__(value, "_capability")
        wb_assigned_count = object.__getattribute__(value, "_wb_assigned_count")
        physical_format_plan = object.__getattribute__(
            value,
            "_physical_format_plan",
        )
    except (AttributeError, TypeError):
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if (
        capability is not _SELECTION_CAPABILITY
        or type(wb_assigned_count) is not int
        or wb_assigned_count != 0
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    try:
        physical = data_authority.validate_physical_format_plan(
            physical_format_plan
        )
    except data_authority.DataAuthorityError:
        raise _error(INTERNAL_INVARIANT_FAILED) from None
    if (
        physical.format_code != "VERTICAL"
        or physical.artwork_id != PILOT_ARTWORK_ID
        or physical.sizes_cm != ACCEPTED_VERTICAL_SIZES_CM
        or physical.selected_size_cm != PILOT_SIZE_CM
        or physical.release_execution_allowed is not False
    ):
        raise _error(INTERNAL_INVARIANT_FAILED)
    return value


def selected_physical_format_plan(
    value: object,
) -> data_authority.PhysicalFormatPlan:
    """Return the validated in-memory authority to the no-render preflight only."""

    selected = validate_single_sku_pilot_binding_selection(value)
    return data_authority.validate_physical_format_plan(
        selected._physical_format_plan
    )


def safe_single_sku_binding_summary(value: object) -> dict[str, object]:
    """Return fixed status and counts only; never return raw binding identity."""

    selected = validate_single_sku_pilot_binding_selection(value)
    return {
        "version": SELECTOR_VERSION,
        "status": SELECTOR_STATUS,
        "bound_product_count": 1,
        "bound_size_count": 6,
        "selected_size_count": 1,
        "blocked_size_count": 5,
        "wb_assigned_count": 0,
        "wb_unassigned_count": 1,
        "render_execution_allowed_count": 0,
        "package_execution_allowed_count": 0,
        "wb_action_allowed_count": 0,
        "release_execution_allowed_count": 0,
    }
