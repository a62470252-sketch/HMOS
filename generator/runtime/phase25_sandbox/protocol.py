"""Bounded binary protocol for one exact pathless synthetic PNG decode."""

from __future__ import annotations

import struct

from . import errors


MAGIC = b"H25B"
VERSION = 1
FRAME_REQUEST = 1
FRAME_READY = 2
FRAME_ACK = 3
FRAME_RESPONSE = 4
STATUS_OK = 0
STATUS_MALFORMED = 1
STATUS_OPCODE_REJECTED = 2
STATUS_PAYLOAD_REJECTED = 3

OP_SYNTHETIC_PNG_DECODE = 1
ALLOWED_OPCODES = frozenset({OP_SYNTHETIC_PNG_DECODE})


SYNTHETIC_PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x03"
    b"\x00\x00\x00\x02\x08\x02\x00\x00\x00\x12\x16\xf1M"
    b"\x00\x00\x00\x11IDATx\xdac\xf8\xcf\xc0\xc0\x00\xc7`\xe0"
    b"\x00\x00H\x0c\t8\xf0\x0c\xda,\x00\x00\x00\x00IEND\xaeB`\x82"
)
SYNTHETIC_PNG_LENGTH = 74
SYNTHETIC_PNG_SHA256_HEX = (
    "7a20c683b13c4699d0a879d2a5fc7fe2478e712e1f42d613a9de8c1b5e73efe2"
)
MAX_PAYLOAD_BYTES = 4096
HEADER = struct.Struct(">4sBBBBII")
MAX_FRAME_BYTES = HEADER.size + MAX_PAYLOAD_BYTES
READY = struct.Struct(">BI")
READY_CONTRACT_VERSION = 1
READY_BIT_GUI_PRIMITIVES_NONE = 1 << 0
READY_BIT_SYS_PATH_EXACT = 1 << 1
READY_BIT_SITE_AND_INTERPRETER_FLAGS_EXACT = 1 << 2
READY_BIT_NUMPY_VERSION_AND_ORIGIN_EXACT = 1 << 3
READY_BIT_CV2_VERSION_AND_ORIGIN_EXACT = 1 << 4
READY_REQUIRED_MASK = (
    READY_BIT_GUI_PRIMITIVES_NONE
    | READY_BIT_SYS_PATH_EXACT
    | READY_BIT_SITE_AND_INTERPRETER_FLAGS_EXACT
    | READY_BIT_NUMPY_VERSION_AND_ORIGIN_EXACT
    | READY_BIT_CV2_VERSION_AND_ORIGIN_EXACT
)
READY_PAYLOAD = READY.pack(READY_CONTRACT_VERSION, READY_REQUIRED_MASK)
DECODE_DESCRIPTOR = struct.Struct(">HHBBB")
EXPECTED_DECODE_DESCRIPTOR = DECODE_DESCRIPTOR.pack(3, 2, 1, 3, 1)


def _exact_uint32(value: object) -> bool:
    return type(value) is int and 1 <= value <= 0xFFFFFFFF


def _pack_frame(
    *, frame_type: int, opcode: int, status: int, request_id: int, payload: bytes
) -> bytes:
    return HEADER.pack(
        MAGIC,
        VERSION,
        frame_type,
        opcode,
        status,
        request_id,
        len(payload),
    ) + payload


def _unpack_frame(frame: object, expected_type: int, error_code: str):
    if type(frame) is not bytes or not HEADER.size <= len(frame) <= MAX_FRAME_BYTES:
        errors.fail(error_code)
    try:
        fields = HEADER.unpack(frame[: HEADER.size])
    except struct.error:
        errors.fail(error_code)
    magic, version, frame_type, opcode, status, request_id, length = fields
    payload = frame[HEADER.size :]
    if (
        magic != MAGIC
        or version != VERSION
        or frame_type != expected_type
        or opcode != OP_SYNTHETIC_PNG_DECODE
        or not _exact_uint32(request_id)
        or length != len(payload)
        or length > MAX_PAYLOAD_BYTES
    ):
        errors.fail(error_code)
    return opcode, status, request_id, payload


