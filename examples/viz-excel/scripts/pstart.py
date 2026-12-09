import ctypes, subprocess, time
from ctypes import wintypes

def get_pids():
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq EXCEL.EXE', '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True).stdout
    pids = []
    for line in out.strip().splitlines():
        parts = [p.strip('"') for p in line.split('","')]
        if len(parts) >= 2 and parts[1].isdigit():
            pids.append(int(parts[1]))
    return pids

class FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

def filetime_to_epoch(ft):
    val = (ft.dwHighDateTime << 32) | ft.dwLowDateTime
    return val / 10000000 - 11644473600

k32 = ctypes.windll.kernel32
OpenProcess = k32.OpenProcess
GetProcessTimes = k32.GetProcessTimes
CloseHandle = k32.CloseHandle
OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
OpenProcess.restype = wintypes.HANDLE
GetProcessTimes.argtypes = [wintypes.HANDLE, ctypes.POINTER(FILETIME),
                            ctypes.POINTER(FILETIME), ctypes.POINTER(FILETIME),
                            ctypes.POINTER(FILETIME)]
GetProcessTimes.restype = wintypes.BOOL

for pid in get_pids():
    h = OpenProcess(0x1000, False, pid)
    if h:
        ct = FILETIME(); et = FILETIME(); kt = FILETIME(); ut = FILETIME()
        if GetProcessTimes(h, ctypes.byref(ct), ctypes.byref(et),
                           ctypes.byref(kt), ctypes.byref(ut)):
            ts = filetime_to_epoch(ct)
            print("PID %d 启动于 %s" % (pid, time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ts))))
        CloseHandle(h)
