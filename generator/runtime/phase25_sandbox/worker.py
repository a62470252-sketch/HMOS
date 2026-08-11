"""One-shot worker for one reviewed pathless synthetic PNG byte constant.

The child imports pinned NumPy/OpenCV, emits a fixed readiness frame, and
waits. Only after the parent validates the live module closure and sends the
matching ACK does the worker call exactly one `cv2.imdecode` with
`IMREAD_UNCHANGED`. It returns shape/type/channel/contiguity only, never pixels.
"""

from __future__ import annotations

import struct
import sys


EXPECTED_NUMPY_RUNTIME_VERSION = "2.3.5"
EXPECTED_CV2_RUNTIME_VERSION = "4.14.0"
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
READY_BITS = (
    READY_BIT_GUI_PRIMITIVES_NONE,
    READY_BIT_SYS_PATH_EXACT,
    READY_BIT_SITE_AND_INTERPRETER_FLAGS_EXACT,
    READY_BIT_NUMPY_VERSION_AND_ORIGIN_EXACT,
    READY_BIT_CV2_VERSION_AND_ORIGIN_EXACT,
)
READY_REQUIRED_MASK = sum(READY_BITS)
READY_PAYLOAD = READY.pack(READY_CONTRACT_VERSION, READY_REQUIRED_MASK)
EXPECTED_READY_ATTESTATION = (True, True, True, True, True)
DECODE_DESCRIPTOR = struct.Struct(">HHBBB")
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


def _response(opcode: int, request_id: int, status: int, payload: bytes) -> bytes:
    return HEADER.pack(
        MAGIC,
        VERSION,
        FRAME_RESPONSE,
        opcode,
        status,
        request_id,
        len(payload),
    ) + payload


def _ready(request_id: int, attestation: object) -> bytes:
    if (
        type(attestation) is not tuple
        or len(attestation) != len(EXPECTED_READY_ATTESTATION)
        or any(type(value) is not bool for value in attestation)
    ):
        raise RuntimeError("P25_WORKER_ATTESTATION_REJECTED")
    mask = sum(bit for bit, value in zip(READY_BITS, attestation) if value)
    payload = READY.pack(READY_CONTRACT_VERSION, mask)
    return HEADER.pack(
        MAGIC,
        VERSION,
        FRAME_READY,
        OP_SYNTHETIC_PNG_DECODE,
        STATUS_OK,
        request_id,
        len(payload),
    ) + payload


def _fixed_error(status: int) -> bytes:
    return _response(OP_SYNTHETIC_PNG_DECODE, 1, status, b"")


def _decode_with_modules(cv2_module: object, numpy_module: object) -> bytes:
    """Call only frombuffer + one imdecode, then discard the decoded array."""

    try:
        encoded = numpy_module.frombuffer(SYNTHETIC_PNG_BYTES, dtype=numpy_module.uint8)
        decoded = cv2_module.imdecode(encoded, cv2_module.IMREAD_UNCHANGED)
        valid = (
            decoded is not None
            and type(decoded.shape) is tuple
            and decoded.shape == (2, 3, 3)
            and getattr(decoded.dtype, "name", None) == "uint8"
            and getattr(decoded.flags, "c_contiguous", None) is True
        )
    except BaseException:
        valid = False
    if not valid:
        raise RuntimeError("P25_WORKER_DECODE_REJECTED")
    return DECODE_DESCRIPTOR.pack(3, 2, 1, 3, 1)


def _load_native_modules() -> tuple[object, object]:
    # Lazy import occurs only in the future pinned child. Phase 25 tests inject
    # fakes and prove neither package appears in sys.modules.
    import cv2 as cv2_module
    import numpy as numpy_module

    return cv2_module, numpy_module


def _exact_descendant(value: object, root: str) -> bool:
    return (
        type(value) is str
        and value.startswith(root + "\\")
        and "/" not in value
        and "\\.\\" not in value
        and "\\..\\" not in value
        and not value.endswith((".", " "))
    )


def _collect_ready_attestation(
    cv2_module: object, numpy_module: object
) -> tuple[bool, bool, bool, bool, bool]:
    """Compute five value-free flags; host rechecks module paths independently."""

    executable = sys.executable
    bundle_root = ""
    if (
        type(executable) is str
        and executable.endswith("\\python.exe")
        and "/" not in executable
    ):
        bundle_root = executable[: -len("\\python.exe")]
    expected_sys_path = (
        bundle_root + "\\python313.zip",
        bundle_root,
        bundle_root + "\\Lib\\site-packages",
    )
    try:
        build_information = cv2_module.getBuildInformation()
    except BaseException:
        build_information = None
    gui_none = type(build_information) is str and any(
        line.partition(":")[0].strip() == "GUI"
        and line.partition(":")[2].strip() == "NONE"
        for line in build_information.splitlines()
    )
    sys_path_exact = bool(bundle_root) and tuple(sys.path) == expected_sys_path
    flags = sys.flags
    site_and_flags_exact = (
        getattr(flags, "isolated", 0) == 1
        and getattr(flags, "no_site", 0) == 1
        and getattr(flags, "no_user_site", 0) == 1
        and getattr(flags, "ignore_environment", 0) == 1
        and getattr(flags, "dont_write_bytecode", 0) == 1
        and getattr(flags, "safe_path", False) is True
        and "site" not in sys.modules
    )
    numpy_origin = (
        getattr(numpy_module, "__version__", None) == EXPECTED_NUMPY_RUNTIME_VERSION
        and _exact_descendant(getattr(numpy_module, "__file__", None), bundle_root)
    )
    cv2_origin = (
        getattr(cv2_module, "__version__", None) == EXPECTED_CV2_RUNTIME_VERSION
        and _exact_descendant(getattr(cv2_module, "__file__", None), bundle_root)
    )
    return (
        gui_none,
        sys_path_exact,
        site_and_flags_exact,
        numpy_origin,
        cv2_origin,
    )


