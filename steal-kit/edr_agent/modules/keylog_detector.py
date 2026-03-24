
import time
import psutil
import ctypes
from ctypes import wintypes
from modules import dashboard

# Windows Constants
WH_KEYBOARD_LL = 13

SUSPICIOUS_NAME_TERMS = (
    "keylog",
    "hook",
    "grabber",
    "stealer",
    "pynput",
    "pyhook",
    "pyhook3",
    "interception",
    "klog",
)

SUSPICIOUS_CMDLINE_TERMS = (
    "pynput",
    "keyboard",
    "pyhook",
    "pyhook3",
    "setwindowshookex",
    "getasynckeystate",
    "to_unicode",
)

SUSPICIOUS_MMAP_TERMS = (
    "\\interception",
    "interception.dll",
    "kbdclass",
    "hook.dll",
    "keyboard",
    "pynput",
    "pyhook",
)

def check_for_hooks():
    """
    In user-mode, it's hard to list all hooks without high privileges.
    However, we can monitor for processes that are known to use keyboard hooks
    or that have suspicious modules loaded.
    """
    # This is a simplified heuristic: monitor processes that are NOT 
    # expected to have keyboard hooks but might be doing so.
    # A more advanced version would use Toolhelp32ReadProcessMemory 
    # but that often requires Admin.
    
    suspects = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            proc_name = (proc.info.get('name') or "Unknown")
            name_lc = proc_name.lower()
            reasons = []

            if any(term in name_lc for term in SUSPICIOUS_NAME_TERMS):
                reasons.append("Suspicious process name")

            try:
                cmdline = " ".join(proc.cmdline()).lower()
                if any(term in cmdline for term in SUSPICIOUS_CMDLINE_TERMS):
                    reasons.append("Suspicious command line")
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass

            try:
                for mm in proc.memory_maps():
                    path_lc = (getattr(mm, "path", "") or "").lower()
                    if path_lc and any(term in path_lc for term in SUSPICIOUS_MMAP_TERMS):
                        reasons.append("Suspicious loaded module")
                        break
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass

            if reasons:
                suspects.append({
                    "name": proc_name,
                    "pid": proc.info['pid'],
                    "reason": "; ".join(sorted(set(reasons)))
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return suspects

def start_monitoring():
    print("Keylogging detection monitoring started (Heuristic mode).")
    while True:
        suspects = check_for_hooks()
        if suspects:
            for s in suspects:
                # Notifica o motor de correlação centralizado
                import core
                core.report_event(s['name'], s['pid'], "keylogging")

                dashboard.log_alert(
                    module_name="Keylog Detector",
                    alert_type="Keylogging Heuristic",
                    description=f"Process {s['name']} (PID: {s['pid']}) - Reason: {s['reason']}",
                    process_name=s['name'],
                    pid=s['pid']
                )
        time.sleep(30)
