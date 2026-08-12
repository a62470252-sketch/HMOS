"""Reviewable Windows x64 ABI declarations; no native library is loaded."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from dataclasses import dataclass

from . import errors


HANDLE = wintypes.HANDLE
PSID = ctypes.c_void_p
SIZE_T = ctypes.c_size_t
ULONG_PTR = ctypes.c_size_t
LARGE_INTEGER = ctypes.c_longlong
BOOLEAN = ctypes.c_ubyte


class FILE_STANDARD_INFO(ctypes.Structure):
    _fields_ = (
        ("AllocationSize", LARGE_INTEGER),
        ("EndOfFile", LARGE_INTEGER),
        ("NumberOfLinks", wintypes.DWORD),
        ("DeletePending", BOOLEAN),
        ("Directory", BOOLEAN),
    )


class SID_AND_ATTRIBUTES(ctypes.Structure):
    _fields_ = (("Sid", PSID), ("Attributes", wintypes.DWORD))


class SECURITY_CAPABILITIES(ctypes.Structure):
    _fields_ = (
        ("AppContainerSid", PSID),
        ("Capabilities", ctypes.POINTER(SID_AND_ATTRIBUTES)),
        ("CapabilityCount", wintypes.DWORD),
        ("Reserved", wintypes.DWORD),
    )


class TOKEN_APPCONTAINER_INFORMATION(ctypes.Structure):
    _fields_ = (("TokenAppContainer", PSID),)


class TOKEN_GROUPS_HEAD(ctypes.Structure):
    _fields_ = (
        ("GroupCount", wintypes.DWORD),
        ("Groups", SID_AND_ATTRIBUTES * 1),
    )


def proc_thread_attribute_value(number: int) -> int:
    if type(number) is not int or not 0 <= number <= 0xFFFF:
        errors.fail(errors.ABI_INVALID)
    return (number & 0xFFFF) | 0x00020000


PROC_THREAD_ATTRIBUTE_HANDLE_LIST = proc_thread_attribute_value(2)
PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES = proc_thread_attribute_value(9)
PROC_THREAD_ATTRIBUTE_JOB_LIST = proc_thread_attribute_value(13)
PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY = proc_thread_attribute_value(14)
PROCESS_CREATION_CHILD_PROCESS_RESTRICTED = 0x00000001
CHILD_PROCESS_POLICY_VALUE_TYPE = wintypes.DWORD
CHILD_PROCESS_POLICY_VALUE_SIZE = 4
CHILD_PROCESS_POLICY_BACKING_LIFETIME = (
    "CALLER_OWNED_DWORD_ALIVE_THROUGH_CREATEPROCESS_UNTIL_ATTRIBUTE_LIST_DELETE"
)

TokenIsAppContainer = 29
TokenCapabilities = 30
TokenAppContainerSid = 31
ERROR_INSUFFICIENT_BUFFER = 122

VARIABLE_TOKEN_INFORMATION_CLASSES = (
    TokenAppContainerSid,
    TokenCapabilities,
)
GET_TOKEN_INFORMATION_PROTOCOL = (
    "QUERY_NULL_BUFFER_ZERO_LENGTH",
    "REQUIRE_FALSE_AND_ERROR_INSUFFICIENT_BUFFER",
    "REQUIRE_NONZERO_EXACT_RETURN_LENGTH",
    "ALLOCATE_EXACT_CALLER_OWNED_BUFFER",
    "QUERY_SAME_TOKEN_AND_INFORMATION_CLASS",
    "REQUIRE_SUCCESS_AND_BOUNDED_INTERNAL_POINTERS",
    "KEEP_BACKING_BUFFER_ALIVE_THROUGH_SID_COMPARISON",
    "ZERO_TRANSIENT_BUFFER_BEFORE_RELEASE",
)


@dataclass(frozen=True, slots=True)
class AppContainerConfigOwnershipContract:
    api: str
    returned_pointer_caller_owned: bool
    allocation_heap: str
    release_api: str
    release_flags: int
    release_each_nonnull_sid_with_heapfree: bool
    release_sid_array_with_heapfree: bool
    release_on_success_failure_and_partial_iteration: bool
    release_order_sids_then_array: bool
    retain_buffer_through_iteration: bool
    paths_or_sid_values_emitted: bool


GET_APPCONTAINER_CONFIG_OWNERSHIP = AppContainerConfigOwnershipContract(
    api="NetworkIsolationGetAppContainerConfig",
    returned_pointer_caller_owned=True,
    allocation_heap="GetProcessHeap",
    release_api="HeapFree",
    release_flags=0,
    release_each_nonnull_sid_with_heapfree=True,
    release_sid_array_with_heapfree=True,
    release_on_success_failure_and_partial_iteration=True,
    release_order_sids_then_array=True,
    retain_buffer_through_iteration=True,
    paths_or_sid_values_emitted=False,
)


def assert_x64_abi_contract() -> str:
    if (
        ctypes.sizeof(ctypes.c_void_p) != 8
        or ctypes.sizeof(HANDLE) != 8
        or ctypes.sizeof(PSID) != 8
        or ctypes.sizeof(SIZE_T) != 8
        or ctypes.sizeof(ULONG_PTR) != 8
        or ctypes.sizeof(FILE_STANDARD_INFO) != 24
        or FILE_STANDARD_INFO.AllocationSize.offset != 0
        or FILE_STANDARD_INFO.EndOfFile.offset != 8
        or FILE_STANDARD_INFO.NumberOfLinks.offset != 16
        or FILE_STANDARD_INFO.DeletePending.offset != 20
        or FILE_STANDARD_INFO.Directory.offset != 21
        or ctypes.sizeof(BOOLEAN) != 1
        or ctypes.sizeof(SID_AND_ATTRIBUTES) != 16
        or SID_AND_ATTRIBUTES.Attributes.offset != 8
        or ctypes.sizeof(SECURITY_CAPABILITIES) != 24
        or SECURITY_CAPABILITIES.Capabilities.offset != 8
        or SECURITY_CAPABILITIES.CapabilityCount.offset != 16
        or ctypes.sizeof(TOKEN_APPCONTAINER_INFORMATION) != 8
        or ctypes.sizeof(CHILD_PROCESS_POLICY_VALUE_TYPE) != 4
        or CHILD_PROCESS_POLICY_VALUE_SIZE != 4
        or CHILD_PROCESS_POLICY_BACKING_LIFETIME
        != "CALLER_OWNED_DWORD_ALIVE_THROUGH_CREATEPROCESS_UNTIL_ATTRIBUTE_LIST_DELETE"
        or PROC_THREAD_ATTRIBUTE_HANDLE_LIST != 0x00020002
        or PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES != 0x00020009
        or PROC_THREAD_ATTRIBUTE_JOB_LIST != 0x0002000D
        or PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY != 0x0002000E
        or PROCESS_CREATION_CHILD_PROCESS_RESTRICTED != 1
        or VARIABLE_TOKEN_INFORMATION_CLASSES != (30 + 1, 30)
    ):
        errors.fail(errors.ABI_INVALID)
    ownership = GET_APPCONTAINER_CONFIG_OWNERSHIP
    if (
        ownership.returned_pointer_caller_owned is not True
        or ownership.allocation_heap != "GetProcessHeap"
        or ownership.release_api != "HeapFree"
        or ownership.release_flags != 0
        or ownership.release_each_nonnull_sid_with_heapfree is not True
        or ownership.release_sid_array_with_heapfree is not True
        or ownership.release_on_success_failure_and_partial_iteration is not True
        or ownership.release_order_sids_then_array is not True
        or ownership.retain_buffer_through_iteration is not True
        or ownership.paths_or_sid_values_emitted is not False
    ):
        errors.fail(errors.ABI_INVALID)
    return "PASS_PURE_X64_ABI_CONTRACT"
