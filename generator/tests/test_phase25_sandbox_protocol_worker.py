from __future__ import annotations

import hashlib
from pathlib import Path
import struct
import sys
import unittest
from types import SimpleNamespace
from unittest import mock


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERATOR_ROOT / "runtime"))

from phase25_sandbox import errors, protocol, trusted_pins, worker  # noqa: E402


class _FakeDtype:
    name = "uint8"


class _FakeFlags:
    c_contiguous = True


class _FakeDecoded:
    shape = (2, 3, 3)
    dtype = _FakeDtype()
    flags = _FakeFlags()


class _FakeNumpy:
    uint8 = object()
    __file__ = r"C:\Bundle\Lib\site-packages\numpy\__init__.py"
    __version__ = "2.3.5"

    def __init__(self) -> None:
        self.calls: list[tuple[bytes, object]] = []
        self.encoded = object()

    def frombuffer(self, content: bytes, *, dtype: object) -> object:
        self.calls.append((content, dtype))
        return self.encoded


class _FakeCv2:
    IMREAD_UNCHANGED = -1
    __file__ = r"C:\Bundle\Lib\site-packages\cv2\__init__.py"
    __version__ = "4.14.0"

    def __init__(self, numpy: _FakeNumpy) -> None:
        self.numpy = numpy
        self.calls: list[tuple[object, int]] = []

    def imdecode(self, encoded: object, mode: int) -> _FakeDecoded:
        self.calls.append((encoded, mode))
        return _FakeDecoded()

    def getBuildInformation(self) -> str:
        return "General configuration\n  GUI:                           NONE\n"


