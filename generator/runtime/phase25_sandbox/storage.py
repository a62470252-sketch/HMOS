"""Mock-only ACL/write proof for a fixed-name, newly created transient profile."""

from __future__ import annotations

from pathlib import PureWindowsPath

from . import errors
from . import trusted_pins
from .builder import PreparedBundle, validate_absolute_windows_path


FILESYSTEM_DENY_WRITE_MASK = 0x000D0156
BUNDLE_ALLOW_READ_EXECUTE_MASK = 0x001200A9
ACL_POLICY_VERSION = "hmos.phase25.fs-acl.v1"
REGISTRY_ISOLATION_STATUS = "UNPROVEN_TRANSIENT_PROFILE_CLEANUP_REQUIRED"
APPCONTAINER_TEMP_LEAF = "Temp"


def _deny_opaque_serialization(*_args: object, **_kwargs: object) -> "None":
    raise TypeError(errors.OPAQUE_SERIALIZATION_DENIED)


class StorageIsolationEvidence:
    __slots__ = (
        "invocation_moniker",
        "profile_root",
        "profile_temp_root",
        "profile_tmp_root",
        "bundle_root",
        "profile_created_for_invocation",
        "profile_preexisted",
        "preexisting_profile_absence_queried_by_exact_moniker",
        "profile_root_non_reparse",
        "temp_root_non_reparse",
        "bundle_root_non_reparse",
        "profile_inheritable_deny_write_acl",
        "profile_acl_protected",
        "profile_deny_write_mask",
        "profile_deny_ace_exact_sid",
        "profile_deny_ace_object_container_inherit",
        "bundle_sid_rx_only_acl",
        "bundle_acl_protected",
        "bundle_allow_read_execute_mask",
        "bundle_allow_ace_exact_sid",
        "bundle_allow_ace_object_container_inherit",
        "bundle_write_ace_absent",
        "profile_owner_control_preserved",
        "bundle_owner_control_preserved",
        "host_system_full_control_preserved",
        "restore_descriptor_captured",
        "acl_policy_version",
        "profile_security_descriptor_sha256",
        "bundle_security_descriptor_sha256",
        "profile_restore_descriptor_sha256",
        "bundle_restore_descriptor_sha256",
        "appcontainer_sid_sha256",
        "security_descriptor_hashes_recomputed",
        "profile_folder_path_from_api",
        "profile_folder_sid_equal",
        "child_temp_resolution_verified",
        "child_tmp_resolution_verified",
        "profile_bundle_disjoint",
        "profile_root_write_denied",
        "profile_temp_write_denied",
        "bundle_root_write_denied",
        "bundle_child_write_denied",
        "probe_used_exact_appcontainer_token",
        "unapproved_writable_filesystem_handle_count",
        "acl_identity_stable",
        "cleanup_scope_exact_created_profile",
        "delete_profile_after_batch_required",
    )

    def __init__(self, **values: object) -> None:
        if set(values) != set(self.__slots__):
            errors.fail(errors.FILE_EVIDENCE_INVALID)
        for name in self.__slots__:
            object.__setattr__(self, name, values[name])

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("storage evidence is immutable")

    __copy__ = _deny_opaque_serialization
    __deepcopy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return "StorageIsolationEvidence(status='OPAQUE_DENY_WRITE_PROOF')"


class ValidatedStoragePolicy:
    __slots__ = (
        "invocation_moniker",
        "profile_root",
        "profile_temp_root",
        "profile_tmp_root",
        "bundle_root",
        "profile_restore_descriptor_sha256",
        "bundle_restore_descriptor_sha256",
        "appcontainer_sid_sha256",
        "acl_policy_version",
        "zero_unapproved_writable_filesystem_handles",
        "bundle_rx_only",
        "profile_write_denied",
        "temp_write_denied",
        "cleanup_only_created_profile",
        "registry_isolation_status",
        "delete_profile_after_batch_required",
    )

    def __init__(self, **values: object) -> None:
        for name in self.__slots__:
            object.__setattr__(self, name, values[name])

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("storage policy is immutable")

    __copy__ = _deny_opaque_serialization
    __deepcopy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return "ValidatedStoragePolicy(status='WRITE_DENIED')"


