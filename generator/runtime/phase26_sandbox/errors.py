"""Fixed value-free failures for Phase 26 preparation."""

from __future__ import annotations


PREPARATION_ONLY = "P26E001_PREPARATION_ONLY"
CONTRACT_INVALID = "P26E002_CONTRACT_INVALID"
ABI_INVALID = "P26E003_ABI_INVALID"
ZIP_INVALID = "P26E004_ZIP_INVALID"
EVIDENCE_INVALID = "P26E005_EVIDENCE_INVALID"
WORKER_INVALID = "P26E006_WORKER_INVALID"
UNSET_BLOCKER = "P26E007_UNSET_BLOCKER"
UNEXPECTED_FAILURE = "P26E008_UNEXPECTED_FAILURE"

ERROR_CODES = frozenset(
    {
        PREPARATION_ONLY,
        CONTRACT_INVALID,
        ABI_INVALID,
        ZIP_INVALID,
        EVIDENCE_INVALID,
        WORKER_INVALID,
        UNSET_BLOCKER,
        UNEXPECTED_FAILURE,
    }
)


class Phase26PreparationError(RuntimeError):
    """An input-independent fixed-code exception."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        selected = code if type(code) is str and code in ERROR_CODES else UNEXPECTED_FAILURE
        self.code = selected
        super().__init__(selected)

    def __repr__(self) -> str:
        return f"Phase26PreparationError({self.code!r})"


def fail(code: str) -> "None":
    raise Phase26PreparationError(code)
