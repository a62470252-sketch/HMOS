from __future__ import annotations

import json
import sys
import unittest

sys.path.insert(0, str(__file__).rsplit("\\generator\\tests\\", 1)[0])

from generator.runtime.phase28_stage_a import errors, pins, spdx_observer, transport


def spdx_bytes(**changes: object) -> bytes:
    root: dict[str, object] = {
        "spdxVersion": "SPDX-2.3",
        "SPDXID": "SPDXRef-DOCUMENT",
        "dataLicense": "CC0-1.0",
        "name": "synthetic-cpython-sidecar",
        "documentNamespace": "https://spdx.example.invalid/synthetic",
        "packages": [{"SPDXID": "SPDXRef-Package", "name": "python"}],
        "files": [],
        "relationships": [
            {
                "spdxElementId": "SPDXRef-DOCUMENT",
                "relationshipType": "DESCRIBES",
                "relatedSpdxElement": "SPDXRef-Package",
            }
        ],
    }
    root.update(changes)
    return json.dumps(root, separators=(",", ":")).encode("utf-8")


def exact_injected(payload: bytes) -> transport.InjectedArtifact:
    pin = pins.PIN_BY_KEY[pins.SPDX_KEY]
    if len(payload) > pin.byte_size:
        raise AssertionError("fixture too large")
    return transport.InjectedArtifact(pin.key, payload + b" " * (pin.byte_size - len(payload)))


class SpdxTests(unittest.TestCase):
    def observe(self, payload: bytes):
        return spdx_observer.observe_cpython_spdx(exact_injected(payload))

    def test_supported_exact_versions(self):
        for version in sorted(spdx_observer.SUPPORTED_SPDX_VERSIONS):
            result = self.observe(spdx_bytes(spdxVersion=version))
            self.assertEqual(result.byte_size, 15_341)
            self.assertEqual(result.spdx_version, version)
            self.assertEqual(result.package_count, 1)
            self.assertEqual(result.relationship_count, 1)

    def test_version_prefix_and_required_document_fields_rejected(self):
        invalid = (
            spdx_bytes(spdxVersion="SPDX-2.evil"),
            spdx_bytes(spdxVersion="SPDX-2.4"),
            spdx_bytes(SPDXID=1),
            spdx_bytes(dataLicense=True),
            spdx_bytes(documentNamespace=1),
            spdx_bytes(name=""),
            b'{"spdxVersion":"SPDX-2.3","spdxVersion":"SPDX-2.2"}',
            b'{"spdxVersion":NaN}',
        )
        for payload in invalid:
            with self.assertRaisesRegex(errors.Phase28StageAError, errors.SPDX_INVALID):
                self.observe(payload)

    def test_package_file_and_relationship_required_fields_rejected(self):
        invalid = (
            spdx_bytes(packages=[{}]),
            spdx_bytes(packages=[{"SPDXID": "x"}]),
            spdx_bytes(packages=[{"SPDXID": 1, "name": "x"}]),
            spdx_bytes(files=[{}]),
            spdx_bytes(files=[{"SPDXID": "x"}]),
            spdx_bytes(relationships=[{}]),
            spdx_bytes(relationships=[{"spdxElementId": "x"}]),
            spdx_bytes(relationships=[{"spdxElementId": "x", "relationshipType": 1, "relatedSpdxElement": "y"}]),
        )
        for payload in invalid:
            with self.assertRaisesRegex(errors.Phase28StageAError, errors.SPDX_INVALID):
                self.observe(payload)

    def test_collection_shape_and_exact_size_rejected(self):
        deep: object = "leaf"
        for _ in range(spdx_observer.MAX_SPDX_DEPTH + 2):
            deep = {"x": deep}
        for payload in (
            spdx_bytes(extra=deep),
            spdx_bytes(packages=[]),
            spdx_bytes(relationships=[]),
            spdx_bytes(packages=[{}] * (spdx_observer.MAX_SPDX_PACKAGES + 1)),
        ):
            with self.assertRaisesRegex(errors.Phase28StageAError, errors.SPDX_INVALID):
                self.observe(payload)
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
            spdx_observer.observe_cpython_spdx(transport.InjectedArtifact(pins.SPDX_KEY, spdx_bytes()))


if __name__ == "__main__":
    unittest.main()