def validate_storage_isolation(
    evidence: object, *, prepared_bundle: PreparedBundle
) -> ValidatedStoragePolicy:
    if type(evidence) is not StorageIsolationEvidence or type(
        prepared_bundle
    ) is not PreparedBundle:
        errors.fail(errors.FILE_EVIDENCE_INVALID)
    moniker = evidence.invocation_moniker
    if type(moniker) is not str or moniker != trusted_pins.APPCONTAINER_MONIKER:
        errors.fail(errors.POLICY_INVALID)
    profile = validate_absolute_windows_path(evidence.profile_root)
    temp = validate_absolute_windows_path(evidence.profile_temp_root)
    tmp = validate_absolute_windows_path(evidence.profile_tmp_root)
    bundle = validate_absolute_windows_path(evidence.bundle_root)
    expected_temp = validate_absolute_windows_path(
        str(PureWindowsPath(profile).joinpath(APPCONTAINER_TEMP_LEAF))
    )
    profile_casefold = profile.casefold()
    bundle_casefold = bundle.casefold()
    paths_disjoint = not (
        profile_casefold == bundle_casefold
        or bundle_casefold.startswith(profile_casefold + "\\")
        or profile_casefold.startswith(bundle_casefold + "\\")
    )
    if (
        bundle_casefold != prepared_bundle.bundle_root.casefold()
        or temp.casefold() != expected_temp.casefold()
        or tmp.casefold() != expected_temp.casefold()
        or paths_disjoint is not True
        or evidence.profile_created_for_invocation is not True
        or evidence.profile_preexisted is not False
        or evidence.preexisting_profile_absence_queried_by_exact_moniker is not True
        or evidence.profile_root_non_reparse is not True
        or evidence.temp_root_non_reparse is not True
        or evidence.bundle_root_non_reparse is not True
        or evidence.profile_inheritable_deny_write_acl is not True
        or evidence.profile_acl_protected is not True
        or type(evidence.profile_deny_write_mask) is not int
        or evidence.profile_deny_write_mask != FILESYSTEM_DENY_WRITE_MASK
        or evidence.profile_deny_ace_exact_sid is not True
        or evidence.profile_deny_ace_object_container_inherit is not True
        or evidence.bundle_sid_rx_only_acl is not True
        or evidence.bundle_acl_protected is not True
        or type(evidence.bundle_allow_read_execute_mask) is not int
        or evidence.bundle_allow_read_execute_mask != BUNDLE_ALLOW_READ_EXECUTE_MASK
        or evidence.bundle_allow_ace_exact_sid is not True
        or evidence.bundle_allow_ace_object_container_inherit is not True
        or evidence.bundle_write_ace_absent is not True
        or evidence.profile_owner_control_preserved is not True
        or evidence.bundle_owner_control_preserved is not True
        or evidence.host_system_full_control_preserved is not True
        or evidence.restore_descriptor_captured is not True
        or type(evidence.acl_policy_version) is not str
        or evidence.acl_policy_version != ACL_POLICY_VERSION
        or not _is_sha256(evidence.profile_security_descriptor_sha256)
        or not _is_sha256(evidence.bundle_security_descriptor_sha256)
        or not _is_sha256(evidence.profile_restore_descriptor_sha256)
        or not _is_sha256(evidence.bundle_restore_descriptor_sha256)
        or not _is_sha256(evidence.appcontainer_sid_sha256)
        or evidence.security_descriptor_hashes_recomputed is not True
        or evidence.profile_folder_path_from_api is not True
        or evidence.profile_folder_sid_equal is not True
        or evidence.child_temp_resolution_verified is not True
        or evidence.child_tmp_resolution_verified is not True
        or type(evidence.profile_bundle_disjoint) is not bool
        or evidence.profile_bundle_disjoint is not paths_disjoint
        or evidence.profile_root_write_denied is not True
        or evidence.profile_temp_write_denied is not True
        or evidence.bundle_root_write_denied is not True
        or evidence.bundle_child_write_denied is not True
        or evidence.probe_used_exact_appcontainer_token is not True
        or type(evidence.unapproved_writable_filesystem_handle_count) is not int
        or evidence.unapproved_writable_filesystem_handle_count != 0
        or evidence.acl_identity_stable is not True
        or evidence.cleanup_scope_exact_created_profile is not True
        or evidence.delete_profile_after_batch_required is not True
    ):
        errors.fail(errors.POLICY_INVALID)
    return ValidatedStoragePolicy(
        invocation_moniker=moniker,
        profile_root=profile,
        profile_temp_root=temp,
        profile_tmp_root=tmp,
        bundle_root=bundle,
        profile_restore_descriptor_sha256=evidence.profile_restore_descriptor_sha256,
        bundle_restore_descriptor_sha256=evidence.bundle_restore_descriptor_sha256,
        appcontainer_sid_sha256=evidence.appcontainer_sid_sha256,
        acl_policy_version=ACL_POLICY_VERSION,
        zero_unapproved_writable_filesystem_handles=True,
        bundle_rx_only=True,
        profile_write_denied=True,
        temp_write_denied=True,
        cleanup_only_created_profile=True,
        registry_isolation_status=REGISTRY_ISOLATION_STATUS,
        delete_profile_after_batch_required=True,
    )


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )
