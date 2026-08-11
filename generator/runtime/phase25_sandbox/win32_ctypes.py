"""x64 ctypes ABI declarations and constants; no DLL is loaded in Phase 25.

The separate operational native backend is intentionally absent. These types
exist so reviewers can verify the ABI and the mock launch contract without any
AppContainer, process, token, ACL, or Job Object operation occurring.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes

from . import errors


if ctypes.sizeof(ctypes.c_void_p) != 8:
    # The selected bundle is Windows x64. A 32-bit coordinator is never a
    # downgrade path.
    X64_COORDINATOR = False
else:
    X64_COORDINATOR = True

MAX_POINTER_VALUE = (1 << (ctypes.sizeof(ctypes.c_void_p) * 8)) - 1

HANDLE = wintypes.HANDLE
PSID = ctypes.c_void_p
PVOID = ctypes.c_void_p
SIZE_T = ctypes.c_size_t
ULONG_PTR = ctypes.c_size_t
DWORD_PTR = ctypes.c_size_t
LARGE_INTEGER = ctypes.c_longlong
ULONGLONG = ctypes.c_ulonglong


class SECURITY_ATTRIBUTES(ctypes.Structure):
    _fields_ = (
        ("nLength", wintypes.DWORD),
        ("lpSecurityDescriptor", wintypes.LPVOID),
        ("bInheritHandle", wintypes.BOOL),
    )


class STARTUPINFOW(ctypes.Structure):
    _fields_ = (
        ("cb", wintypes.DWORD),
        ("lpReserved", wintypes.LPWSTR),
        ("lpDesktop", wintypes.LPWSTR),
        ("lpTitle", wintypes.LPWSTR),
        ("dwX", wintypes.DWORD),
        ("dwY", wintypes.DWORD),
        ("dwXSize", wintypes.DWORD),
        ("dwYSize", wintypes.DWORD),
        ("dwXCountChars", wintypes.DWORD),
        ("dwYCountChars", wintypes.DWORD),
        ("dwFillAttribute", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("wShowWindow", wintypes.WORD),
        ("cbReserved2", wintypes.WORD),
        ("lpReserved2", ctypes.POINTER(wintypes.BYTE)),
        ("hStdInput", HANDLE),
        ("hStdOutput", HANDLE),
        ("hStdError", HANDLE),
    )


class STARTUPINFOEXW(ctypes.Structure):
    _fields_ = (
        ("StartupInfo", STARTUPINFOW),
        ("lpAttributeList", wintypes.LPVOID),
    )


class PROCESS_INFORMATION(ctypes.Structure):
    _fields_ = (
        ("hProcess", HANDLE),
        ("hThread", HANDLE),
        ("dwProcessId", wintypes.DWORD),
        ("dwThreadId", wintypes.DWORD),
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


class IO_COUNTERS(ctypes.Structure):
    _fields_ = (
        ("ReadOperationCount", ULONGLONG),
        ("WriteOperationCount", ULONGLONG),
        ("OtherOperationCount", ULONGLONG),
        ("ReadTransferCount", ULONGLONG),
        ("WriteTransferCount", ULONGLONG),
        ("OtherTransferCount", ULONGLONG),
    )


class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = (
        ("PerProcessUserTimeLimit", LARGE_INTEGER),
        ("PerJobUserTimeLimit", LARGE_INTEGER),
        ("LimitFlags", wintypes.DWORD),
        ("MinimumWorkingSetSize", SIZE_T),
        ("MaximumWorkingSetSize", SIZE_T),
        ("ActiveProcessLimit", wintypes.DWORD),
        ("Affinity", ULONG_PTR),
        ("PriorityClass", wintypes.DWORD),
        ("SchedulingClass", wintypes.DWORD),
    )


class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = (
        ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
        ("IoInfo", IO_COUNTERS),
        ("ProcessMemoryLimit", SIZE_T),
        ("JobMemoryLimit", SIZE_T),
        ("PeakProcessMemoryUsed", SIZE_T),
        ("PeakJobMemoryUsed", SIZE_T),
    )


class _CPU_RATE_UNION(ctypes.Union):
    _fields_ = (
        ("CpuRate", wintypes.DWORD),
        ("Weight", wintypes.DWORD),
        ("MinMaxRate", wintypes.DWORD),
    )


class JOBOBJECT_CPU_RATE_CONTROL_INFORMATION(ctypes.Structure):
    _anonymous_ = ("Rate",)
    _fields_ = (("ControlFlags", wintypes.DWORD), ("Rate", _CPU_RATE_UNION))


class TOKEN_APPCONTAINER_INFORMATION(ctypes.Structure):
    _fields_ = (("TokenAppContainer", PSID),)


def proc_thread_attribute_value(
    number: int, *, thread: bool = False, input_value: bool = True, additive: bool = False
) -> int:
    return (
        (number & 0xFFFF)
        | (0x00010000 if thread else 0)
        | (0x00020000 if input_value else 0)
        | (0x00040000 if additive else 0)
    )


PROC_THREAD_ATTRIBUTE_HANDLE_LIST = proc_thread_attribute_value(2)
PROC_THREAD_ATTRIBUTE_JOB_LIST = proc_thread_attribute_value(13)
PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY = proc_thread_attribute_value(14)
PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES = proc_thread_attribute_value(9)

PROCESS_CREATION_CHILD_PROCESS_RESTRICTED = 0x00000001

CREATE_SUSPENDED = 0x00000004
CREATE_UNICODE_ENVIRONMENT = 0x00000400
EXTENDED_STARTUPINFO_PRESENT = 0x00080000
CREATE_NO_WINDOW = 0x08000000
REQUIRED_CREATION_FLAGS = (
    CREATE_SUSPENDED
    | CREATE_UNICODE_ENVIRONMENT
    | EXTENDED_STARTUPINFO_PRESENT
    | CREATE_NO_WINDOW
)
STARTF_USESTDHANDLES = 0x00000100

JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x00000008
JOB_OBJECT_LIMIT_PROCESS_TIME = 0x00000002
JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x00000200
JOB_OBJECT_LIMIT_BREAKAWAY_OK = 0x00000800
JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK = 0x00001000
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
JOB_OBJECT_FORBIDDEN_BREAKAWAY_FLAGS = (
    JOB_OBJECT_LIMIT_BREAKAWAY_OK | JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK
)
REQUIRED_JOB_LIMIT_FLAGS = (
    JOB_OBJECT_LIMIT_ACTIVE_PROCESS
    | JOB_OBJECT_LIMIT_PROCESS_TIME
    | JOB_OBJECT_LIMIT_PROCESS_MEMORY
    | JOB_OBJECT_LIMIT_JOB_MEMORY
    | JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
)

JOB_OBJECT_CPU_RATE_CONTROL_ENABLE = 0x00000001
JOB_OBJECT_CPU_RATE_CONTROL_HARD_CAP = 0x00000004
REQUIRED_CPU_CONTROL_FLAGS = (
    JOB_OBJECT_CPU_RATE_CONTROL_ENABLE | JOB_OBJECT_CPU_RATE_CONTROL_HARD_CAP
)
JobObjectExtendedLimitInformation = 9
JobObjectCpuRateControlInformation = 15

TokenIsAppContainer = 29
TokenCapabilities = 30
TokenAppContainerSid = 31
LIST_MODULES_ALL = 0x03
IMAGE_FILE_MACHINE_UNKNOWN = 0x0000
IMAGE_FILE_MACHINE_AMD64 = 0x8664

WAIT_OBJECT_0 = 0x00000000
WAIT_TIMEOUT = 0x00000102
INFINITE = 0xFFFFFFFF


def zero_capability_structure(appcontainer_sid: int) -> SECURITY_CAPABILITIES:
    if (
        type(appcontainer_sid) is not int
        or appcontainer_sid <= 0
        or appcontainer_sid > MAX_POINTER_VALUE
    ):
        errors.fail(errors.POLICY_INVALID)
    result = SECURITY_CAPABILITIES()
    result.AppContainerSid = appcontainer_sid
    result.Capabilities = ctypes.POINTER(SID_AND_ATTRIBUTES)()
    result.CapabilityCount = 0
    result.Reserved = 0
    return result


def assert_contract_constants() -> None:
    if (
        not X64_COORDINATOR
        or IMAGE_FILE_MACHINE_UNKNOWN != 0x0000
        or IMAGE_FILE_MACHINE_AMD64 != 0x8664
        or PROC_THREAD_ATTRIBUTE_HANDLE_LIST != 0x00020002
        or PROC_THREAD_ATTRIBUTE_JOB_LIST != 0x0002000D
        or PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY != 0x0002000E
        or PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES != 0x00020009
        or ctypes.sizeof(HANDLE) != 8
        or ctypes.sizeof(PSID) != 8
        or ctypes.sizeof(SIZE_T) != 8
        or ctypes.sizeof(ULONG_PTR) != 8
        or ctypes.sizeof(SECURITY_ATTRIBUTES) != 24
        or SECURITY_ATTRIBUTES.lpSecurityDescriptor.offset != 8
        or SECURITY_ATTRIBUTES.bInheritHandle.offset != 16
        or ctypes.sizeof(STARTUPINFOW) != 104
        or STARTUPINFOW.lpReserved.offset != 8
        or STARTUPINFOW.dwFlags.offset != 60
        or STARTUPINFOW.lpReserved2.offset != 72
        or STARTUPINFOW.hStdInput.offset != 80
        or STARTUPINFOW.hStdError.offset != 96
        or ctypes.sizeof(STARTUPINFOEXW) != 112
        or STARTUPINFOEXW.lpAttributeList.offset != 104
        or ctypes.sizeof(PROCESS_INFORMATION) != 24
        or PROCESS_INFORMATION.dwProcessId.offset != 16
        or ctypes.sizeof(SID_AND_ATTRIBUTES) != 16
        or SID_AND_ATTRIBUTES.Attributes.offset != 8
        or ctypes.sizeof(SECURITY_CAPABILITIES) != 24
        or SECURITY_CAPABILITIES.Capabilities.offset != 8
        or SECURITY_CAPABILITIES.CapabilityCount.offset != 16
        or ctypes.sizeof(JOBOBJECT_BASIC_LIMIT_INFORMATION) != 64
        or JOBOBJECT_BASIC_LIMIT_INFORMATION.LimitFlags.offset != 16
        or JOBOBJECT_BASIC_LIMIT_INFORMATION.ActiveProcessLimit.offset != 40
        or JOBOBJECT_BASIC_LIMIT_INFORMATION.Affinity.offset != 48
        or ctypes.sizeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION) != 144
        or JOBOBJECT_EXTENDED_LIMIT_INFORMATION.IoInfo.offset != 64
        or JOBOBJECT_EXTENDED_LIMIT_INFORMATION.ProcessMemoryLimit.offset != 112
        or JOBOBJECT_EXTENDED_LIMIT_INFORMATION.PeakJobMemoryUsed.offset != 136
        or ctypes.sizeof(JOBOBJECT_CPU_RATE_CONTROL_INFORMATION) != 8
        or JOBOBJECT_CPU_RATE_CONTROL_INFORMATION.Rate.offset != 4
        or ctypes.sizeof(TOKEN_APPCONTAINER_INFORMATION) != 8
        or JOB_OBJECT_FORBIDDEN_BREAKAWAY_FLAGS != 0x00001800
    ):
        errors.fail(errors.PLATFORM_UNSUPPORTED)


def bind_operational_native_api() -> "None":
    """The WinDLL(use_last_error=True) backend is a separate reviewed phase."""

    errors.fail(errors.PREPARATION_ONLY)
