"""Sealed operational shells; every callable fails before any other action."""

from __future__ import annotations

from . import errors


STATUS = "PREPARATION_ONLY_OPERATIONAL_LOCKED"
WIN_DLL_LOADING_IMPLEMENTED = False
NETWORK_ACQUISITION_IMPLEMENTED = False
FILESYSTEM_BUILD_IMPLEMENTED = False
PROFILE_OPERATIONS_IMPLEMENTED = False
ACL_OPERATIONS_IMPLEMENTED = False
PROCESS_OPERATIONS_IMPLEMENTED = False
ARCHIVE_EXTRACTION_IMPLEMENTED = False


def bind_native_api(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def acquire_exact_artifacts(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def extract_or_build_bundle(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def create_or_delete_profile(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def apply_or_restore_acl(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def create_or_control_process(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


class NativeBackend:
    """No constructor or method can produce operational capability."""

    __slots__ = ()

    def __new__(cls, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def load_libraries(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def create_profile(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def mutate_acl(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def launch(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)

    def cleanup(self, *_args: object, **_kwargs: object) -> "None":
        errors.fail(errors.PREPARATION_ONLY)