def _parse_request(frame: object) -> tuple[int, bytes] | None:
    if type(frame) is not bytes or not HEADER.size <= len(frame) <= MAX_FRAME_BYTES:
        return None
    try:
        magic, version, frame_type, opcode, status, request_id, length = HEADER.unpack(
            frame[: HEADER.size]
        )
    except BaseException:
        return None
    payload = frame[HEADER.size :]
    if (
        magic != MAGIC
        or version != VERSION
        or frame_type != FRAME_REQUEST
        or opcode != OP_SYNTHETIC_PNG_DECODE
        or status != STATUS_OK
        or request_id == 0
        or length != len(payload)
        or length > MAX_PAYLOAD_BYTES
        or payload != SYNTHETIC_PNG_BYTES
    ):
        return None
    return request_id, payload


def prepare_after_imports(
    frame: object, *, module_loader: object, attestation_collector: object
) -> tuple[bytes, tuple[int, object, object] | None, bytes]:
    """Validate request, import dependencies, then pause at READY."""

    parsed = _parse_request(frame)
    if parsed is None:
        return b"", None, _fixed_error(STATUS_MALFORMED)
    request_id, _payload = parsed
    try:
        loaded = module_loader()
        if type(loaded) is not tuple or len(loaded) != 2:
            raise RuntimeError("P25_WORKER_IMPORT_REJECTED")
        cv2_module, numpy_module = loaded
        attestation = attestation_collector(cv2_module, numpy_module)
        if attestation != EXPECTED_READY_ATTESTATION:
            raise RuntimeError("P25_WORKER_ATTESTATION_REJECTED")
    except BaseException:
        return b"", None, _fixed_error(STATUS_PAYLOAD_REJECTED)
    return _ready(request_id, attestation), (request_id, cv2_module, numpy_module), b""


def finish_after_ack(ack: object, context: object) -> bytes:
    """Validate ACK, then and only then perform the single in-memory decode."""

    if type(context) is not tuple or len(context) != 3:
        return _fixed_error(STATUS_MALFORMED)
    request_id, cv2_module, numpy_module = context
    if type(ack) is not bytes or len(ack) != HEADER.size:
        return _fixed_error(STATUS_MALFORMED)
    try:
        fields = HEADER.unpack(ack)
    except BaseException:
        return _fixed_error(STATUS_MALFORMED)
    if fields != (
        MAGIC,
        VERSION,
        FRAME_ACK,
        OP_SYNTHETIC_PNG_DECODE,
        STATUS_OK,
        request_id,
        0,
    ):
        return _fixed_error(STATUS_MALFORMED)
    try:
        descriptor = _decode_with_modules(cv2_module, numpy_module)
    except BaseException:
        return _response(
            OP_SYNTHETIC_PNG_DECODE,
            request_id,
            STATUS_PAYLOAD_REJECTED,
            b"",
        )
    return _response(OP_SYNTHETIC_PNG_DECODE, request_id, STATUS_OK, descriptor)


def process_request_with_mocked_modules(
    frame: object, *, ack: bytes, cv2_module: object, numpy_module: object
) -> tuple[bytes, bytes]:
    """Focused synthetic-test helper; never imports native dependencies."""

    ready, context, failure = prepare_after_imports(
        frame,
        module_loader=lambda: (cv2_module, numpy_module),
        attestation_collector=lambda _cv2, _numpy: EXPECTED_READY_ATTESTATION,
    )
    if failure:
        return ready, failure
    return ready, finish_after_ack(ack, context)


def _read_exact(stream: object, count: int) -> bytes | None:
    parts = bytearray()
    while len(parts) < count:
        block = stream.read(count - len(parts))
        if type(block) is not bytes or not block:
            return None
        parts.extend(block)
    return bytes(parts)


def _read_frame(stream: object) -> bytes | None:
    header = _read_exact(stream, HEADER.size)
    if header is None:
        return None
    try:
        length = HEADER.unpack(header)[6]
    except BaseException:
        return None
    if length > MAX_PAYLOAD_BYTES:
        return None
    payload = _read_exact(stream, length)
    if payload is None and length:
        return None
    return header + (payload or b"")


def main() -> int:
    """One request, import/READY pause, ACK, one decode/result, then exit."""

    if len(sys.argv) != 1:
        failure = _fixed_error(STATUS_MALFORMED)
        ready = b""
        context = None
    else:
        request = _read_frame(sys.stdin.buffer)
        ready, context, failure = prepare_after_imports(
            request,
            module_loader=_load_native_modules,
            attestation_collector=_collect_ready_attestation,
        )
    try:
        if failure:
            sys.stdout.buffer.write(failure)
            sys.stdout.buffer.flush()
            return 2
        sys.stdout.buffer.write(ready)
        sys.stdout.buffer.flush()
        ack = _read_frame(sys.stdin.buffer)
        response = finish_after_ack(ack, context)
        sys.stdout.buffer.write(response)
        sys.stdout.buffer.flush()
    except BaseException:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
