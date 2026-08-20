from __future__ import annotations

import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import argparse
import json
import os
from pathlib import Path
import stat

import data_authority
import runtime_config
import shared_artwork_source_locator


class SharedArtworkSourcePreflightError(ValueError):
    """Fixed, value-free failure for the standalone no-write preflight."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SharedArtworkSourcePreflightError(ARGUMENTS_INVALID)


PREFLIGHT_VERSION = "1.0"
PREFLIGHT_STATUS = "SHARED_ARTWORK_SOURCE_PREFLIGHT_PASS_NO_DECODE_NO_RENDER"
RUNTIME_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = RUNTIME_ROOT.parents[1]

ARGUMENTS_INVALID = "SASP001_ARGUMENTS_INVALID"
PRODUCT_DATA_SELECTION_INVALID = "SASP002_PRODUCT_DATA_SELECTION_INVALID"
PRODUCT_DATA_INVALID = "SASP003_PRODUCT_DATA_INVALID"
SOURCE_LOCATOR_INVALID = "SASP004_SOURCE_LOCATOR_INVALID"
UNEXPECTED_FAILURE = "SASP005_UNEXPECTED_FAILURE"

_NATIVE_PATH_TYPE = type(Path())


def _error(code: str) -> SharedArtworkSourcePreflightError:
    return SharedArtworkSourcePreflightError(code)


def _product_data_selection(
    explicit: str | Path | None,
) -> runtime_config.ConfigSelection:
    source = "cli" if explicit is not None else "environment"
    raw: object = (
        explicit
        if explicit is not None
        else os.getenv(runtime_config.PRODUCT_DATA_ENV)
    )
    if type(raw) not in {str, _NATIVE_PATH_TYPE}:
        raise _error(PRODUCT_DATA_SELECTION_INVALID)
    try:
        text = os.fspath(raw)
    except (TypeError, ValueError):
        raise _error(PRODUCT_DATA_SELECTION_INVALID) from None
    if type(text) is not str or text == "" or "\x00" in text:
        raise _error(PRODUCT_DATA_SELECTION_INVALID)
    try:
        candidate = Path(text)
        if not candidate.is_absolute():
            candidate = RUNTIME_ROOT / candidate
        shared_artwork_source_locator._require_local_absolute_path_text(
            os.fspath(candidate),
            code=(
                shared_artwork_source_locator.REPOSITORY_ROOT_INVALID
            ),
        )
        shared_artwork_source_locator._require_local_nonreparse_parent_chain(
            candidate,
            code=(
                shared_artwork_source_locator.REPOSITORY_ROOT_INVALID
            ),
        )
        status = os.lstat(candidate)
        reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        attributes = getattr(status, "st_file_attributes", 0)
        if (
            not stat.S_ISREG(status.st_mode)
            or stat.S_ISLNK(status.st_mode)
            or bool(attributes & reparse_flag)
        ):
            raise _error(PRODUCT_DATA_SELECTION_INVALID)
        path = candidate.resolve(strict=True)
        if path != candidate:
            raise _error(PRODUCT_DATA_SELECTION_INVALID)
    except SharedArtworkSourcePreflightError:
        raise
    except shared_artwork_source_locator.SharedArtworkSourceLocatorError:
        raise _error(PRODUCT_DATA_SELECTION_INVALID) from None
    except (OSError, RuntimeError, TypeError, ValueError):
        raise _error(PRODUCT_DATA_SELECTION_INVALID) from None
    return runtime_config.ConfigSelection(
        name="product data",
        path=path,
        source=source,
    )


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


def run_shared_artwork_source_preflight(
    *,
    product_data: str | Path | None,
    source_locator: str | Path | None,
) -> dict[str, object]:
    """Validate one shared source using metadata only; never decode or write."""

    product_selection = _product_data_selection(product_data)
    catalog = _load_product_catalog(product_selection)
    try:
        locator_selection = (
            shared_artwork_source_locator.select_shared_artwork_source_locator(
                source_locator
            )
        )
        plan = shared_artwork_source_locator.validate_shared_artwork_source_against_product_catalog(
            locator_selection,
            product_catalog=catalog,
            repository_root=REPOSITORY_ROOT,
        )
        summary = shared_artwork_source_locator.safe_shared_artwork_source_summary(
            plan
        )
    except shared_artwork_source_locator.SharedArtworkSourceLocatorError:
        raise _error(SOURCE_LOCATOR_INVALID) from None
    return {
        "version": PREFLIGHT_VERSION,
        "status": PREFLIGHT_STATUS,
        "product_data_source": product_selection.source,
        "source_locator_source": locator_selection.source,
        "source_count": summary["source_count"],
        "exact_artwork_format_identity_matched": summary[
            "exact_artwork_format_identity_matched"
        ],
        "dedicated_source_root_validated": summary[
            "dedicated_source_root_validated"
        ],
        "source_file_hash_validated": summary["source_file_hash_validated"],
        "source_file_png_container_validated": summary[
            "source_file_png_container_validated"
        ],
        "source_locator_validated": summary["source_locator_validated"],
        "source_content_reviewed": summary["source_content_reviewed"],
        "source_provenance_approved": summary[
            "source_provenance_approved"
        ],
        "visual_qa_passed": summary["visual_qa_passed"],
        "decode_execution_allowed": summary["decode_execution_allowed"],
        "render_execution_allowed": summary["render_execution_allowed"],
        "release_execution_allowed": summary["release_execution_allowed"],
    }


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description=(
            "Validate one ignored shared Artwork PNG without decoding or writing"
        ),
        allow_abbrev=False,
    )
    parser.add_argument(
        "--product-data",
        type=Path,
        help=(
            "Ignored bound product JSON; overrides HOLSTORY_PRODUCT_DATA"
        ),
    )
    parser.add_argument(
        "--source-locator",
        type=Path,
        help=(
            "Exact ignored shared_artwork_source_locator.local.json; overrides "
            "HOLSTORY_SHARED_ARTWORK_SOURCE_LOCATOR"
        ),
    )
    return parser


def _main(argv: list[str] | None) -> int:
    args = _parser().parse_args(argv)
    result = run_shared_artwork_source_preflight(
        product_data=args.product_data,
        source_locator=args.source_locator,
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
    except SharedArtworkSourcePreflightError as error:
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
