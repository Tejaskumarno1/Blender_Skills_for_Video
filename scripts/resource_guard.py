"""RESOURCE GUARD v2 (owner rule 2026-11-20): if CPU or RAM goes above 92 % the job is STOPPED (all blender.exe killed), a STOPPED flag is written and it does NOT resume by itself - the owner is informed.
(old text: REST MODE 2026-11-19): if CPU or RAM use goes above 92 %, every Blender job goes into REST MODE
for 3 minutes immediately (all blender.exe processes are suspended, then resumed). No extra packages: Windows API via ctypes.

  python resource_guard.py watch            # guard all blender.exe until stopped (run in the background during any heavy work)
  python resource_guard.py run -- <cmd...>  # start <cmd>, guard while it runs, exit with its return code
  python resource_guard.py status           # print current CPU % and RAM %

Log: D:\\NotJustTej_Ep03\\Renders\\resource_guard.log   State file while resting: %TEMP%\\resource_guard_REST.txt
"""
import ctypes, ctypes.wintypes as wt, subprocess, sys, time, os, datetime
LIMIT, REST_S, POLL_S = float(os.environ.get("GUARD_LIMIT", 92)), int(os.environ.get("GUARD_REST", 60)), 1.0   # env overrides only for tests
LOG = r"D:\NotJustTej_Ep05\Renders\resource_guard.log"; FLAG = os.path.join(os.environ.get("TEMP", "."), "resource_guard_REST.txt")
k32, ntdll = ctypes.windll.kernel32, ctypes.windll.ntdll
class FT(ctypes.Structure): _fields_ = [("lo", wt.DWORD), ("hi", wt.DWORD)]
def _t(f): return (f.hi << 32) | f.lo
def _sys_times():
    i, k, u = FT(), FT(), FT(); k32.GetSystemTimes(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)); return _t(i), _t(k), _t(u)
def cpu_percent(interval=POLL_S):
    i0, k0, u0 = _sys_times(); time.sleep(interval); i1, k1, u1 = _sys_times()
    tot = (k1 - k0) + (u1 - u0); return 0.0 if tot <= 0 else 100.0 * (1 - (i1 - i0) / tot)
class MEMSTAT(ctypes.Structure):
    _fields_ = [("dwLength", wt.DWORD), ("dwMemoryLoad", wt.DWORD)] + [(n, ctypes.c_ulonglong) for n in
               ("ullTotalPhys", "ullAvailPhys", "ullTotalPageFile", "ullAvailPageFile", "ullTotalVirtual", "ullAvailVirtual", "ullAvailExtendedVirtual")]
def ram_percent():
    m = MEMSTAT(); m.dwLength = ctypes.sizeof(MEMSTAT); k32.GlobalMemoryStatusEx(ctypes.byref(m)); return float(m.dwMemoryLoad)
def blender_pids():
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq blender.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    return [int(l.split('","')[1]) for l in out.splitlines() if l.startswith('"blender.exe"')]
PROCESS_SUSPEND_RESUME = 0x0800
def _proc(pid, fn):
    h = k32.OpenProcess(PROCESS_SUSPEND_RESUME, False, pid)
    if h: getattr(ntdll, fn)(h); k32.CloseHandle(h); return True
    return False
def log(msg):
    line = datetime.datetime.now().strftime("%H:%M:%S ") + msg; print(line, flush=True)
    try: open(LOG, "a", encoding="utf-8").write(line + "\n")
    except Exception: pass
def rest(cpu, ram):
    pids = blender_pids(); n = sum(_proc(p, "NtSuspendProcess") for p in pids)
    open(FLAG, "w").write("resting until %s" % (datetime.datetime.now() + datetime.timedelta(seconds=REST_S)).strftime("%H:%M:%S"))
    log("REST MODE: CPU %.0f%% RAM %.0f%% > %.0f%% -> %d Blender process(es) paused for %d s" % (cpu, ram, LIMIT, n, REST_S))
    time.sleep(REST_S)
    for p in blender_pids(): _proc(p, "NtResumeProcess")
    try: os.remove(FLAG)
    except Exception: pass
    log("resumed (CPU %.0f%% RAM %.0f%% now)" % (cpu_percent(0.5), ram_percent()))
GPU_MAX = float(os.environ.get("GUARD_GPU_TEMP", 80)); _gpu = [0.0, 0.0]
def gpu_temp():
    """GPU temperature in C via nvidia-smi (cached 3 s); 0 if unavailable. Added 2026-11-20 after a heat shutdown the CPU/RAM guard could not see."""
    if time.time() - _gpu[1] < 3: return _gpu[0]
    try:
        o = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout.split()
        _gpu[0] = float(o[0]) if o else 0.0
    except Exception: _gpu[0] = 0.0
    _gpu[1] = time.time(); return _gpu[0]
STOPFLAG = os.path.join(os.path.dirname(LOG), "STOPPED_over_92.txt")
def stop_all(cpu, ram):
    """HARD STOP: kill every Blender, leave a flag. Nothing restarts until the owner says so."""
    for p in blender_pids(): subprocess.run(["taskkill", "/F", "/PID", str(p)], capture_output=True)
    msg = "%s STOPPED: CPU %.0f%% RAM %.0f%% GPU %.0fC (limits %.0f%% / %.0fC). Blender killed; waiting for the owner." % (datetime.datetime.now().strftime("%H:%M:%S"), cpu, ram, gpu_temp(), LIMIT, GPU_MAX)
    try: open(STOPFLAG, "w").write(msg)
    except Exception: pass
    log(msg)
def guard_once():
    cpu, ram = cpu_percent(), ram_percent()
    if cpu > LIMIT or ram > LIMIT or gpu_temp() > GPU_MAX: stop_all(cpu, ram); return True
    return False
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    if mode == "status": print("CPU %.0f%%  RAM %.0f%%  GPU %.0fC (stop at %.0fC)  limit %.0f%%  blender %s" % (cpu_percent(), ram_percent(), gpu_temp(), GPU_MAX, LIMIT, blender_pids()))
    elif mode == "clear": os.path.exists(STOPFLAG) and os.remove(STOPFLAG); print("stop flag cleared")
    elif mode == "watch":
        log("guard ON (limit %.0f%% CPU or RAM, rest %d s)" % (LIMIT, REST_S))
        while True:
            if guard_once(): sys.exit(3)
    elif mode == "run":
        cmd = sys.argv[sys.argv.index("--") + 1:]; log("guard ON for: " + " ".join(cmd)[:160]); p = subprocess.Popen(cmd)
        while p.poll() is None:
            if guard_once(): p.kill(); sys.exit(3)
        log("job finished (exit %s)" % p.returncode); sys.exit(p.returncode)
