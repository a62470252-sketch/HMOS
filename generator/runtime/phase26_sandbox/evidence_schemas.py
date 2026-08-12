"""Opaque aggregate-only evidence schemas and strict pure validators."""

from __future__ import annotations

from dataclasses import dataclass, fields

from . import errors


MODULE_ENUMERATION_CAP = 512


class _OpaqueEvidence:
    __slots__ = ()

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status='REDACTED_AGGREGATE_ONLY')"

    def __reduce__(self) -> "None":
        raise TypeError("P26_OPAQUE_SERIALIZATION_DENIED")


@dataclass(frozen=True, slots=True, repr=False)
class ModuleEvidence(_OpaqueEvidence):
    enumeration_complete: bool
    loaded_module_count: int
    cap_exact: int
    same_live_process_handle_held: bool
    all_origins_contained: bool
    path_values_emitted: bool


@dataclass(frozen=True, slots=True, repr=False)
class ListenerEvidence(_OpaqueEvidence):
    outbound_established_count: int
    inbound_established_count: int
    loopback_transfer_bytes: int
    matching_loopback_exemption_count: int
    each_nonnull_config_sid_heapfreed: bool
    config_array_heapfreed: bool
    release_completed_on_all_branches: bool


@dataclass(frozen=True, slots=True, repr=False)
class AclEvidence(_OpaqueEvidence):
    exact_sid_used: bool
    bundle_rx_only: bool
    profile_write_denied: bool
    restore_dacl_captured: bool
    restore_owner_captured: bool
    restore_group_captured: bool
    write_dac_requested: bool
    write_owner_requested: bool
    values_emitted: bool


@dataclass(frozen=True, slots=True, repr=False)
class ProfileEvidence(_OpaqueEvidence):
    exact_moniker_queried: bool
    profile_preexisted: bool
    created_for_batch: bool
    capability_count: int
    token_sid_equal: bool
    token_variable_buffer_protocol_passed: bool
    deleted_after_handles_closed: bool
    storage_absent: bool
    moniker_or_sid_emitted: bool


@dataclass(frozen=True, slots=True, repr=False)
class TreeEvidence(_OpaqueEvidence):
    enumeration_complete: bool
    root_non_reparse: bool
    entries_non_reparse: bool
    every_regular_link_count_one: bool
    file_id_pairs_unique: bool
    alternate_data_stream_count: int
    inspection_handles_held: bool
    path_or_identity_values_emitted: bool


def _exact_bool_fields(value: object, names: tuple[str, ...]) -> None:
    if any(type(getattr(value, name, None)) is not bool for name in names):
        errors.fail(errors.EVIDENCE_INVALID)


def validate_module_evidence(value: object) -> ModuleEvidence:
    if type(value) is not ModuleEvidence:
        errors.fail(errors.EVIDENCE_INVALID)
    _exact_bool_fields(
        value,
        (
            "enumeration_complete",
            "same_live_process_handle_held",
            "all_origins_contained",
            "path_values_emitted",
        ),
    )
    if (
        value.enumeration_complete is not True
        or type(value.loaded_module_count) is not int
        or not 1 <= value.loaded_module_count <= MODULE_ENUMERATION_CAP
        or type(value.cap_exact) is not int
        or value.cap_exact != MODULE_ENUMERATION_CAP
        or value.same_live_process_handle_held is not True
        or value.all_origins_contained is not True
        or value.path_values_emitted is not False
    ):
        errors.fail(errors.EVIDENCE_INVALID)
    return value


def validate_listener_evidence(value: object) -> ListenerEvidence:
    if type(value) is not ListenerEvidence:
        errors.fail(errors.EVIDENCE_INVALID)
    _exact_bool_fields(
        value,
        (
            "each_nonnull_config_sid_heapfreed",
            "config_array_heapfreed",
            "release_completed_on_all_branches",
        ),
    )
    if any(
        type(getattr(value, name)) is not int
        for name in (
            "outbound_established_count",
            "inbound_established_count",
            "loopback_transfer_bytes",
            "matching_loopback_exemption_count",
        )
    ):
        errors.fail(errors.EVIDENCE_INVALID)
    if (
        value.outbound_established_count != 0
        or value.inbound_established_count != 0
        or value.loopback_transfer_bytes != 0
        or value.matching_loopback_exemption_count != 0
        or value.each_nonnull_config_sid_heapfreed is not True
        or value.config_array_heapfreed is not True
        or value.release_completed_on_all_branches is not True
    ):
        errors.fail(errors.EVIDENCE_INVALID)
    return value


def validate_acl_evidence(value: object) -> AclEvidence:
    if type(value) is not AclEvidence:
        errors.fail(errors.EVIDENCE_INVALID)
    names = tuple(field.name for field in fields(AclEvidence))
    _exact_bool_fields(value, names)
    expected = {
        "exact_sid_used": True,
        "bundle_rx_only": True,
        "profile_write_denied": True,
        "restore_dacl_captured": True,
        "restore_owner_captured": True,
        "restore_group_captured": True,
        "write_dac_requested": True,
        "write_owner_requested": True,
        "values_emitted": False,
    }
    if any(getattr(value, name) is not expected[name] for name in names):
        errors.fail(errors.EVIDENCE_INVALID)
    return value


def validate_profile_evidence(value: object) -> ProfileEvidence:
    if type(value) is not ProfileEvidence:
        errors.fail(errors.EVIDENCE_INVALID)
    _exact_bool_fields(
        value,
        tuple(field.name for field in fields(ProfileEvidence) if field.name != "capability_count"),
    )
    if (
        value.exact_moniker_queried is not True
        or value.profile_preexisted is not False
        or value.created_for_batch is not True
        or type(value.capability_count) is not int
        or value.capability_count != 0
        or value.token_sid_equal is not True
        or value.token_variable_buffer_protocol_passed is not True
        or value.deleted_after_handles_closed is not True
        or value.storage_absent is not True
        or value.moniker_or_sid_emitted is not False
    ):
        errors.fail(errors.EVIDENCE_INVALID)
    return value


def validate_tree_evidence(value: object) -> TreeEvidence:
    if type(value) is not TreeEvidence:
        errors.fail(errors.EVIDENCE_INVALID)
    _exact_bool_fields(
        value,
        tuple(field.name for field in fields(TreeEvidence) if field.name != "alternate_data_stream_count"),
    )
    if (
        value.enumeration_complete is not True
        or value.root_non_reparse is not True
        or value.entries_non_reparse is not True
        or value.every_regular_link_count_one is not True
        or value.file_id_pairs_unique is not True
        or type(value.alternate_data_stream_count) is not int
        or value.alternate_data_stream_count != 0
        or value.inspection_handles_held is not True
        or value.path_or_identity_values_emitted is not False
    ):
        errors.fail(errors.EVIDENCE_INVALID)
    return value
