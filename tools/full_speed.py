"""
=== panedrone: the long jobs of the data build and the training run at full speed whatever the windows do.

Windows 11 slows down (EcoQoS: power throttling) the processes it takes for background work -- those of a minimised
or hidden window, a console among them -- and the build or the training then runs at a fraction of its speed until
the window is shown again. Importing this module opts the importing process out of it (SetProcessInformation,
ProcessPowerThrottling, the execution speed and the timer resolution controlled, their state off). The scripts import
it at their top level, so the worker processes of a pool or a loader, which import the script again, opt out too.
Nothing happens off Windows or where the call is not known.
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


keep_full_speed()
