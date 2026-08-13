"""Fixed value-safe errors for Phase 28 Stage A observation."""

from __future__ import annotations


ARTIFACT_INVALID = "PHASE28_ARTIFACT_INVALID"
ENDPOINT_INVALID = "PHASE28_ENDPOINT_INVALID"
SPDX_INVALID = "PHASE28_SPDX_INVALID"
ZIP_INVALID = "PHASE28_ZIP_INVALID"
PREPARATION_ONLY = "PHASE28_STAGE_A_PREPARATION_ONLY"

_CODES = frozenset(
    {ARTIFACT_INVALID, ENDPOINT_INVALID, SPDX_INVALID, ZIP_INVALID, PREPARATION_ONLY}
)


class Phase28StageAError(RuntimeError):
    """Error whose message is always one constant code."""

    __slots__ = ()

    def __init__(self, code: object) -> None:
        if type(code) is not str or code not in _CODES:
            code = ARTIFACT_INVALID
        super().__init__(code)


def fail(code: str) -> "None":
    raise Phase28StageAError(code)