def encode_request(opcode: int, request_id: int, payload: bytes) -> bytes:
    if (
        type(opcode) is not int
        or opcode != OP_SYNTHETIC_PNG_DECODE
        or not _exact_uint32(request_id)
        or type(payload) is not bytes
        or payload != SYNTHETIC_PNG_BYTES
    ):
        errors.fail(errors.REQUEST_REJECTED)
    return _pack_frame(
        frame_type=FRAME_REQUEST,
        opcode=opcode,
        status=STATUS_OK,
        request_id=request_id,
        payload=payload,
    )


def decode_request(frame: object) -> tuple[int, int, bytes]:
    opcode, status, request_id, payload = _unpack_frame(
        frame, FRAME_REQUEST, errors.PROTOCOL_INVALID
    )
    if status != STATUS_OK or payload != SYNTHETIC_PNG_BYTES:
        errors.fail(errors.PROTOCOL_INVALID)
    return opcode, request_id, payload


def encode_ready(opcode: int, request_id: int) -> bytes:
    if opcode != OP_SYNTHETIC_PNG_DECODE or not _exact_uint32(request_id):
        errors.fail(errors.PROTOCOL_INVALID)
    return _pack_frame(
        frame_type=FRAME_READY,
        opcode=opcode,
        status=STATUS_OK,
        request_id=request_id,
        payload=READY_PAYLOAD,
    )


def decode_ready(frame: object, *, expected_opcode: int, expected_request_id: int) -> None:
    opcode, status, request_id, payload = _unpack_frame(
        frame, FRAME_READY, errors.RESPONSE_INVALID
    )
    if (
        expected_opcode != OP_SYNTHETIC_PNG_DECODE
        or opcode != expected_opcode
        or request_id != expected_request_id
        or status != STATUS_OK
        or payload != READY_PAYLOAD
    ):
        errors.fail(errors.RESPONSE_INVALID)


def encode_ack(opcode: int, request_id: int) -> bytes:
    if opcode != OP_SYNTHETIC_PNG_DECODE or not _exact_uint32(request_id):
        errors.fail(errors.PROTOCOL_INVALID)
    return _pack_frame(
        frame_type=FRAME_ACK,
        opcode=opcode,
        status=STATUS_OK,
        request_id=request_id,
        payload=b"",
    )


def decode_ack(frame: object, *, expected_opcode: int, expected_request_id: int) -> None:
    opcode, status, request_id, payload = _unpack_frame(
        frame, FRAME_ACK, errors.PROTOCOL_INVALID
    )
    if (
        expected_opcode != OP_SYNTHETIC_PNG_DECODE
        or opcode != expected_opcode
        or request_id != expected_request_id
        or status != STATUS_OK
        or payload
    ):
        errors.fail(errors.PROTOCOL_INVALID)


def encode_response(
    *, opcode: int, request_id: int, status: int, payload: bytes
) -> bytes:
    if (
        type(opcode) is not int
        or opcode != OP_SYNTHETIC_PNG_DECODE
        or not _exact_uint32(request_id)
        or type(status) is not int
        or status
        not in {
            STATUS_OK,
            STATUS_MALFORMED,
            STATUS_OPCODE_REJECTED,
            STATUS_PAYLOAD_REJECTED,
        }
        or type(payload) is not bytes
        or len(payload) > MAX_PAYLOAD_BYTES
        or (status != STATUS_OK and payload != b"")
    ):
        errors.fail(errors.PROTOCOL_INVALID)
    return _pack_frame(
        frame_type=FRAME_RESPONSE,
        opcode=opcode,
        status=status,
        request_id=request_id,
        payload=payload,
    )


def decode_response(
    frame: object,
    *,
    expected_opcode: int,
    expected_request_id: int,
    expected_request_payload: bytes,
) -> bytes:
    if (
        expected_opcode != OP_SYNTHETIC_PNG_DECODE
        or type(expected_request_payload) is not bytes
        or expected_request_payload != SYNTHETIC_PNG_BYTES
    ):
        errors.fail(errors.RESPONSE_INVALID)
    opcode, status, request_id, payload = _unpack_frame(
        frame, FRAME_RESPONSE, errors.RESPONSE_INVALID
    )
    if (
        opcode != expected_opcode
        or request_id != expected_request_id
        or status != STATUS_OK
        or payload != EXPECTED_DECODE_DESCRIPTOR
    ):
        errors.fail(errors.RESPONSE_INVALID)
    return payload
