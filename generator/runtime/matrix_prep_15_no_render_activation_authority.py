"""Pure authority for the exact no-render MATRIX_PREP_15 content activation."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json

import matrix_prep_15_registry_claim_bridge_request as claim_request_authority
import matrix_prep_15_seller_article_request as seller_request_authority


VERSION = "1.0"
SCHEMA = "hmos.matrix-prep-15-no-render-activation-approval.v1"
STATUS = "USER_CONFIRMED"
STAGE = "MATRIX_PREP_15"
APPROVAL_SHA256 = (
    "662ce9d1400f4185801a7fc952c6f1f44fc2c10fd8a0a96e44ee959626748508"
)
SELLER_PLAN_SCHEMA = "hmos.matrix-prep-15-seller-article-activation-plan.v1"
SELLER_PLAN_STATUS = "APPROVED_EXACT_SLIDE06_ARTICLES_NO_EXECUTION"
CLAIM_PLAN_SCHEMA = "hmos.matrix-prep-15-registry-claim-activation-plan.v1"
CLAIM_PLAN_STATUS = "APPROVED_EXACT_COMMON_CLAIMS_NO_EXECUTION"
EXPECTED_AUTHORITY = {
    "decision_path": (
        "decisions/2026-08-23-matrix-prep-15-no-render-content-activation.md"
    ),
    "decision_sha256": (
        "1ec4ac0b4b478e5745fb35d061dec151ad6f436f899fe8d8365816d0c1b4aa87"
    ),
    "seller_article_request_path": (
        "pipeline/matrix_prep_15_seller_articles_request_v1.json"
    ),
    "seller_article_request_sha256": (
        "ca72aa77bb0c7a5587c6f30d9474751883714f31d90a02a49714408f3a6b09e0"
    ),
    "registry_claim_bridge_request_path": (
        "pipeline/matrix_prep_15_registry_claim_bridge_request_v1.json"
    ),
    "registry_claim_bridge_request_sha256": (
        "d18848fce2e20a37f7309593a17b401636c9eaee2f1927c8b653e3461daf7ed3"
    ),
    "inactive_preparation_receipt_path": (
        "pipeline/matrix_prep_15_inactive_preparation_receipt_v1.json"
    ),
    "inactive_preparation_receipt_sha256": (
        "645b2e8ebd9c242756d974fe9f7b5437ec065cd1ca40319b041e9c1ce541a6a4"
    ),
    "product_data_sha256": (
        "4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089"
    ),
    "approved_registry_sha256": (
        "bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba"
    ),
}
EXPECTED_SELLER_ACTIVATION = {
    "artwork_ids": list(seller_request_authority.EXPECTED_ARTWORK_IDS),
    "binding_count": 60,
    "bindings_per_artwork": 6,
    "preserved_artwork_ids": ["1048", "1042", "1047", "1050", "1043"],
    "preserved_binding_count": 30,
    "active_total_after_application": 90,
    "exact_size_output_match_required": True,
}
EXPECTED_CLAIM_ACTIVATION = {
    "artwork_ids": list(claim_request_authority.EXPECTED_PRODUCTS),
    "artwork_count": 14,
    "visible_claims": deepcopy(claim_request_authority.EXPECTED_VISIBLE_CLAIMS),
    "individual_title_subject_seo_marketplace_copy_authorized": False,
}
EXPECTED_SCOPE = {
    "active_configuration_change_authorized": True,
    "source_pixels_read": False,
    "decode_executed": False,
    "preview_executed": False,
    "render_executed": False,
    "fast_workers_executed": False,
    "mobile_files_created": False,
    "wb_action_executed": False,
    "release_executed": False,
    "publication_executed": False,
    "push_executed": False,
    "matrix_prep_15_execution_authorized": False,
}


class MatrixPrep15NoRenderActivationAuthorityError(ValueError):
    def __init__(self) -> None:
        self.code = "MP15A001_NO_RENDER_ACTIVATION_AUTHORITY_INVALID"
        super().__init__(self.code)


def _error() -> MatrixPrep15NoRenderActivationAuthorityError:
    return MatrixPrep15NoRenderActivationAuthorityError()


def _commitment(payload: dict[str, object]) -> str:
    content = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(content).hexdigest()


def validate_approval(
    approval: object,
    seller_request: object,
    claim_request: object,
) -> dict[str, object]:
    try:
        seller_request_authority.validate_request(seller_request)
        claim_request_authority.validate_request(claim_request)
        valid = (
            type(approval) is dict
            and set(approval) == {
                "schema",
                "version",
                "status",
                "date",
                "stage",
                "authority",
                "seller_article_activation",
                "registry_claim_activation",
                "scope",
            }
            and approval.get("schema") == SCHEMA
            and approval.get("version") == VERSION
            and approval.get("status") == STATUS
            and approval.get("date") == "2026-08-23"
            and approval.get("stage") == STAGE
            and approval.get("authority") == EXPECTED_AUTHORITY
            and approval.get("seller_article_activation")
            == EXPECTED_SELLER_ACTIVATION
            and approval.get("registry_claim_activation")
            == EXPECTED_CLAIM_ACTIVATION
            and approval.get("scope") == EXPECTED_SCOPE
        )
    except Exception:
        valid = False
    if not valid:
        raise _error()
    return approval


def prepare_seller_article_activation_plan(
    approval: object,
    seller_request: object,
    claim_request: object,
    product: object,
) -> dict[str, object]:
    validate_approval(approval, seller_request, claim_request)
    try:
        inactive = seller_request_authority.prepare_inactive_candidate(
            seller_request,
            product,
        )
        payload: dict[str, object] = {
            "schema": SELLER_PLAN_SCHEMA,
            "version": VERSION,
            "status": SELLER_PLAN_STATUS,
            "stage": STAGE,
            "artwork_id": inactive["artwork_id"],
            "approval_sha256": APPROVAL_SHA256,
            "request_sha256": EXPECTED_AUTHORITY[
                "seller_article_request_sha256"
            ],
            "bindings": deepcopy(inactive["bindings"]),
            "status_by_seller_article": deepcopy(
                inactive["status_by_seller_article"]
            ),
            "active_configuration_changed": True,
            "execution_authority_present": False,
        }
        payload["commitment_sha256"] = _commitment(payload)
        return payload
    except MatrixPrep15NoRenderActivationAuthorityError:
        raise
    except Exception:
        raise _error() from None


def prepare_registry_claim_activation_plan(
    approval: object,
    seller_request: object,
    claim_request: object,
    product: object,
    registry: object,
) -> dict[str, object]:
    validate_approval(approval, seller_request, claim_request)
    try:
        inactive = claim_request_authority.prepare_inactive_candidate(
            claim_request,
            product,
            registry,
        )
        payload: dict[str, object] = {
            "schema": CLAIM_PLAN_SCHEMA,
            "version": VERSION,
            "status": CLAIM_PLAN_STATUS,
            "stage": STAGE,
            "artwork_id": inactive["artwork_id"],
            "approval_sha256": APPROVAL_SHA256,
            "request_sha256": EXPECTED_AUTHORITY[
                "registry_claim_bridge_request_sha256"
            ],
            "proposed_overlay": deepcopy(inactive["proposed_overlay"]),
            "individual_copy_authorized": False,
            "active_configuration_changed": True,
            "execution_authority_present": False,
        }
        payload["commitment_sha256"] = _commitment(payload)
        return payload
    except MatrixPrep15NoRenderActivationAuthorityError:
        raise
    except Exception:
        raise _error() from None


def _valid_commitment(plan: dict[str, object]) -> bool:
    commitment = plan.get("commitment_sha256")
    if type(commitment) is not str:
        return False
    payload = dict(plan)
    payload.pop("commitment_sha256", None)
    return commitment == _commitment(payload)


def validate_applied_product(product: object) -> None:
    try:
        if type(product) is not dict:
            raise _error()
        artwork_id = product.get("artwork_id")
        if type(artwork_id) is not str:
            raise _error()
        in_seller_scope = artwork_id in seller_request_authority.EXPECTED_ARTWORK_IDS
        in_claim_scope = artwork_id in claim_request_authority.EXPECTED_PRODUCTS
        if not (in_seller_scope or in_claim_scope):
            raise _error()
        if in_seller_scope:
            expected_bindings = [
                binding
                for binding in seller_request_authority.expected_bindings()
                if binding["artwork_id"] == artwork_id
            ]
            expected_status = {
                binding["seller_article"]: binding["slide06_status"]
                for binding in expected_bindings
            }
            plan = product.get("matrix_prep_15_seller_article_plan")
            if not (
                product.get("matrix_prep_15_seller_articles_authorized") is True
                and product.get("slide06_status_by_seller_article")
                == expected_status
                and type(plan) is dict
                and plan.get("schema") == SELLER_PLAN_SCHEMA
                and plan.get("status") == SELLER_PLAN_STATUS
                and plan.get("artwork_id") == artwork_id
                and plan.get("bindings") == expected_bindings
                and plan.get("status_by_seller_article") == expected_status
                and plan.get("active_configuration_changed") is True
                and plan.get("execution_authority_present") is False
                and _valid_commitment(plan)
            ):
                raise _error()
        if in_claim_scope:
            overlay = {
                "material": "Холст синтетический",
                "materials_verified": True,
                **claim_request_authority.EXPECTED_VISIBLE_CLAIMS,
                "canvas_feature_verified": True,
                "stretch_feature_verified": True,
                "print_feature_verified": True,
                "mounting_feature_verified": True,
                "material_claims_authorized": True,
            }
            plan = product.get("matrix_prep_15_registry_claim_plan")
            if not (
                all(product.get(key) == value for key, value in overlay.items())
                and product.get("matrix_prep_15_registry_claims_authorized")
                is True
                and (
                    product.get("marketplace_copy_authorized") is not True
                    or product.get("remaining_14_marketplace_copy_authorized")
                    is True
                )
                and type(plan) is dict
                and plan.get("schema") == CLAIM_PLAN_SCHEMA
                and plan.get("status") == CLAIM_PLAN_STATUS
                and plan.get("artwork_id") == artwork_id
                and plan.get("proposed_overlay") == overlay
                and plan.get("individual_copy_authorized") is False
                and plan.get("active_configuration_changed") is True
                and plan.get("execution_authority_present") is False
                and _valid_commitment(plan)
            ):
                raise _error()
    except MatrixPrep15NoRenderActivationAuthorityError:
        raise
    except Exception:
        raise _error() from None
