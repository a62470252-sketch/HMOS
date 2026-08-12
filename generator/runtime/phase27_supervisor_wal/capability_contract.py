"""Opaque non-serializable placeholder; it conveys no authority."""

from __future__ import annotations

from . import errors


CAPABILITY_ISSUANCE_IMPLEMENTED = False


class OpaqueCapability:
    __slots__ = ()
    __hash__ = None

    def __new__(cls, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __repr__(self) -> str:
        return "OpaqueCapability(status='REDACTED_NO_AUTHORITY')"

    def __bool__(self) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __eq__(self, _other: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __reduce__(self) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __reduce_ex__(self, _protocol: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __getstate__(self) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __setstate__(self, _state: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __copy__(self) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def __deepcopy__(self, _memo: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)


def issue_capability(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
