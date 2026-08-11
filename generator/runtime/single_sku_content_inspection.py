from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import sys
import zlib

import single_sku_source_preflight as source_preflight


class SingleSkuContentInspectionError(ValueError):
    """Fixed, value-free failure for the locked inspection boundary."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise SingleSkuContentInspectionError(ARGUMENTS_INVALID)


_deny_opaque_serialization = source_preflight._deny_opaque_serialization


class SingleSkuContentInspectionTicket:
    """Opaque one-source ticket; it never grants native decode execution."""

    __slots__ = (
        "version",
        "status",
        "source_count",
        "worker_invocation_limit",
        "point_of_use_bytes_verified",
        "strict_png_subset_validated",
        "source_usage_rights_status",
        "restricted_worker_manifest_validated",
        "user_decode_unlock_recorded",
        "real_decode_execution_allowed",
        "source_content_reviewed",
        "visual_qa_passed",
        "render_execution_allowed",
        "package_execution_allowed",
        "wb_action_allowed",
        "publication_allowed",
        "push_allowed",
        "release_execution_allowed",
        "_artwork_id",
        "_size_cm",
        "_png_profile",
        "_verified_payload",
        "_capability",
    )

    def __init__(self) -> None:
        raise TypeError("content-inspection tickets are created internally")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("content-inspection ticket is immutable")

    __copy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "SingleSkuContentInspectionTicket("
            f"version={self.version!r}, "
            f"status={self.status!r}, "
            f"source_count={self.source_count!r}, "
            f"worker_invocation_limit={self.worker_invocation_limit!r}, "
            f"point_of_use_bytes_verified={self.point_of_use_bytes_verified!r}, "
            f"strict_png_subset_validated={self.strict_png_subset_validated!r}, "
            f"source_usage_rights_status={self.source_usage_rights_status!r}, "
            "restricted_worker_manifest_validated=False, "
            "user_decode_unlock_recorded=False, "
            "real_decode_execution_allowed=False, "
            "source_content_reviewed=False, "
            "visual_qa_passed=False, "
            "render_execution_allowed=False, "
            "release_execution_allowed=False)"
        )

    def __deepcopy__(self, _memo: object) -> SingleSkuContentInspectionTicket:
        return self


INSPECTION_VERSION = "1.0"
INSPECTION_STATUS = (
    "SYNTHETIC_ONLY_BLOCKED_PENDING_APPCONTAINER_BUNDLE_AND_USER_UNLOCK"
)
TICKET_STATUS = "ONE_EXACT_SKU_CONTENT_INSPECTION_TICKET_PREPARED_NO_DECODE"
SOURCE_USAGE_RIGHTS_STATUS = "SOURCE_USAGE_RIGHTS_USER_CONFIRMED"
EXPECTED_SOURCE_EXTENT_PX = (900, 1125)
ALLOWED_COLOR_TYPES = frozenset({0, 2, 6})
CHANNEL_LAYOUT_BY_COLOR_TYPE = {
    0: "GRAY",
    2: "RGB",
    6: "RGBA",
}
MAX_INSPECTION_PNG_BYTES = 67_108_864
MAX_EXPECTED_DECODED_BYTES = 4_050_000

# A future worker must be a separately reviewed, one-shot Windows AppContainer
# with no capabilities. It must use a dedicated self-contained Python/NumPy/
# OpenCV bundle plus an external pinned executable/dependency manifest and the
# isolation flags below. The previously smoke-tested isolated target is not a
# trust anchor for that worker. This module intentionally contains no native
# decoder import, loader, process spawn, or root-validation path.
REQUIRED_FUTURE_WORKER_FLAGS = ("-I", "-S", "-B")
RESTRICTED_WORKER_MANIFEST_REQUIRED = True
REQUIRED_FUTURE_WORKER_SANDBOX = "WINDOWS_APPCONTAINER_NO_CAPABILITIES"
REQUIRED_FUTURE_WORKER_BUNDLE = "SELF_CONTAINED_PYTHON_NUMPY_OPENCV"
CURRENT_ISOLATED_TARGET_IS_TRUST_ANCHOR = False

SOURCE_REQUEST_INVALID = "SCI001_SOURCE_REQUEST_INVALID"
SOURCE_BYTES_CHANGED = "SCI002_SOURCE_BYTES_CHANGED"
STRICT_PNG_REJECTED = "SCI003_STRICT_PNG_REJECTED"
TICKET_INVALID = "SCI004_TICKET_INVALID"
DECODE_RESULT_INVALID = "SCI005_DECODE_RESULT_INVALID"
RESTRICTED_WORKER_LOCKED = "SCI006_RESTRICTED_WORKER_LOCKED"
ARGUMENTS_INVALID = "SCI007_ARGUMENTS_INVALID"
UNEXPECTED_FAILURE = "SCI008_UNEXPECTED_FAILURE"

_TICKET_CAPABILITY = object()


def _error(code: str) -> SingleSkuContentInspectionError:
    return SingleSkuContentInspectionError(code)


def _strict_png_profile(content: object) -> tuple[int, int, str, int]:
    """Validate a narrow metadata-free PNG subset without decoding pixels."""

    if (
        type(content) is not bytes
        or not content
        or len(content) > MAX_INSPECTION_PNG_BYTES
        or not content.startswith(b"\x89PNG\r\n\x1a\n")
    ):
        raise _error(STRICT_PNG_REJECTED)
    offset = 8
    state = "EXPECT_IHDR"
    width = 0
    height = 0
    channel_layout = ""
    channel_count = 0
    idat_bytes = 0
    idat_parts: list[bytes] = []
    while offset < len(content):
        if offset + 12 > len(content):
            raise _error(STRICT_PNG_REJECTED)
        length = struct.unpack(">I", content[offset : offset + 4])[0]
        chunk_type = content[offset + 4 : offset + 8]
        end = offset + 12 + length
        if (
            end > len(content)
            or len(chunk_type) != 4
            or not all(
                (65 <= byte <= 90) or (97 <= byte <= 122)
                for byte in chunk_type
            )
            or not 65 <= chunk_type[2] <= 90
        ):
            raise _error(STRICT_PNG_REJECTED)
        chunk_data = content[offset + 8 : offset + 8 + length]
        expected_crc = struct.unpack(">I", content[offset + 8 + length : end])[0]
        actual_crc = zlib.crc32(chunk_type)
        actual_crc = zlib.crc32(chunk_data, actual_crc) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise _error(STRICT_PNG_REJECTED)

        # Every ancillary chunk is rejected, including metadata, color-profile,
        # EXIF, text and APNG control/data chunks. Only IHDR/IDAT/IEND remain.
        if chunk_type not in {b"IHDR", b"IDAT", b"IEND"}:
            raise _error(STRICT_PNG_REJECTED)
        if state == "EXPECT_IHDR":
            if chunk_type != b"IHDR" or length != 13:
                raise _error(STRICT_PNG_REJECTED)
            (
                width,
                height,
                bit_depth,
                color_type,
                compression,
                filtering,
                interlace,
            ) = struct.unpack(">IIBBBBB", chunk_data)
            if (
                (width, height) != EXPECTED_SOURCE_EXTENT_PX
                or bit_depth != 8
                or color_type not in ALLOWED_COLOR_TYPES
                or compression != 0
                or filtering != 0
                or interlace != 0
            ):
                raise _error(STRICT_PNG_REJECTED)
            channel_layout = CHANNEL_LAYOUT_BY_COLOR_TYPE[color_type]
            channel_count = {0: 1, 2: 3, 6: 4}[color_type]
            state = "EXPECT_IDAT"
        elif state in {"EXPECT_IDAT", "IN_IDAT"}:
            if chunk_type == b"IDAT":
                if length <= 0:
                    raise _error(STRICT_PNG_REJECTED)
                idat_bytes += length
                if idat_bytes > MAX_INSPECTION_PNG_BYTES:
                    raise _error(STRICT_PNG_REJECTED)
                idat_parts.append(chunk_data)
                state = "IN_IDAT"
            elif chunk_type == b"IEND":
                if state != "IN_IDAT" or length != 0 or end != len(content):
                    raise _error(STRICT_PNG_REJECTED)
                state = "DONE"
            else:
                raise _error(STRICT_PNG_REJECTED)
        else:
            raise _error(STRICT_PNG_REJECTED)
        offset = end
        if state == "DONE":
            break
    expected_decoded_bytes = width * height * channel_count
    expected_inflated_bytes = height * (1 + width * channel_count)
    if (
        state != "DONE"
        or offset != len(content)
        or idat_bytes <= 0
        or expected_decoded_bytes <= 0
        or expected_decoded_bytes > MAX_EXPECTED_DECODED_BYTES
    ):
        raise _error(STRICT_PNG_REJECTED)
    try:
        decompressor = zlib.decompressobj()
        inflated = bytearray()
        for part in idat_parts:
            remaining = expected_inflated_bytes + 1 - len(inflated)
            if remaining <= 0:
                raise _error(STRICT_PNG_REJECTED)
            inflated.extend(decompressor.decompress(part, remaining))
            if decompressor.unconsumed_tail or len(inflated) > expected_inflated_bytes:
                raise _error(STRICT_PNG_REJECTED)
        if not decompressor.eof or decompressor.unused_data:
            raise _error(STRICT_PNG_REJECTED)
        inflated.extend(decompressor.flush())
    except SingleSkuContentInspectionError:
        raise
    except (MemoryError, zlib.error):
        raise _error(STRICT_PNG_REJECTED) from None
    if len(inflated) != expected_inflated_bytes:
        raise _error(STRICT_PNG_REJECTED)
    row_stride = 1 + width * channel_count
    if any(inflated[offset] > 4 for offset in range(0, len(inflated), row_stride)):
        raise _error(STRICT_PNG_REJECTED)
    return width, height, channel_layout, expected_decoded_bytes


def _new_ticket(
    *,
    verified_payload: source_preflight.SingleSkuVerifiedSourcePayload,
    png_profile: tuple[int, int, str, int],
) -> SingleSkuContentInspectionTicket:
    result = object.__new__(SingleSkuContentInspectionTicket)
    values = {
        "version": INSPECTION_VERSION,
        "status": TICKET_STATUS,
        "source_count": 1,
        "worker_invocation_limit": 1,
        "point_of_use_bytes_verified": True,
        "strict_png_subset_validated": True,
        "source_usage_rights_status": SOURCE_USAGE_RIGHTS_STATUS,
        "restricted_worker_manifest_validated": False,
        "user_decode_unlock_recorded": False,
        "real_decode_execution_allowed": False,
        "source_content_reviewed": False,
        "visual_qa_passed": False,
        "render_execution_allowed": False,
        "package_execution_allowed": False,
        "wb_action_allowed": False,
        "publication_allowed": False,
        "push_allowed": False,
        "release_execution_allowed": False,
        "_artwork_id": source_preflight.binding_selector.PILOT_ARTWORK_ID,
        "_size_cm": source_preflight.binding_selector.PILOT_SIZE_CM,
        "_png_profile": png_profile,
        "_verified_payload": verified_payload,
        "_capability": _TICKET_CAPABILITY,
    }
    for key, value in values.items():
        object.__setattr__(result, key, value)
    return validate_content_inspection_ticket(result)


def prepare_single_sku_content_inspection(
    *,
    source_locator: str | Path | None,
) -> SingleSkuContentInspectionTicket:
    """Prepare strict exact bytes; never import or invoke a native decoder."""

    try:
        request = source_preflight.prepare_single_sku_verified_source_request(
            source_locator=source_locator,
        )
    except source_preflight.SingleSkuSourcePreflightError:
        raise _error(SOURCE_REQUEST_INVALID) from None
    try:
        payload = source_preflight.reverify_single_sku_source_bytes(request)
        content = source_preflight._verified_single_sku_payload_bytes(payload)
    except source_preflight.SingleSkuSourcePreflightError:
        raise _error(SOURCE_BYTES_CHANGED) from None
    profile = _strict_png_profile(content)
    return _new_ticket(verified_payload=payload, png_profile=profile)


def validate_content_inspection_ticket(
    value: object,
) -> SingleSkuContentInspectionTicket:
    if (
        type(value) is not SingleSkuContentInspectionTicket
        or getattr(value, "_capability", None) is not _TICKET_CAPABILITY
    ):
        raise _error(TICKET_INVALID)
    ticket = value
    try:
        payload = source_preflight.validate_single_sku_verified_source_payload(
            ticket._verified_payload
        )
        content = source_preflight._verified_single_sku_payload_bytes(payload)
        profile = _strict_png_profile(content)
    except (
        AttributeError,
        source_preflight.SingleSkuSourcePreflightError,
        SingleSkuContentInspectionError,
    ):
        raise _error(TICKET_INVALID) from None
    try:
        invalid = (
            ticket.version != INSPECTION_VERSION
            or ticket.status != TICKET_STATUS
            or ticket.source_count != 1
            or ticket.worker_invocation_limit != 1
            or ticket.point_of_use_bytes_verified is not True
            or ticket.strict_png_subset_validated is not True
            or ticket.source_usage_rights_status != SOURCE_USAGE_RIGHTS_STATUS
            or ticket.restricted_worker_manifest_validated is not False
            or ticket.user_decode_unlock_recorded is not False
            or ticket.real_decode_execution_allowed is not False
            or ticket.source_content_reviewed is not False
            or ticket.visual_qa_passed is not False
            or ticket.render_execution_allowed is not False
            or ticket.package_execution_allowed is not False
            or ticket.wb_action_allowed is not False
            or ticket.publication_allowed is not False
            or ticket.push_allowed is not False
            or ticket.release_execution_allowed is not False
            or ticket._artwork_id
            != source_preflight.binding_selector.PILOT_ARTWORK_ID
            or ticket._size_cm != source_preflight.binding_selector.PILOT_SIZE_CM
            or ticket._png_profile != profile
        )
    except (AttributeError, TypeError):
        raise _error(TICKET_INVALID) from None
    if invalid:
        raise _error(TICKET_INVALID)
    return ticket


def _validate_decoded_array_result(
    value: object,
    *,
    expected_profile: tuple[int, int, str, int],
) -> tuple[int, int, str, int]:
    """Pure future-worker result check; it grants no execution authority."""

    if type(value) is not dict or set(value) != {
        "width_px",
        "height_px",
        "dtype",
        "channel_layout",
        "contiguous",
        "byte_count",
    }:
        raise _error(DECODE_RESULT_INVALID)
    width, height, channel_layout, byte_count = expected_profile
    if (
        value["width_px"] != width
        or value["height_px"] != height
        or value["dtype"] != "uint8"
        or value["channel_layout"] != channel_layout
        or value["contiguous"] is not True
        or value["byte_count"] != byte_count
        or type(value["width_px"]) is not int
        or type(value["height_px"]) is not int
        or type(value["dtype"]) is not str
        or type(value["channel_layout"]) is not str
        or type(value["byte_count"]) is not int
    ):
        raise _error(DECODE_RESULT_INVALID)
    return width, height, channel_layout, byte_count


def run_restricted_decode_worker(
    ticket: object,
) -> None:
    """Unconditionally locked pending a reviewed worker and explicit user unlock."""

    validate_content_inspection_ticket(ticket)
    raise _error(RESTRICTED_WORKER_LOCKED)


def safe_content_inspection_summary(
    value: object,
) -> dict[str, object]:
    ticket = validate_content_inspection_ticket(value)
    return {
        "version": ticket.version,
        "status": INSPECTION_STATUS,
        "source_count": 1,
        "inspection_ticket_count": 1,
        "point_of_use_bytes_verified_count": 1,
        "strict_png_subset_pass_count": 1,
        "source_usage_rights_confirmed_count": 1,
        "restricted_worker_manifest_validated_count": 0,
        "user_decode_unlock_recorded_count": 0,
        "real_decode_execution_allowed_count": 0,
        "decoded_source_count": 0,
        "source_content_reviewed_count": 0,
        "visual_qa_pass_count": 0,
        "render_execution_allowed_count": 0,
        "package_execution_allowed_count": 0,
        "wb_action_allowed_count": 0,
        "publication_allowed_count": 0,
        "push_allowed_count": 0,
        "release_execution_allowed_count": 0,
    }


def blocked_content_inspection_summary() -> dict[str, object]:
    return {
        "version": INSPECTION_VERSION,
        "status": INSPECTION_STATUS,
        "source_count": 0,
        "inspection_ticket_count": 0,
        "point_of_use_bytes_verified_count": 0,
        "strict_png_subset_pass_count": 0,
        "source_usage_rights_confirmed_count": 1,
        "restricted_worker_manifest_validated_count": 0,
        "user_decode_unlock_recorded_count": 0,
        "real_decode_execution_allowed_count": 0,
        "decoded_source_count": 0,
        "source_content_reviewed_count": 0,
        "visual_qa_pass_count": 0,
        "render_execution_allowed_count": 0,
        "package_execution_allowed_count": 0,
        "wb_action_allowed_count": 0,
        "publication_allowed_count": 0,
        "push_allowed_count": 0,
        "release_execution_allowed_count": 0,
    }


def _parser() -> RedactedArgumentParser:
    return RedactedArgumentParser(
        description=(
            "Report the locked one-SKU content-inspection boundary without "
            "reading private inputs or invoking a decoder"
        ),
        allow_abbrev=False,
    )


def _main(argv: list[str] | None) -> int:
    _parser().parse_args(argv)
    print(
        json.dumps(
            blocked_content_inspection_summary(),
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except SingleSkuContentInspectionError as error:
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
