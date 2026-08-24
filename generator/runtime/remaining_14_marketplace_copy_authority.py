"""Pure authority for the owner-approved working copy v1 of 14 Artworks.

The module performs no I/O and grants no execution capability.  It converts
one exact approval plus the exact approved candidate into one immutable
per-Product plan only after current Product/SKU facts already match.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


VERSION = "1.0"
APPROVAL_SCHEMA = "hmos.remaining-14-marketplace-copy-approval.v1"
APPROVAL_STATUS = "USER_CONFIRMED_WORKING_V1"
CANDIDATE_SCHEMA = "hmos.marketplace-copy-owner-review.v1"
CANDIDATE_STATUS = "DRAFT_OWNER_REVIEW_REQUIRED"
PLAN_STATUS = "APPROVED_WORKING_COPY_V1_NO_EXECUTION"
EXPECTED_CANDIDATE_SHA256 = (
    "1f9e755befa0e268a48746fab2e90825ea50f801b931e6c799588aa108356d94"
)
EXPECTED_CANDIDATE_SEMANTIC_SHA256 = (
    "e0941ab2dcb8ed721a503256ed44cf495a576fcc1b62e128528b3525a16bfedb"
)
EXPECTED_DECISION_SHA256 = (
    "845368b5ea89cb39a5273ad9f9a5f1a90d0b243a74375efe16c80f8c14897afb"
)
WB_PICTURE_DICTIONARY_SHA256 = (
    "6539c91cdf662c6d3709107dbb2d0b087477d605577b860b4b198b02913bcf79"
)
EXPECTED_PRODUCT_DATA_SHA256 = (
    "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
)
EXPECTED_REGISTRY_SHA256 = (
    "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
)
EXPECTED_ARTWORK_IDS = (
    "518",
    "510",
    "525",
    "512",
    "966",
    "1101",
    "2008",
    "1136",
    "396",
    "598",
    "1048",
    "1047",
    "1050",
    "1043",
)
SIZES = ("28×35", "35×44", "44×55", "55×70", "80×100", "100×120")
SEO_GROUP_A = (
    "картина на стену для интерьера",
    "картина на стену",
    "картина на холсте",
)
ALLOWED_WB_PICTURE_VALUES = frozenset(
    {"животные", "люди", "портрет", "цветы и растения", "города и страны"}
)
EXPECTED_CATEGORY_RESOLUTIONS = {"518": "Животные", "525": "Животные"}
HERO_TITLE = "Интерьерная картина"
PLAN_PAYLOAD_FIELDS = frozenset(
    {
        "version",
        "status",
        "artwork_id",
        "selected_size",
        "seller_articles",
        "hero_title",
        "primary_title",
        "alternative_title",
        "main_category",
        "exact_plot",
        "wb_picture_value",
        "rooms",
        "seo_group_a",
        "seo_group_c",
        "seo_group_d",
        "description_template",
        "description",
        "marketplace_names",
        "candidate_sha256",
        "decision_sha256",
        "wb_picture_dictionary_sha256",
        "active_configuration_changed",
        "source_pixel_read_allowed",
        "decode_execution_allowed",
        "preview_execution_allowed",
        "render_execution_allowed",
        "fast_workers_allowed",
        "mobile_output_allowed",
        "wb_action_allowed",
        "release_execution_allowed",
        "publication_allowed",
        "network_upload_allowed",
        "push_allowed",
    }
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ARTWORK = re.compile(r"^[1-9][0-9]{0,8}$")


class Remaining14MarketplaceCopyAuthorityError(ValueError):
    """One fixed-code failure for malformed or drifted working-copy authority."""

    def __init__(self, code: str = "R14MCA001_WORKING_COPY_AUTHORITY_INVALID") -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class Remaining14MarketplaceCopyPlan:
    version: str
    status: str
    artwork_id: str
    selected_size: str
    seller_articles: tuple[tuple[str, str], ...]
    hero_title: str
    primary_title: str
    alternative_title: str
    main_category: str
    exact_plot: str
    wb_picture_value: str
    rooms: tuple[str, ...]
    seo_group_a: tuple[str, ...]
    seo_group_c: tuple[str, ...]
    seo_group_d: tuple[str, ...]
    description_template: str
    description: str
    marketplace_names: tuple[tuple[str, str], ...]
    candidate_sha256: str
    decision_sha256: str
    wb_picture_dictionary_sha256: str
    active_configuration_changed: bool
    source_pixel_read_allowed: bool
    decode_execution_allowed: bool
    preview_execution_allowed: bool
    render_execution_allowed: bool
    fast_workers_allowed: bool
    mobile_output_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    publication_allowed: bool
    network_upload_allowed: bool
    push_allowed: bool
    _commitment_sha256: str


def _error() -> Remaining14MarketplaceCopyAuthorityError:
    return Remaining14MarketplaceCopyAuthorityError()


def _text(value: object, maximum: int) -> str:
    if (
        type(value) is not str
        or not value
        or value != value.strip()
        or len(value) > maximum
        or not value.isprintable()
        or "\n" in value
        or "\r" in value
    ):
        raise _error()
    return value


def _digest(value: object) -> str:
    if type(value) is not str or _HEX64.fullmatch(value) is None:
        raise _error()
    return value


def _text_tuple(value: object, *, maximum: int, minimum_count: int = 1) -> tuple[str, ...]:
    if type(value) is not list or len(value) < minimum_count:
        raise _error()
    result = tuple(_text(item, maximum) for item in value)
    if len(set(result)) != len(result):
        raise _error()
    return result


def _plan_payload(plan: Remaining14MarketplaceCopyPlan) -> dict[str, object]:
    return {
        "version": plan.version,
        "status": plan.status,
        "artwork_id": plan.artwork_id,
        "selected_size": plan.selected_size,
        "seller_articles": [list(item) for item in plan.seller_articles],
        "hero_title": plan.hero_title,
        "primary_title": plan.primary_title,
        "alternative_title": plan.alternative_title,
        "main_category": plan.main_category,
        "exact_plot": plan.exact_plot,
        "wb_picture_value": plan.wb_picture_value,
        "rooms": list(plan.rooms),
        "seo_group_a": list(plan.seo_group_a),
        "seo_group_c": list(plan.seo_group_c),
        "seo_group_d": list(plan.seo_group_d),
        "description_template": plan.description_template,
        "description": plan.description,
        "marketplace_names": [list(item) for item in plan.marketplace_names],
        "candidate_sha256": plan.candidate_sha256,
        "decision_sha256": plan.decision_sha256,
        "wb_picture_dictionary_sha256": plan.wb_picture_dictionary_sha256,
        "active_configuration_changed": plan.active_configuration_changed,
        "source_pixel_read_allowed": plan.source_pixel_read_allowed,
        "decode_execution_allowed": plan.decode_execution_allowed,
        "preview_execution_allowed": plan.preview_execution_allowed,
        "render_execution_allowed": plan.render_execution_allowed,
        "fast_workers_allowed": plan.fast_workers_allowed,
        "mobile_output_allowed": plan.mobile_output_allowed,
        "wb_action_allowed": plan.wb_action_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
        "publication_allowed": plan.publication_allowed,
        "network_upload_allowed": plan.network_upload_allowed,
        "push_allowed": plan.push_allowed,
    }


def _commitment(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def _approval_authority(approval: dict[str, object]) -> dict[str, object]:
    if set(approval) != {
        "schema",
        "version",
        "status",
        "date",
        "authority",
        "artwork_ids",
        "explicit_category_resolutions",
        "scope",
    }:
        raise _error()
    authority = approval.get("authority")
    scope = approval.get("scope")
    if (
        approval.get("schema") != APPROVAL_SCHEMA
        or approval.get("version") != VERSION
        or approval.get("status") != APPROVAL_STATUS
        or approval.get("date") != "2026-08-24"
        or approval.get("artwork_ids") != list(EXPECTED_ARTWORK_IDS)
        or approval.get("explicit_category_resolutions")
        != EXPECTED_CATEGORY_RESOLUTIONS
        or type(authority) is not dict
        or set(authority) != {
            "user_confirmed",
            "working_version",
            "later_owner_supersession_allowed",
            "approved_candidate",
            "decision",
            "wb_picture_dictionary_sha256",
            "product_data",
            "approved_registry",
        }
        or authority.get("user_confirmed") is not True
        or authority.get("working_version") != "1"
        or authority.get("later_owner_supersession_allowed") is not True
        or type(scope) is not dict
        or scope
        != {
            "active_configuration_change_authorized": True,
            "candidate_file_may_be_consumed_only_through_this_approval": True,
            "source_pixel_read_allowed": False,
            "decode_execution_allowed": False,
            "preview_execution_allowed": False,
            "render_execution_allowed": False,
            "fast_workers_allowed": False,
            "mobile_output_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "publication_allowed": False,
            "network_upload_allowed": False,
            "push_allowed": False,
        }
    ):
        raise _error()
    expected_files = {
        "approved_candidate": (
            "pipeline/remaining_14_marketplace_copy_owner_review_v1.json",
            EXPECTED_CANDIDATE_SHA256,
        ),
        "decision": (
            "decisions/2026-08-24-remaining-14-marketplace-copy-working-v1-activation.md",
            EXPECTED_DECISION_SHA256,
        ),
        "product_data": (
            "generator/runtime/product_data.local.json",
            EXPECTED_PRODUCT_DATA_SHA256,
        ),
        "approved_registry": (
            "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx",
            EXPECTED_REGISTRY_SHA256,
        ),
    }
    for field, (path, sha256) in expected_files.items():
        item = authority.get(field)
        if (
            type(item) is not dict
            or item != {"path": path, "sha256": sha256}
        ):
            raise _error()
    if authority.get("wb_picture_dictionary_sha256") != WB_PICTURE_DICTIONARY_SHA256:
        raise _error()
    return authority


def _candidate_record(candidate: dict[str, object], artwork_id: str) -> dict[str, object]:
    semantic_sha256 = hashlib.sha256(
        json.dumps(
            candidate,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("ascii")
    ).hexdigest()
    if (
        semantic_sha256 != EXPECTED_CANDIDATE_SEMANTIC_SHA256
        or
        set(candidate) != {
            "schema",
            "status",
            "recorded_on",
            "scope",
            "authority_boundary",
            "common_product_facts",
            "seo_baseline",
            "records",
            "source_evidence",
            "review_artifact",
            "checks",
            "prohibited_actions",
        }
        or candidate.get("schema") != CANDIDATE_SCHEMA
        or candidate.get("status") != CANDIDATE_STATUS
        or candidate.get("recorded_on") != "2026-08-23"
        or candidate.get("scope", {}).get("artwork_ids")
        != list(EXPECTED_ARTWORK_IDS)
        or candidate.get("scope", {}).get("sizes")
        != [size.replace("×", "х") for size in SIZES]
        or candidate.get("authority_boundary", {}).get(
            "generator_may_consume_this_file"
        )
        is not False
        or candidate.get("authority_boundary", {}).get(
            "requires_product_owner_approval"
        )
        is not True
        or candidate.get("seo_baseline", {}).get("group_a") != list(SEO_GROUP_A)
        or candidate.get("checks", {}).get("artwork_count") != 14
        or candidate.get("checks", {}).get("seller_article_count") != 84
    ):
        raise _error()
    records = candidate.get("records")
    if type(records) is not list or len(records) != 14:
        raise _error()
    matches = [
        record
        for record in records
        if type(record) is dict and record.get("artwork_id") == artwork_id
    ]
    if len(matches) != 1:
        raise _error()
    record = matches[0]
    if set(record) != {
        "artwork_id",
        "internal_name",
        "candidate_short_title",
        "alternative_title",
        "candidate_main_category",
        "legacy_main_category",
        "legacy_group",
        "candidate_exact_plot",
        "candidate_wb_picture",
        "candidate_rooms",
        "candidate_group_c",
        "candidate_group_d",
        "candidate_description",
        "review_flags",
    }:
        raise _error()
    if artwork_id in EXPECTED_CATEGORY_RESOLUTIONS and record.get(
        "candidate_main_category"
    ) != EXPECTED_CATEGORY_RESOLUTIONS[artwork_id]:
        raise _error()
    return record


def _verified_seller_articles(product: dict[str, object], artwork_id: str) -> tuple[tuple[str, str], ...]:
    variants = product.get("size_variants")
    if type(variants) is not list or len(variants) != 6:
        raise _error()
    result: list[tuple[str, str]] = []
    for size in SIZES:
        matches = [
            item
            for item in variants
            if type(item) is dict and item.get("size") == size
        ]
        if len(matches) != 1 or matches[0].get("verified") is not True:
            raise _error()
        article = _text(matches[0].get("seller_article"), 120)
        if article != f"КИ{artwork_id}({size.replace('×', 'х')})":
            raise _error()
        result.append((size, article))
    statuses = product.get("slide06_status_by_seller_article")
    expected_statuses = {
        article: f"Артикул продавца: {article}" for _, article in result
    }
    if statuses != expected_statuses:
        raise _error()
    return tuple(result)


def validate_remaining_14_marketplace_copy_plan(
    plan: object,
) -> Remaining14MarketplaceCopyPlan:
    try:
        action_fields = (
            "source_pixel_read_allowed",
            "decode_execution_allowed",
            "preview_execution_allowed",
            "render_execution_allowed",
            "fast_workers_allowed",
            "mobile_output_allowed",
            "wb_action_allowed",
            "release_execution_allowed",
            "publication_allowed",
            "network_upload_allowed",
            "push_allowed",
        )
        valid = (
            type(plan) is Remaining14MarketplaceCopyPlan
            and plan.version == VERSION
            and plan.status == PLAN_STATUS
            and plan.artwork_id in EXPECTED_ARTWORK_IDS
            and _ARTWORK.fullmatch(plan.artwork_id) is not None
            and plan.selected_size in SIZES
            and tuple(size for size, _ in plan.seller_articles) == SIZES
            and len({article for _, article in plan.seller_articles}) == 6
            and plan.hero_title == HERO_TITLE
            and _text(plan.primary_title, 40) == plan.primary_title
            and _text(plan.alternative_title, 60) == plan.alternative_title
            and _text(plan.main_category, 60) == plan.main_category
            and _text(plan.exact_plot, 160) == plan.exact_plot
            and plan.wb_picture_value in ALLOWED_WB_PICTURE_VALUES
            and len(plan.rooms) >= 1
            and plan.seo_group_a == SEO_GROUP_A
            and len(plan.seo_group_c) >= 1
            and len(plan.seo_group_d) >= 1
            and plan.description_template.count("<SIZE>") == 1
            and plan.description
            == plan.description_template.replace("<SIZE>", plan.selected_size)
            and tuple(size for size, _ in plan.marketplace_names) == SIZES
            and all(
                name
                == f"Картина на стену {plan.primary_title} на холсте {size} см"
                and len(name) <= 60
                for size, name in plan.marketplace_names
            )
            and plan.candidate_sha256 == EXPECTED_CANDIDATE_SHA256
            and plan.decision_sha256 == EXPECTED_DECISION_SHA256
            and plan.wb_picture_dictionary_sha256
            == WB_PICTURE_DICTIONARY_SHA256
            and plan.active_configuration_changed is True
            and all(getattr(plan, field) is False for field in action_fields)
            and _digest(plan._commitment_sha256) == plan._commitment_sha256
            and plan._commitment_sha256 == _commitment(_plan_payload(plan))
        )
    except Remaining14MarketplaceCopyAuthorityError:
        valid = False
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return plan


def prepare_remaining_14_marketplace_copy_plan(
    approval: object,
    candidate: object,
    product: object,
) -> Remaining14MarketplaceCopyPlan:
    """Bind exact approved candidate copy to one already verified Product."""

    try:
        if type(approval) is not dict or type(candidate) is not dict or type(product) is not dict:
            raise _error()
        authority = _approval_authority(approval)
        artwork_id = product.get("artwork_id")
        selected_size = product.get("selected_size")
        if artwork_id not in EXPECTED_ARTWORK_IDS or selected_size not in SIZES:
            raise _error()
        if (
            product.get("material_claims_authorized") is not True
            or product.get("package_contents_authorized") is not True
            or any(
                product.get(field) is not True
                for field in (
                    "canvas_feature_verified",
                    "stretch_feature_verified",
                    "print_feature_verified",
                    "mounting_feature_verified",
                )
            )
        ):
            raise _error()
        record = _candidate_record(candidate, artwork_id)
        seller_articles = _verified_seller_articles(product, artwork_id)
        primary_title = _text(record.get("candidate_short_title"), 40)
        description_template = _text(record.get("candidate_description"), 1200)
        values = {
            "version": VERSION,
            "status": PLAN_STATUS,
            "artwork_id": artwork_id,
            "selected_size": selected_size,
            "seller_articles": seller_articles,
            "hero_title": HERO_TITLE,
            "primary_title": primary_title,
            "alternative_title": _text(record.get("alternative_title"), 60),
            "main_category": _text(record.get("candidate_main_category"), 60),
            "exact_plot": _text(record.get("candidate_exact_plot"), 160),
            "wb_picture_value": _text(record.get("candidate_wb_picture"), 80),
            "rooms": _text_tuple(record.get("candidate_rooms"), maximum=60),
            "seo_group_a": SEO_GROUP_A,
            "seo_group_c": _text_tuple(record.get("candidate_group_c"), maximum=120),
            "seo_group_d": _text_tuple(record.get("candidate_group_d"), maximum=120),
            "description_template": description_template,
            "description": description_template.replace("<SIZE>", selected_size),
            "marketplace_names": tuple(
                (
                    size,
                    f"Картина на стену {primary_title} на холсте {size} см",
                )
                for size in SIZES
            ),
            "candidate_sha256": _digest(
                authority["approved_candidate"]["sha256"]
            ),
            "decision_sha256": _digest(authority["decision"]["sha256"]),
            "wb_picture_dictionary_sha256": _digest(
                authority["wb_picture_dictionary_sha256"]
            ),
            "active_configuration_changed": True,
            "source_pixel_read_allowed": False,
            "decode_execution_allowed": False,
            "preview_execution_allowed": False,
            "render_execution_allowed": False,
            "fast_workers_allowed": False,
            "mobile_output_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "publication_allowed": False,
            "network_upload_allowed": False,
            "push_allowed": False,
        }
        provisional = Remaining14MarketplaceCopyPlan(
            **values,
            _commitment_sha256="0" * 64,
        )
        plan = Remaining14MarketplaceCopyPlan(
            **values,
            _commitment_sha256=_commitment(_plan_payload(provisional)),
        )
        return validate_remaining_14_marketplace_copy_plan(plan)
    except Remaining14MarketplaceCopyAuthorityError:
        raise
    except Exception:
        raise _error() from None


def serialize_remaining_14_marketplace_copy_plan(
    plan: object,
) -> dict[str, object]:
    validated = validate_remaining_14_marketplace_copy_plan(plan)
    return {
        **_plan_payload(validated),
        "_commitment_sha256": validated._commitment_sha256,
    }


def deserialize_remaining_14_marketplace_copy_plan(
    payload: object,
) -> Remaining14MarketplaceCopyPlan:
    try:
        if type(payload) is not dict or set(payload) != (
            PLAN_PAYLOAD_FIELDS | {"_commitment_sha256"}
        ):
            raise _error()
        values = dict(payload)
        values["seller_articles"] = tuple(
            tuple(item) for item in values["seller_articles"]
        )
        values["rooms"] = tuple(values["rooms"])
        values["seo_group_a"] = tuple(values["seo_group_a"])
        values["seo_group_c"] = tuple(values["seo_group_c"])
        values["seo_group_d"] = tuple(values["seo_group_d"])
        values["marketplace_names"] = tuple(
            tuple(item) for item in values["marketplace_names"]
        )
        return validate_remaining_14_marketplace_copy_plan(
            Remaining14MarketplaceCopyPlan(**values)
        )
    except Remaining14MarketplaceCopyAuthorityError:
        raise
    except Exception:
        raise _error() from None


def validate_applied_remaining_14_marketplace_copy(product: object) -> None:
    """Revalidate the serialized plan and every attached visible/content field."""

    try:
        if type(product) is not dict:
            raise _error()
        plan = deserialize_remaining_14_marketplace_copy_plan(
            product.get("remaining_14_marketplace_copy_plan")
        )
        names = dict(plan.marketplace_names)
        articles = dict(plan.seller_articles)
        expected_statuses = {
            article: f"Артикул продавца: {article}"
            for article in articles.values()
        }
        valid = (
            product.get("artwork_id") == plan.artwork_id
            and product.get("selected_size") == plan.selected_size
            and product.get("hero_title") == plan.hero_title
            and product.get("hero_subtitle") == plan.primary_title
            and product.get("marketplace_name") == names[plan.selected_size]
            and product.get("marketplace_names_by_size") == names
            and product.get("artwork_title") == plan.primary_title
            and product.get("alternative_title") == plan.alternative_title
            and product.get("main_category") == plan.main_category
            and product.get("exact_plot") == plan.exact_plot
            and product.get("wb_picture_value") == plan.wb_picture_value
            and product.get("seo_rooms") == list(plan.rooms)
            and product.get("seo_group_a") == list(plan.seo_group_a)
            and product.get("seo_group_c") == list(plan.seo_group_c)
            and product.get("seo_group_d") == list(plan.seo_group_d)
            and product.get("seo_description_template")
            == plan.description_template
            and product.get("seo_description") == plan.description
            and product.get("slide06_status_by_seller_article")
            == expected_statuses
            and product.get("marketplace_copy_authorized") is True
            and product.get("marketplace_copy_working_version") == "1"
            and product.get("remaining_14_marketplace_copy_authorized") is True
            and product.get("material_claims_authorized") is True
            and product.get("package_contents_authorized") is True
        )
    except Exception:
        valid = False
    if not valid:
        raise _error()


def safe_remaining_14_marketplace_copy_summary(
    plan: object,
) -> dict[str, object]:
    validated = validate_remaining_14_marketplace_copy_plan(plan)
    return {
        "status": validated.status,
        "artwork_id": validated.artwork_id,
        "selected_size": validated.selected_size,
        "seller_article_count": len(validated.seller_articles),
        "marketplace_name_count": len(validated.marketplace_names),
        "maximum_marketplace_name_length": max(
            len(name) for _, name in validated.marketplace_names
        ),
        "working_version": "1",
        "active_configuration_changed": True,
        "preview_execution_allowed": False,
        "render_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "publication_allowed": False,
        "push_allowed": False,
    }
