"""Pure fail-closed authority contract for approved marketplace copy.

The module performs no I/O.  The active generator may pass it one byte-pinned
approval and one already verified Product/SKU fact set, but the returned plan
never authorizes rendering or an external action.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


VERSION = "1.0"
SCHEMA = "hmos.marketplace-copy-approval.v1"
STATUS = "USER_CONFIRMED"
PLAN_STATUS = "APPROVED_COPY_PLAN_NO_EXECUTION"
EXPECTED_CANDIDATE_SHA256 = (
    "7aec87b460e6b8ddeef8e12a07b1b8fbb123db06d1eaad32993feffa6839e858"
)
EXPECTED_DECISION_SHA256 = (
    "7c75dc0ab62eb1940509577bcca6b3a913b3b67eade9523f30aa72bd3881a627"
)
WB_PICTURE_DICTIONARY_SHA256 = (
    "6539c91cdf662c6d3709107dbb2d0b087477d605577b860b4b198b02913bcf79"
)
WB_PICTURE_VALUES = frozenset(
    {
        "абстракция",
        "аниме",
        "арт",
        "архитектура",
        "города и страны",
        "графика",
        "детский",
        "динозавры",
        "еда и напитки",
        "животные",
        "интерьеры",
        "карты",
        "карты игральные",
        "кино",
        "коллаж",
        "комиксы",
        "компьютерные игры",
        "космос",
        "люди",
        "морская тематика",
        "музыка",
        "мультфильмы и сказки",
        "надпись",
        "насекомые",
        "натюрморт",
        "пейзаж",
        "подводный мир",
        "портрет",
        "праздники",
        "птицы",
        "путешествия",
        "религия",
        "рептилии",
        "ретро",
        "спорт",
        "транспорт",
        "фотография",
        "фэнтези",
        "цветы и растения",
        "юмор",
    }
)
REQUIRED_FEATURE_FIELDS = (
    ("canvas_feature", "canvas_feature_verified"),
    ("stretch_feature", "stretch_feature_verified"),
    ("print_feature", "print_feature_verified"),
    ("mounting_feature", "mounting_feature_verified"),
)
PLAN_PAYLOAD_FIELDS = frozenset(
    {
        "version",
        "status",
        "artwork_id",
        "selected_size",
        "seller_article",
        "hero_title",
        "hero_subtitle",
        "marketplace_name",
        "wb_picture_value",
        "feature_labels",
        "gift_title",
        "slide06_status",
        "candidate_sha256",
        "decision_sha256",
        "wb_picture_dictionary_sha256",
        "active_configuration_changed",
        "preview_execution_allowed",
        "render_execution_allowed",
        "fast_workers_allowed",
        "wb_action_allowed",
        "release_execution_allowed",
        "publication_allowed",
        "push_allowed",
    }
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_SIZE = re.compile(r"^[1-9][0-9]{0,2}×[1-9][0-9]{0,2}$")
_ARTWORK = re.compile(r"^[1-9][0-9]{0,8}$")


class MarketplaceCopyAuthorityError(ValueError):
    """One fixed-code failure for malformed or unverified copy authority."""

    def __init__(self, code: str = "MCA001_COPY_AUTHORITY_INVALID") -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class MarketplaceCopyPlan:
    version: str
    status: str
    artwork_id: str
    selected_size: str
    seller_article: str
    hero_title: str
    hero_subtitle: str
    marketplace_name: str
    wb_picture_value: str
    feature_labels: tuple[str, ...]
    gift_title: str
    slide06_status: str
    candidate_sha256: str
    decision_sha256: str
    wb_picture_dictionary_sha256: str
    active_configuration_changed: bool
    preview_execution_allowed: bool
    render_execution_allowed: bool
    fast_workers_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    publication_allowed: bool
    push_allowed: bool
    _commitment_sha256: str


def _error() -> MarketplaceCopyAuthorityError:
    return MarketplaceCopyAuthorityError()


def _exact_text(value: object, *, maximum: int) -> str:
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
    normalized = " ".join(value.casefold().replace("ё", "е").split())
    if normalized in {
        "-",
        "—",
        "уточняется",
        "название уточняется",
        "характеристики уточняются",
        "материалы уточняются",
        "нет данных",
    }:
        raise _error()
    return value


def _exact_digest(value: object) -> str:
    if type(value) is not str or _HEX64.fullmatch(value) is None:
        raise _error()
    return value


def _payload(plan: MarketplaceCopyPlan) -> dict[str, object]:
    return {
        "version": plan.version,
        "status": plan.status,
        "artwork_id": plan.artwork_id,
        "selected_size": plan.selected_size,
        "seller_article": plan.seller_article,
        "hero_title": plan.hero_title,
        "hero_subtitle": plan.hero_subtitle,
        "marketplace_name": plan.marketplace_name,
        "wb_picture_value": plan.wb_picture_value,
        "feature_labels": list(plan.feature_labels),
        "gift_title": plan.gift_title,
        "slide06_status": plan.slide06_status,
        "candidate_sha256": plan.candidate_sha256,
        "decision_sha256": plan.decision_sha256,
        "wb_picture_dictionary_sha256": plan.wb_picture_dictionary_sha256,
        "active_configuration_changed": plan.active_configuration_changed,
        "preview_execution_allowed": plan.preview_execution_allowed,
        "render_execution_allowed": plan.render_execution_allowed,
        "fast_workers_allowed": plan.fast_workers_allowed,
        "wb_action_allowed": plan.wb_action_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
        "publication_allowed": plan.publication_allowed,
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


def _selected_variant(product: dict[str, object], selected_size: str) -> dict[str, object]:
    variants = product.get("size_variants")
    if type(variants) is not list or len(variants) != 6:
        raise _error()
    matches = [
        item
        for item in variants
        if type(item) is dict and item.get("size") == selected_size
    ]
    if len(matches) != 1:
        raise _error()
    variant = matches[0]
    if variant.get("verified") is not True:
        raise _error()
    return variant


def _verified_feature_labels(product: dict[str, object]) -> tuple[str, ...]:
    if product.get("material_claims_authorized") is not True:
        raise _error()
    labels: list[str] = []
    for value_field, verified_field in REQUIRED_FEATURE_FIELDS:
        if product.get(verified_field) is not True:
            raise _error()
        labels.append(_exact_text(product.get(value_field), maximum=80))
    if len(set(labels)) != len(labels):
        raise _error()
    return tuple(labels)


def validate_marketplace_copy_plan(plan: object) -> MarketplaceCopyPlan:
    try:
        valid = (
            type(plan) is MarketplaceCopyPlan
            and plan.version == VERSION
            and plan.status == PLAN_STATUS
            and _ARTWORK.fullmatch(plan.artwork_id) is not None
            and _SIZE.fullmatch(plan.selected_size) is not None
            and _exact_text(plan.seller_article, maximum=120) == plan.seller_article
            and _exact_text(plan.hero_title, maximum=80) == plan.hero_title
            and _exact_text(plan.hero_subtitle, maximum=80) == plan.hero_subtitle
            and _exact_text(plan.marketplace_name, maximum=60) == plan.marketplace_name
            and plan.wb_picture_value in WB_PICTURE_VALUES
            and type(plan.feature_labels) is tuple
            and len(plan.feature_labels) == 4
            and len(set(plan.feature_labels)) == 4
            and all(_exact_text(value, maximum=80) == value for value in plan.feature_labels)
            and plan.gift_title == "Подарок"
            and plan.slide06_status == f"Артикул продавца: {plan.seller_article}"
            and _exact_digest(plan.candidate_sha256) == plan.candidate_sha256
            and plan.candidate_sha256 == EXPECTED_CANDIDATE_SHA256
            and _exact_digest(plan.decision_sha256) == plan.decision_sha256
            and plan.decision_sha256 == EXPECTED_DECISION_SHA256
            and plan.wb_picture_dictionary_sha256 == WB_PICTURE_DICTIONARY_SHA256
            and all(
                getattr(plan, field) is False
                for field in (
                    "active_configuration_changed",
                    "preview_execution_allowed",
                    "render_execution_allowed",
                    "fast_workers_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "publication_allowed",
                    "push_allowed",
                )
            )
            and _exact_digest(plan._commitment_sha256) == plan._commitment_sha256
            and plan._commitment_sha256 == _commitment(_payload(plan))
        )
    except MarketplaceCopyAuthorityError:
        valid = False
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return plan


def prepare_marketplace_copy_plan(
    approval: object,
    product: object,
) -> MarketplaceCopyPlan:
    """Validate exact user-approved copy against verified Product/SKU facts."""

    try:
        if type(approval) is not dict or type(product) is not dict:
            raise _error()
        if set(approval) != {
            "schema",
            "version",
            "status",
            "artwork_id",
            "selected_size",
            "seller_article",
            "copy",
            "authority",
            "scope",
        }:
            raise _error()
        artwork_id = approval.get("artwork_id")
        selected_size = approval.get("selected_size")
        seller_article = approval.get("seller_article")
        copy = approval.get("copy")
        authority = approval.get("authority")
        scope = approval.get("scope")
        if (
            approval.get("schema") != SCHEMA
            or approval.get("version") != VERSION
            or approval.get("status") != STATUS
            or type(artwork_id) is not str
            or _ARTWORK.fullmatch(artwork_id) is None
            or type(selected_size) is not str
            or _SIZE.fullmatch(selected_size) is None
            or product.get("artwork_id") != artwork_id
            or product.get("selected_size") != selected_size
            or type(copy) is not dict
            or set(copy) != {
                "hero_title",
                "hero_subtitle",
                "marketplace_name",
                "wb_picture_value",
                "feature_labels",
                "gift_title",
                "slide06_status",
            }
            or type(authority) is not dict
            or set(authority) != {
                "user_confirmed",
                "candidate_sha256",
                "decision_sha256",
                "wb_picture_dictionary_sha256",
            }
            or authority.get("user_confirmed") is not True
            or type(scope) is not dict
            or not scope
            or set(scope.values()) != {False}
        ):
            raise _error()
        variant = _selected_variant(product, selected_size)
        if (
            type(seller_article) is not str
            or _exact_text(seller_article, maximum=120) != seller_article
            or variant.get("seller_article") != seller_article
        ):
            raise _error()
        verified_features = _verified_feature_labels(product)
        requested_features = copy.get("feature_labels")
        if type(requested_features) is not list or tuple(requested_features) != verified_features:
            raise _error()
        values = {
            "version": VERSION,
            "status": PLAN_STATUS,
            "artwork_id": artwork_id,
            "selected_size": selected_size,
            "seller_article": seller_article,
            "hero_title": _exact_text(copy.get("hero_title"), maximum=80),
            "hero_subtitle": _exact_text(copy.get("hero_subtitle"), maximum=80),
            "marketplace_name": _exact_text(copy.get("marketplace_name"), maximum=60),
            "wb_picture_value": _exact_text(copy.get("wb_picture_value"), maximum=80),
            "feature_labels": verified_features,
            "gift_title": _exact_text(copy.get("gift_title"), maximum=40),
            "slide06_status": _exact_text(copy.get("slide06_status"), maximum=180),
            "candidate_sha256": _exact_digest(authority.get("candidate_sha256")),
            "decision_sha256": _exact_digest(authority.get("decision_sha256")),
            "wb_picture_dictionary_sha256": _exact_digest(
                authority.get("wb_picture_dictionary_sha256")
            ),
            "active_configuration_changed": False,
            "preview_execution_allowed": False,
            "render_execution_allowed": False,
            "fast_workers_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "publication_allowed": False,
            "push_allowed": False,
        }
        provisional = MarketplaceCopyPlan(
            **values,
            _commitment_sha256="0" * 64,
        )
        plan = MarketplaceCopyPlan(
            **values,
            _commitment_sha256=_commitment(_payload(provisional)),
        )
        return validate_marketplace_copy_plan(plan)
    except MarketplaceCopyAuthorityError:
        raise
    except Exception:
        raise _error() from None


def safe_marketplace_copy_summary(plan: object) -> dict[str, object]:
    """Return a path-free, non-executable summary of one validated plan."""

    validated = validate_marketplace_copy_plan(plan)
    return {
        "status": validated.status,
        "artwork_id": validated.artwork_id,
        "selected_size": validated.selected_size,
        "seller_article_verified": True,
        "marketplace_name_length": len(validated.marketplace_name),
        "wb_picture_value_verified": True,
        "verified_feature_count": len(validated.feature_labels),
        "active_configuration_changed": False,
        "preview_execution_allowed": False,
        "render_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "publication_allowed": False,
        "push_allowed": False,
    }


def serialize_marketplace_copy_plan(plan: object) -> dict[str, object]:
    """Serialize one validated plan for a pure point-of-use recheck."""

    validated = validate_marketplace_copy_plan(plan)
    return {
        **_payload(validated),
        "_commitment_sha256": validated._commitment_sha256,
    }


def deserialize_marketplace_copy_plan(payload: object) -> MarketplaceCopyPlan:
    """Rebuild and validate an exact serialized plan without I/O."""

    try:
        if (
            type(payload) is not dict
            or set(payload) != set(PLAN_PAYLOAD_FIELDS) | {"_commitment_sha256"}
        ):
            raise _error()
        values = dict(payload)
        values["feature_labels"] = tuple(values.get("feature_labels", ()))
        return validate_marketplace_copy_plan(MarketplaceCopyPlan(**values))
    except MarketplaceCopyAuthorityError:
        raise
    except Exception:
        raise _error() from None
