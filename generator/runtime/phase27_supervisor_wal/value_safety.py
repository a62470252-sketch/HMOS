"""Exact-built-in validators with no caller-controlled membership policy."""

from __future__ import annotations

from . import errors


LOWER_HEX = frozenset("0123456789abcdef")
DIGEST_HEX_LENGTH = 64
MAX_COUNTER = (1 << 63) - 1
UNSET_TERMINAL_CHECKSUM = "<UNSET_UNTIL_AUTHENTICATED_ZERO_RESIDUAL_SEAL>"
ZERO_DIGEST = "0" * DIGEST_HEX_LENGTH


def require_exact_str(value: object) -> str:
    if type(value) is not str:
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_exact_bool(value: object) -> bool:
    if type(value) is not bool:
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_positive_int(value: object) -> int:
    if type(value) is not int or value <= 0 or value > MAX_COUNTER:
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_nonnegative_int(value: object) -> int:
    if type(value) is not int or value < 0 or value > MAX_COUNTER:
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_digest(value: object) -> str:
    if type(value) is not str or len(value) != DIGEST_HEX_LENGTH:
        errors.fail(errors.SCHEMA_INVALID)
    if any(character not in LOWER_HEX for character in value):
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_terminal_checksum(value: object, terminal_shape: object) -> str:
    require_exact_bool(terminal_shape)
    if terminal_shape is True:
        return require_digest(value)
    if type(value) is not str or value != UNSET_TERMINAL_CHECKSUM:
        errors.fail(errors.SCHEMA_INVALID)
    return value


def require_exact_tuple(value: object, length: object) -> tuple:
    if type(length) is not int or length < 0:
        errors.fail(errors.SCHEMA_INVALID)
    if type(value) is not tuple or len(value) != length:
        errors.fail(errors.SCHEMA_INVALID)
    return value
