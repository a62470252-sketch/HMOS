"""Fixed, redacted, input-independent Phase 27 preparation failures."""

from __future__ import annotations


PREPARATION_ONLY = "P27E001_PREPARATION_ONLY"
SCHEMA_INVALID = "P27E002_SCHEMA_INVALID"
CHAIN_INVALID = "P27E003_CHAIN_INVALID"
TRANSITION_INVALID = "P27E004_TRANSITION_INVALID"
STARTUP_QUARANTINE = "P27E005_STARTUP_QUARANTINE"
RECOVERY_INCOMPLETE = "P27E006_RECOVERY_INCOMPLETE"
RESIDUAL_STATE_PRESENT = "P27E007_RESIDUAL_STATE_PRESENT"
UNSET_BLOCKER = "P27E008_UNSET_BLOCKER"
CHAIN_TOO_LARGE = "P27E009_CHAIN_TOO_LARGE"
UNEXPECTED_FAILURE = "P27E010_UNEXPECTED_FAILURE"

ERROR_CODES = frozenset(
    {
        PREPARATION_ONLY,
        SCHEMA_INVALID,
        CHAIN_INVALID,
        TRANSITION_INVALID,
        STARTUP_QUARANTINE,
        RECOVERY_INCOMPLETE,
        RESIDUAL_STATE_PRESENT,
        UNSET_BLOCKER,
        CHAIN_TOO_LARGE,
        UNEXPECTED_FAILURE,
    }
)


class Phase27PreparationError(RuntimeError):
    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        selected = code if type(code) is str and code in ERROR_CODES else UNEXPECTED_FAILURE
        self.code = selected
        super().__init__(selected)

    def __repr__(self) -> str:
        return "Phase27PreparationError(code='REDACTED_FIXED_CODE')"


def fail(code: str) -> "None":
    raise Phase27PreparationError(code)
