"""Immutable review facts and deliberately unresolved Phase 26 facts."""

from __future__ import annotations

from dataclasses import dataclass

from . import errors


SOURCE_PHASE25_COMMIT = "d508e83fcd368a9c4f566a2ab3ad80854d08e359"
UNSET = "<UNSET_PENDING_PHASE27_OBSERVATION_AND_REVIEW>"

CPYTHON_SPDX_URL = (
    "https://www.python.org/ftp/python/3.13.15/"
    "python-3.13.15-embed-amd64.zip.spdx.json"
)
CPYTHON_SPDX_SIZE_BYTES = 15_341
CPYTHON_SPDX_SHA256 = UNSET

CPYTHON_ARCHIVE_TOPOLOGY_SHA256 = UNSET
NUMPY_ARCHIVE_TOPOLOGY_SHA256 = UNSET
OPENCV_ARCHIVE_TOPOLOGY_SHA256 = UNSET

PHASE25_WORKER_RELATIVE_PATH = "generator/runtime/phase25_sandbox/worker.py"
PHASE25_WORKER_SIZE_BYTES = 11_230
PHASE25_WORKER_SHA256 = (
    "0f7cc72faece50eb3aa5f7608ebaab57d59954fbdbaf0d6c830a3946357b1e3b"
)
PHASE25_TRUSTED_PINS_RELATIVE_PATH = (
    "generator/runtime/phase25_sandbox/trusted_pins.py"
)
PHASE25_TRUSTED_PINS_SIZE_BYTES = 9_054
PHASE25_TRUSTED_PINS_SHA256 = (
    "9b3ebe9ef81df8deab62b6b79709d4f31f99ac6f2a3d8a1331b86117a6e1e5d5"
)

EXACT_ARCHIVE_TOPOLOGIES_SET = False
PHASE27_SUPERVISOR_WAL_ACCEPTED = False
OPERATIONAL_BACKEND_ACCEPTED = False


@dataclass(frozen=True, slots=True)
class UnsetReviewState:
    exact_archive_topologies_set: bool
    cpython_spdx_sha256_set: bool
    phase27_supervisor_wal_accepted: bool
    operational_backend_accepted: bool


def review_state() -> UnsetReviewState:
    return UnsetReviewState(
        exact_archive_topologies_set=False,
        cpython_spdx_sha256_set=False,
        phase27_supervisor_wal_accepted=False,
        operational_backend_accepted=False,
    )


def require_operational_readiness() -> "None":
    errors.fail(errors.UNSET_BLOCKER)
