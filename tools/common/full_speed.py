"""
=== panedrone: the long jobs of the data build and the training run at full speed whatever the windows do.

Windows 11 slows down (EcoQoS: power throttling) the processes it takes for background work -- those of a minimised
or hidden window, a console among them -- and the build or the training then runs at a fraction of its speed until
the window is shown again. Importing this module opts the importing process out of it (SetProcessInformation,
ProcessPowerThrottling, the execution speed and the timer resolution controlled, their state off). The scripts import
it at their top level, so the worker processes of a pool or a loader, which import the script again, opt out too.
Nothing happens off Windows or where the call is not known. It also keeps the process, and every process it starts,
on the fast cores alone (keep_fast_cores()).
"""
import sys


def keep_full_speed():
    """opt the current process out of Windows' power throttling; True when it was done"""
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes

    class State(ctypes.Structure):
        _fields_ = [("Version", wintypes.ULONG), ("ControlMask", wintypes.ULONG), ("StateMask", wintypes.ULONG)]

    process_power_throttling = 4  # PROCESS_INFORMATION_CLASS
    execution_speed, ignore_timer_resolution = 0x1, 0x4
    st = State(1, execution_speed | ignore_timer_resolution, 0)  # controlled, and off
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    try:
        fn = k32.SetProcessInformation
    except AttributeError:
        return False
    fn.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    fn.restype = wintypes.BOOL
    return bool(fn(k32.GetCurrentProcess(), process_power_throttling, ctypes.byref(st), ctypes.sizeof(st)))


def fast_cores():
    """-> the logical processors of the fastest cores (Windows' efficiency class, the highest; on a 13th-gen Intel the
    P-cores and their second threads), or None where all are of one class or it is not known"""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    try:
        fn = k32.GetSystemCpuSetInformation
    except AttributeError:
        return None
    fn.argtypes = [ctypes.c_void_p, wintypes.ULONG, ctypes.POINTER(wintypes.ULONG), wintypes.HANDLE, wintypes.ULONG]
    fn.restype = wintypes.BOOL
    need = wintypes.ULONG(0)
    fn(None, 0, ctypes.byref(need), None, 0)
    buf = (ctypes.c_ubyte * need.value)()
    if not need.value or not fn(buf, need, ctypes.byref(need), None, 0):
        return None
    raw, at, cls = bytes(buf), 0, {}
    while at + 19 <= len(raw):  # SYSTEM_CPU_SET_INFORMATION: Size, Type, Id, Group, LogicalProcessorIndex, ...,
        size = int.from_bytes(raw[at:at + 4], "little")  # EfficiencyClass at 18
        if not size:
            break
        if int.from_bytes(raw[at + 12:at + 14], "little") == 0:  # group 0: the affinity mask's
            cls[raw[at + 14]] = raw[at + 18]
        at += size
    if len(set(cls.values())) < 2:
        return None
    top = max(cls.values())
    return sorted(i for i, c in cls.items() if c == top)


def set_cores(cores):
    """the current process (and the processes it starts from now on) on these logical processors; True when done"""
    if sys.platform != "win32" or not cores:
        return False
    import ctypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    return bool(k32.SetProcessAffinityMask(k32.GetCurrentProcess(), sum(1 << i for i in cores)))


def keep_fast_cores():
    """the author, 2026-12-26: the slow cores out of the build and the training altogether -- the current process and
    every process it starts (they inherit the mask) on the fast cores alone (v207: the trainer's one thread on a slow
    core or beside a scene worker, the epoch 72 s against 68-70 with the fast cores alone); True when it was done"""
    return set_cores(fast_cores())


keep_full_speed()
keep_fast_cores()
