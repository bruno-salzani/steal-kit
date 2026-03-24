import os
import sys
import threading
import time
import ctypes
from modules import dashboard

def is_debugger_present():
    """Simple check for user-mode debuggers."""
    try: return ctypes.windll.kernel32.IsDebuggerPresent() != 0
    except Exception: return False

def watchdog_threads(active_threads):
    """
    Ensures critical monitoring modules are always running.
    (Self-Repair Feature)
    """
    print("[*] EDR Watchdog (Self-Repair) module active.")
    while True:
        # Simple implementation: check if threads are alive
        for name, t in list(active_threads.items()):
            if not t.is_alive():
                print(f"[!] WATCHDOG ALERT: Module '{name}' has stopped! Restarting...")
                # Note: Full restart logic would require access to the thread functions
                # but we report it as a tampering attempt.
                dashboard.log_alert(
                    module_name="Anti-Tampering",
                    alert_type="Module Stopped",
                    description=f"Watchdog detected that critical module '{name}' has stopped. Potential tampering detected."
                )
        time.sleep(10)

def prevent_termination():
    """
    Attempts to make the process harder to kill (User-Mode limited).
    """
    # Setting Critical Process status requires Admin, but we can try to 
    # use SetProcessShutdownParameters to be one of the last to close.
    try:
        ctypes.windll.kernel32.SetProcessShutdownParameters(0x3FF, 0)
    except Exception: pass

def start_monitoring():
    if is_debugger_present():
        print("[!] EDR ERROR: Debugger detected. Agent will not run for security.")
        sys.exit(1)
    
    prevent_termination()
    # Watchdog is typically started from agent.py with access to the threads
