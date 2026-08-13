"""Exact accepted publication pins; no acquisition implementation lives here."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import SplitResult, urlsplit

from . import errors


@dataclass(frozen=True, slots=True)
class ArtifactPin:
    key: str
    url: str
    host: str
    path: str
    byte_size: int
    max_bytes: int
    sha256: str | None
    kind: str


@dataclass(frozen=True, slots=True)
class AcquisitionPolicy:
    scheme: str
    proxy_allowed: bool
    redirects_allowed: bool
    authentication_allowed: bool
    endpoint_count: int


ACQUISITION_POLICY = AcquisitionPolicy("https", False, False, False, 4)


_CPYTHON = ArtifactPin(
    "cpython_archive",
    "https://www.python.org/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip",
    "www.python.org",
    "/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip",
    11_009_825,
    11_009_825,
    "d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf",
    "archive",
)
_NUMPY = ArtifactPin(
    "numpy_archive",
    "https://files.pythonhosted.org/packages/0c/88/e2eaa6cffb115b85ed7c7c87775cb8bcf0816816bc98ca8dbfa2ee33fe6e/numpy-2.3.5-cp313-cp313-win_amd64.whl",
    "files.pythonhosted.org",
    "/packages/0c/88/e2eaa6cffb115b85ed7c7c87775cb8bcf0816816bc98ca8dbfa2ee33fe6e/numpy-2.3.5-cp313-cp313-win_amd64.whl",
    12_779_090,
    12_779_090,
    "00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b",
    "archive",
)
_OPENCV = ArtifactPin(
    "opencv_archive",
    "https://files.pythonhosted.org/packages/ad/8d/db8673846ee53cbb5de4c2b4decc11cf733e203eb7d5146297869f69bd48/opencv_python_headless-4.14.0.94-cp37-abi3-win_amd64.whl",
    "files.pythonhosted.org",
    "/packages/ad/8d/db8673846ee53cbb5de4c2b4decc11cf733e203eb7d5146297869f69bd48/opencv_python_headless-4.14.0.94-cp37-abi3-win_amd64.whl",
    41_028_030,
    41_028_030,
    "cbed65415b8f6a9541c705afe3e64795840524d0ff3bc58f507826284a1dc64b",
    "archive",
)
_SPDX = ArtifactPin(
    "cpython_spdx",
    "https://www.python.org/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip.spdx.json",
    "www.python.org",
    "/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip.spdx.json",
    15_341,
    15_341,
    None,
    "spdx",
)

ARTIFACT_PINS = (_CPYTHON, _NUMPY, _OPENCV, _SPDX)
PIN_BY_KEY = {item.key: item for item in ARTIFACT_PINS}
ARCHIVE_KEYS = ("cpython_archive", "numpy_archive", "opencv_archive")
SPDX_KEY = "cpython_spdx"


def validate_pin(pin: object) -> ArtifactPin:
    if type(pin) is not ArtifactPin:
        errors.fail(errors.ARTIFACT_INVALID)
    if (
        type(pin.key) is not str
        or type(pin.url) is not str
        or type(pin.host) is not str
        or type(pin.path) is not str
        or type(pin.byte_size) is not int
        or type(pin.max_bytes) is not int
        or (pin.sha256 is not None and type(pin.sha256) is not str)
        or type(pin.kind) is not str
    ):
        errors.fail(errors.ARTIFACT_INVALID)
    canonical = PIN_BY_KEY.get(pin.key)
    if canonical is None or pin != canonical:
        errors.fail(errors.ARTIFACT_INVALID)
    parsed: SplitResult = urlsplit(pin.url)
    if (
        parsed.scheme != "https"
        or parsed.hostname != pin.host
        or parsed.netloc != pin.host
        or parsed.path != pin.path
        or parsed.query
        or parsed.fragment
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port is not None
        or not pin.path.startswith("/")
        or "//" in pin.path
        or "%" in pin.url
        or pin.byte_size <= 0
        or pin.max_bytes != pin.byte_size
    ):
        errors.fail(errors.ENDPOINT_INVALID)
    if pin.kind == "archive":
        if type(pin.sha256) is not str or len(pin.sha256) != 64:
            errors.fail(errors.ARTIFACT_INVALID)
    elif pin.kind == "spdx":
        if pin.sha256 is not None:
            errors.fail(errors.ARTIFACT_INVALID)
    else:
        errors.fail(errors.ARTIFACT_INVALID)
    return pin


def validate_all_pins() -> tuple[ArtifactPin, ...]:
    policy = ACQUISITION_POLICY
    if (
        type(policy) is not AcquisitionPolicy
        or policy.scheme != "https"
        or policy.proxy_allowed is not False
        or policy.redirects_allowed is not False
        or policy.authentication_allowed is not False
        or policy.endpoint_count != 4
        or len(ARTIFACT_PINS) != 4
        or len(PIN_BY_KEY) != 4
    ):
        errors.fail(errors.ARTIFACT_INVALID)
    return tuple(validate_pin(item) for item in ARTIFACT_PINS)
