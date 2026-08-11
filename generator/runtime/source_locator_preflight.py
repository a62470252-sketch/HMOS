from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import data_authority
import runtime_config
import source_locator_runtime


class SourceLocatorPreflightError(ValueError):
    """A fixed, value-free source-locator preflight failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SourceLocatorPreflightError(ARGUMENTS_INVALID)


PREFLIGHT_VERSION = "1.0"
PREFLIGHT_STATUS = "SOURCE_LOCATOR_PREFLIGHT_PASS_NO_RENDER"
RUNTIME_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_ROOT.parents[1]

ARGUMENTS_INVALID = "SP001_ARGUMENTS_INVALID"
PRODUCT_DATA_SELECTION_INVALID = "SP002_PRODUCT_DATA_SELECTION_INVALID"
PRODUCT_DATA_INVALID = "SP003_PRODUCT_DATA_INVALID"
SOURCE_LOCATOR_INVALID = "SP004_SOURCE_LOCATOR_INVALID"
UNEXPECTED_FAILURE = "SP005_UNEXPECTED_FAILURE"


def _error(code: str) -> SourceLocatorPreflightError:
    return SourceLocatorPreflightError(code)


def _product_data_selection(
    explicit: str | Path | None,
) -> runtime_config.ConfigSelection:
    try:
        return runtime_config.select_config(
            name="product data",
            source_root=RUNTIME_ROOT,
            explicit=explicit,
            environment_name=runtime_config.PRODUCT_DATA_ENV,
            default_name="product_data.local.json",
            required=True,
        )
    except (runtime_config.ConfigurationError, OSError, RuntimeError, ValueError):
        raise _error(PRODUCT_DATA_SELECTION_INVALID) from None


def _load_product_catalog(
    selection: runtime_config.ConfigSelection,
) -> dict[str, object]:
    try:
        value = runtime_config.load_json_object(selection)
        validated = data_authority.validate_product_catalog(value)
    except (
        data_authority.DataAuthorityError,
        runtime_config.ConfigurationError,
        OSError,
        RecursionError,
        UnicodeError,
        ValueError,
    ):
        raise _error(PRODUCT_DATA_INVALID) from None
    if type(validated) is not dict:
        raise _error(PRODUCT_DATA_INVALID)
    return validated


def run_source_locator_preflight(
    *,
    product_data: str | Path | None,
    source_locator: str | Path | None,
) -> dict[str, object]:
    """Validate one exact six-size local source set without rendering or writing."""

    product_selection = _product_data_selection(product_data)
    catalog = _load_product_catalog(product_selection)
    try:
        locator_selection = source_locator_runtime.select_source_locator_path(
            source_locator
        )
        plan = source_locator_runtime.validate_source_locator_against_product_catalog(
            locator_selection,
            product_catalog=catalog,
            repository_root=REPOSITORY_ROOT,
        )
        summary = source_locator_runtime.safe_source_locator_summary(plan)
    except source_locator_runtime.SourceLocatorError:
        raise _error(SOURCE_LOCATOR_INVALID) from None
    return {
        "version": PREFLIGHT_VERSION,
        "status": PREFLIGHT_STATUS,
        "product_data_source": product_selection.source,
        "source_locator_source": locator_selection.source,
        "source_count": summary["source_count"],
        "distinct_source_digest_count": summary[
            "distinct_source_digest_count"
        ],
        "exact_artwork_identity_matched": summary[
            "exact_artwork_identity_matched"
        ],
        "source_locator_validated": summary["source_locator_validated"],
        "source_content_reviewed": summary["source_content_reviewed"],
        "source_provenance_approved": summary[
            "source_provenance_approved"
        ],
        "visual_qa_passed": summary["visual_qa_passed"],
        "render_execution_allowed": summary["render_execution_allowed"],
        "release_execution_allowed": summary["release_execution_allowed"],
    }


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description="Validate an ignored six-size source locator without rendering",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--product-data",
        type=Path,
        help="Ignored bound product JSON; overrides HOLSTORY_PRODUCT_DATA",
    )
    parser.add_argument(
        "--source-locator",
        type=Path,
        help=(
            "Exact ignored source_geometry_locator.local.json; overrides "
            "HOLSTORY_SOURCE_GEOMETRY_LOCATOR"
        ),
    )
    return parser


def _main(argv: list[str] | None) -> int:
    args = _parser().parse_args(argv)
    result = run_source_locator_preflight(
        product_data=args.product_data,
        source_locator=args.source_locator,
    )
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except SourceLocatorPreflightError as error:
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
