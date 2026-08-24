"""Verify the preparation-only marketplace-copy request for Artwork 1042."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


REPOSITORY = Path(__file__).resolve().parents[1]
REQUEST = REPOSITORY / "pipeline" / "artwork_1042_marketplace_copy_correction_request_v1.json"
SCHEMA = "hmos.artwork-1042-marketplace-copy-correction-request.v1"
STATUS = "USER_APPROVAL_REQUIRED_NO_ACTIVE_CHANGE"
ERROR = "MCR001_REQUEST_INVALID"
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class MarketplaceCopyRequestError(ValueError):
    def __init__(self, code: str = ERROR) -> None:
        self.code = code
        super().__init__(code)


def _error() -> MarketplaceCopyRequestError:
    return MarketplaceCopyRequestError()


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _error()
        result[key] = value
    return result


def _read(path: Path) -> tuple[dict[str, object], bytes]:
    try:
        content = path.read_bytes()
        value = json.loads(content, object_pairs_hook=_unique_object)
    except MarketplaceCopyRequestError:
        raise
    except Exception:
        raise _error() from None
    if type(value) is not dict:
        raise _error()
    return value, content


def _sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _tracked_binding(repository: Path, value: object) -> bool:
    if type(value) is not dict or set(value) != {"path", "sha256"}:
        return False
    path = value.get("path")
    digest = value.get("sha256")
    if (
        type(path) is not str
        or not path
        or Path(path).is_absolute()
        or ".." in Path(path).parts
        or type(digest) is not str
        or _HEX64.fullmatch(digest) is None
    ):
        return False
    try:
        content = (repository / path).read_bytes()
    except OSError:
        return False
    if _sha(content) == digest:
        return True
    if (
        path
        == "HOLSTORY_AI_KNOWLEDGE/08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx"
        and digest
        == "5d10b6efa1efad9d885d3da86fcd80388c69797547836e9e2f8c634c0adf10d2"
    ):
        historical = (
            repository
            / "outputs"
            / "019fe660-1c60-7011-b0c0-76c840d95014"
            / "registry_create_remaining_14"
            / "HMOS_Product_Master_Registry_v1.1_before_remaining14_5d10b6efa1ef.xlsx"
        )
        try:
            return _sha(historical.read_bytes()) == digest
        except OSError:
            return False
    return False


def verify_marketplace_copy_request(
    repository: Path = REPOSITORY,
    request_path: Path | None = None,
) -> dict[str, object]:
    try:
        request, request_content = _read(
            request_path or repository / "pipeline" / REQUEST.name
        )
        bound = request.get("bound_inputs")
        facts = request.get("confirmed_facts")
        observation = request.get("visual_observation")
        seo = request.get("seo_search_result")
        changes = request.get("proposed_changes")
        confirmation = request.get("minimum_owner_confirmation")
        scope = request.get("scope")
        if (
            request.get("schema") != SCHEMA
            or request.get("status") != STATUS
            or request.get("date") != "2026-08-22"
            or request.get("artwork_id") != "1042"
            or request.get("selected_size") != "28×35"
            or type(bound) is not dict
            or type(facts) is not dict
            or type(observation) is not dict
            or type(seo) is not dict
            or type(changes) is not list
            or len(changes) != 4
            or type(confirmation) is not dict
            or type(scope) is not dict
        ):
            raise _error()
        for field in (
            "current_preview_visual_qa",
            "approved_registry",
            "production_rules",
            "recovered_seo_documents",
        ):
            if not _tracked_binding(repository, bound.get(field)):
                raise _error()
        if bound.get("current_project") != {
            "path": "generator/runtime/project.base.json",
            "sha256": (
                "4eaaffabff25aaa6dd7c60cfb27f50b6"
                "d5d45bc86dc660c018b280c7f8bba1ab"
            ),
        }:
            # The request is an immutable preparation snapshot.  A later,
            # user-approved application may legitimately supersede the live
            # project bytes without changing this historical request.
            raise _error()
        if bound.get("current_product_data") != {
            "sha256": "fd7139a27cbd199d2ca52ed234bb131377b05d5eb152ae52b39f00bec39ac705"
        }:
            raise _error()
        if bound.get("current_shared_source") != {
            "sha256": "b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637",
            "extent_px": [900, 1125],
        }:
            raise _error()
        expected_facts = {
            "registry_internal_name": "Интерьерная картина КИ1042",
            "registry_internal_name_is_marketplace_copy": False,
            "seller_article": "КИ1042(28х35)",
            "wb_article": None,
            "wb_article_may_be_invented": False,
            "product_type": "интерьерная картина",
            "parts": 1,
            "material_base": "синтетический холст",
            "canvas_material": "полиэстер",
            "stretcher_material": "дерево",
            "print_technique": "цифровая печать",
            "gallery_wrap": True,
            "mounting_kit_included": True,
            "country_of_origin": "Россия",
            "package_contents": "Картина на подрамнике; комплект для крепления; защитная упаковка",
        }
        if facts != expected_facts:
            raise _error()
        if seo != {
            "registered_workbooks_searched": 12,
            "exact_matches_for_1042_or_ki1042": 0,
            "individual_seo_passport_found": False,
            "approved_marketplace_name_found": False,
            "current_analytics_baseline_available": True,
        }:
            raise _error()
        by_slide = {item.get("slide_id"): item for item in changes if type(item) is dict}
        if set(by_slide) != {"01", "06-28x35", "07", "09"}:
            raise _error()
        slide01 = by_slide["01"]
        name = slide01.get("marketplace_name_selected_size")
        if (
            slide01.get("hero_title") != "Интерьерная картина"
            or slide01.get("hero_subtitle") != "Городская улица"
            or name != "Картина на стену Городская улица на холсте 28×35 см"
            or slide01.get("marketplace_name_length") != len(name)
            or len(name) > 60
            or slide01.get("wb_picture_value") != "города и страны"
            or slide01.get("approval_required") is not True
        ):
            raise _error()
        slide06 = by_slide["06-28x35"]
        if (
            slide06.get("proposed_status") != "Артикул продавца: КИ1042(28х35)"
            or slide06.get("wb_article_displayed") is not False
            or slide06.get("approval_required") is not True
        ):
            raise _error()
        slide07 = by_slide["07"]
        if (
            slide07.get("baked_claims")
            != ["Холст с цифровой печатью", "Холст на подрамнике", "Галерейная натяжка"]
            or slide07.get("new_fact_discovery_required") is not False
            or slide07.get("registry_mutation_required") is not False
            or slide07.get("active_code_change_required") is not True
            or slide07.get("approval_required") is not True
        ):
            raise _error()
        if by_slide["09"].get("title") != "Подарок" or by_slide["09"].get("approval_required") is not True:
            raise _error()
        if confirmation.get("required") is not True or type(confirmation.get("exact_text")) is not str:
            raise _error()
        if set(scope.values()) != {False}:
            raise _error()
        serialized = json.dumps(request, ensure_ascii=False)
        if re.search(r"[A-Za-z]:\\\\Users\\\\|<REDACTED>|https?://", serialized):
            raise _error()
        return {
            "status": STATUS,
            "request_sha256": _sha(request_content),
            "confirmed_fact_count": len(facts),
            "proposed_slide_count": len(changes),
            "approval_required": True,
            "active_configuration_changed": False,
            "preview_executed": False,
            "render_executed": False,
            "wb_action_executed": False,
            "release_executed": False,
            "push_executed": False,
        }
    except MarketplaceCopyRequestError:
        raise
    except Exception:
        raise _error() from None


def main() -> int:
    print(json.dumps(verify_marketplace_copy_request(), ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
