"""Sealed operational shells; no capability can be constructed or bypassed."""

from __future__ import annotations

from . import errors


def mutate_profile(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def mutate_acl(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def mutate_filesystem(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def launch_process(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def create_job(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def perform_network_action(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def extract_archive(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def access_private_input(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


class OperationalSupervisor:
    __slots__ = ()

    def __new__(cls, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def launch_helper(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def persist_wal(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def recover(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def cleanup(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)