class ProtocolWorkerTests(unittest.TestCase):
    def test_standalone_worker_versions_match_reviewed_authority(self) -> None:
        self.assertEqual(
            worker.EXPECTED_NUMPY_RUNTIME_VERSION,
            trusted_pins.NUMPY_VERSION,
        )
        self.assertEqual(
            worker.EXPECTED_CV2_RUNTIME_VERSION,
            trusted_pins.OPENCV_IMPORT_VERSION,
        )

    def setUp(self) -> None:
        self.numpy = _FakeNumpy()
        self.cv2 = _FakeCv2(self.numpy)
        self.request_id = 0x10203040
        self.request = protocol.encode_request(
            protocol.OP_SYNTHETIC_PNG_DECODE,
            self.request_id,
            protocol.SYNTHETIC_PNG_BYTES,
        )
        self.ack = protocol.encode_ack(
            protocol.OP_SYNTHETIC_PNG_DECODE, self.request_id
        )

    def test_compile_time_png_and_wire_contract_are_byte_identical(self) -> None:
        self.assertEqual(protocol.SYNTHETIC_PNG_BYTES, worker.SYNTHETIC_PNG_BYTES)
        self.assertEqual(protocol.SYNTHETIC_PNG_LENGTH, 74)
        self.assertEqual(worker.SYNTHETIC_PNG_LENGTH, 74)
        self.assertEqual(len(protocol.SYNTHETIC_PNG_BYTES), 74)
        digest = hashlib.sha256(protocol.SYNTHETIC_PNG_BYTES).hexdigest()
        self.assertEqual(digest, protocol.SYNTHETIC_PNG_SHA256_HEX)
        self.assertEqual(digest, worker.SYNTHETIC_PNG_SHA256_HEX)
        for name in (
            "MAGIC",
            "VERSION",
            "FRAME_REQUEST",
            "FRAME_READY",
            "FRAME_ACK",
            "FRAME_RESPONSE",
            "OP_SYNTHETIC_PNG_DECODE",
            "MAX_PAYLOAD_BYTES",
            "READY_CONTRACT_VERSION",
            "READY_BIT_GUI_PRIMITIVES_NONE",
            "READY_BIT_SYS_PATH_EXACT",
            "READY_BIT_SITE_AND_INTERPRETER_FLAGS_EXACT",
            "READY_BIT_NUMPY_VERSION_AND_ORIGIN_EXACT",
            "READY_BIT_CV2_VERSION_AND_ORIGIN_EXACT",
            "READY_REQUIRED_MASK",
            "READY_PAYLOAD",
        ):
            self.assertEqual(getattr(protocol, name), getattr(worker, name))
        self.assertEqual(protocol.READY_REQUIRED_MASK, 0x1F)
        self.assertEqual(
            protocol.READY_PAYLOAD,
            protocol.READY.pack(1, 0x1F),
        )

    def test_worker_computes_all_value_free_ready_attestation_flags(self) -> None:
        flags = SimpleNamespace(
            isolated=1,
            no_site=1,
            no_user_site=1,
            ignore_environment=1,
            dont_write_bytecode=1,
            safe_path=True,
        )
        with (
            mock.patch.object(worker.sys, "executable", r"C:\Bundle\python.exe"),
            mock.patch.object(
                worker.sys,
                "path",
                [
                    r"C:\Bundle\python313.zip",
                    r"C:\Bundle",
                    r"C:\Bundle\Lib\site-packages",
                ],
            ),
            mock.patch.object(worker.sys, "flags", flags),
            mock.patch.object(worker.sys, "modules", {}),
        ):
            attestation = worker._collect_ready_attestation(self.cv2, self.numpy)
        self.assertEqual(attestation, worker.EXPECTED_READY_ATTESTATION)

    def test_any_missing_ready_attestation_bit_blocks_ready_and_decode(self) -> None:
        for index in range(len(worker.EXPECTED_READY_ATTESTATION)):
            values = list(worker.EXPECTED_READY_ATTESTATION)
            values[index] = False
            ready, context, failure = worker.prepare_after_imports(
                self.request,
                module_loader=lambda: (self.cv2, self.numpy),
                attestation_collector=lambda _cv2, _numpy, value=tuple(values): value,
            )
            self.assertEqual((ready, context), (b"", None))
            self.assertTrue(failure)
            self.assertEqual(self.cv2.calls, [])
        bad_ready = protocol.HEADER.pack(
            protocol.MAGIC,
            protocol.VERSION,
            protocol.FRAME_READY,
            protocol.OP_SYNTHETIC_PNG_DECODE,
            protocol.STATUS_OK,
            self.request_id,
            protocol.READY.size,
        ) + protocol.READY.pack(1, protocol.READY_REQUIRED_MASK ^ 1)
        with self.assertRaises(errors.Phase25SandboxError):
            protocol.decode_ready(
                bad_ready,
                expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
                expected_request_id=self.request_id,
            )

    def test_import_ready_ack_then_exactly_one_imdecode_and_no_pixels(self) -> None:
        self.assertNotIn("cv2", sys.modules)
        ready, context, failure = worker.prepare_after_imports(
            self.request,
            module_loader=lambda: (self.cv2, self.numpy),
            attestation_collector=lambda _cv2, _numpy: (
                worker.EXPECTED_READY_ATTESTATION
            ),
        )
        self.assertEqual(failure, b"")
        self.assertEqual(self.cv2.calls, [])
        protocol.decode_ready(
            ready,
            expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
            expected_request_id=self.request_id,
        )
        response = worker.finish_after_ack(self.ack, context)
        payload = protocol.decode_response(
            response,
            expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
            expected_request_id=self.request_id,
            expected_request_payload=protocol.SYNTHETIC_PNG_BYTES,
        )
        self.assertEqual(len(self.cv2.calls), 1)
        self.assertEqual(self.cv2.calls[0], (self.numpy.encoded, -1))
        self.assertEqual(self.numpy.calls, [(protocol.SYNTHETIC_PNG_BYTES, self.numpy.uint8)])
        self.assertEqual(payload, protocol.EXPECTED_DECODE_DESCRIPTOR)
        self.assertNotIn(protocol.SYNTHETIC_PNG_BYTES, response)
        self.assertNotIn("cv2", sys.modules)
        self.assertNotIn("numpy", sys.modules)

    def test_bad_ack_never_calls_decoder(self) -> None:
        ready, context, failure = worker.prepare_after_imports(
            self.request,
            module_loader=lambda: (self.cv2, self.numpy),
            attestation_collector=lambda _cv2, _numpy: (
                worker.EXPECTED_READY_ATTESTATION
            ),
        )
        self.assertTrue(ready)
        self.assertFalse(failure)
        response = worker.finish_after_ack(self.ack + b"X", context)
        self.assertEqual(self.cv2.calls, [])
        self.assertEqual(protocol.HEADER.unpack(response[: protocol.HEADER.size])[4], protocol.STATUS_MALFORMED)

    def test_private_or_noncanonical_payload_is_rejected_without_import(self) -> None:
        sentinel = b"PRIVATE-REAL-PNG-SENTINEL"
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            protocol.encode_request(
                protocol.OP_SYNTHETIC_PNG_DECODE,
                self.request_id,
                sentinel,
            )
        self.assertEqual(caught.exception.code, errors.REQUEST_REJECTED)
        raw = protocol.HEADER.pack(
            protocol.MAGIC,
            protocol.VERSION,
            protocol.FRAME_REQUEST,
            protocol.OP_SYNTHETIC_PNG_DECODE,
            0,
            self.request_id,
            len(sentinel),
        ) + sentinel
        calls = 0

        def loader():
            nonlocal calls
            calls += 1
            return self.cv2, self.numpy

        ready, context, response = worker.prepare_after_imports(
            raw,
            module_loader=loader,
            attestation_collector=lambda _cv2, _numpy: (
                worker.EXPECTED_READY_ATTESTATION
            ),
        )
        self.assertEqual((ready, context), (b"", None))
        self.assertEqual(calls, 0)
        self.assertNotIn(sentinel, response)

    def test_seven_malformed_or_injection_shapes_fail_closed(self) -> None:
        header = protocol.HEADER
        cases = (
            b"",
            self.request[:-1],
            self.request + b"TRAILING",
            header.pack(b"BAD!", 1, 1, 1, 0, 1, 0),
            header.pack(protocol.MAGIC, 2, 1, 1, 0, 1, 0),
            header.pack(protocol.MAGIC, 1, 1, 9, 0, 1, 0),
            header.pack(protocol.MAGIC, 1, 1, 1, 0, 0, 0),
        )
        self.assertEqual(len(cases), 7)
        for case in cases:
            with self.subTest(length=len(case)):
                ready, context, response = worker.prepare_after_imports(
                    case,
                    module_loader=lambda: self.fail("loader must not run"),
                    attestation_collector=lambda _cv2, _numpy: self.fail(
                        "attestation must not run"
                    ),
                )
                self.assertEqual((ready, context), (b"", None))
                self.assertLessEqual(len(response), protocol.MAX_FRAME_BYTES)

    def test_result_schema_rejects_request_mismatch_and_pixel_payload(self) -> None:
        response = protocol.encode_response(
            opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
            request_id=self.request_id,
            status=protocol.STATUS_OK,
            payload=protocol.EXPECTED_DECODE_DESCRIPTOR,
        )
        with self.assertRaises(errors.Phase25SandboxError):
            protocol.decode_response(
                response,
                expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
                expected_request_id=self.request_id,
                expected_request_payload=b"PRIVATE",
            )
        forged = protocol.HEADER.pack(
            protocol.MAGIC,
            protocol.VERSION,
            protocol.FRAME_RESPONSE,
            protocol.OP_SYNTHETIC_PNG_DECODE,
            0,
            self.request_id,
            len(protocol.SYNTHETIC_PNG_BYTES),
        ) + protocol.SYNTHETIC_PNG_BYTES
        with self.assertRaises(errors.Phase25SandboxError):
            protocol.decode_response(
                forged,
                expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
                expected_request_id=self.request_id,
                expected_request_payload=protocol.SYNTHETIC_PNG_BYTES,
            )

    def test_worker_source_has_no_os_resource_or_image_transform_surface(self) -> None:
        source = (
            GENERATOR_ROOT / "runtime" / "phase25_sandbox" / "worker.py"
        ).read_text(encoding="utf-8")
        for forbidden in (
            "import os",
            "import socket",
            "import subprocess",
            "import pathlib",
            "import ctypes",
            "import importlib",
            "open(",
            ".imread(",
            ".imwrite(",
            ".imencode(",
            ".resize(",
            ".warpPerspective(",
            ".imshow(",
            "getenv",
            "os.environ",
            "GetEnvironmentVariable",
            "eval(",
            "exec(",
        ):
            self.assertNotIn(forbidden, source)
        self.assertEqual(source.count(".imdecode("), 1)
        self.assertEqual(source.count("IMREAD_UNCHANGED"), 2)  # docstring + call


if __name__ == "__main__":
    unittest.main()
