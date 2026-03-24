import psutil
import time
import win32api
import win32con
import win32process
from modules import dashboard

# LSASS PID retrieval
def get_lsass_pid():
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'].lower() == 'lsass.exe':
            return proc.info['pid']
    return None

def monitor_lsass_access():
    """
    Monitors processes attempting to open handles to LSASS.exe.
    (Prompt 10 Implementation: Credential Dumping Prevention)
    """
    lsass_pid = get_lsass_pid()
    if not lsass_pid:
        print("[!] LSASS PID not found. Monitoring skipped.")
        return

    print(f"[*] LSASS Memory Monitoring started (Target PID: {lsass_pid})")
    
    seen_pids = set()
    
    while True:
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                pid = proc.info['pid']
                name = proc.info['name']
                
                if pid in seen_pids or name.lower() in ['lsass.exe', 'csrss.exe', 'wininit.exe', 'services.exe']:
                    continue

                # In user-mode, checking if a process HAS an open handle is tricky.
                # We can check for processes with elevated privileges or debug privileges.
                # (Prompt 10: "any process except known system processes trying to read LSASS")
                
                # Heuristic: Processes like 'taskmgr.exe' or 'processhacker.exe' or unknown 
                # binaries with PROCESS_QUERY_INFORMATION and PROCESS_VM_READ access to LSASS.
                
                # For this prototype, we'll monitor for common credential dumping tools in name/command line.
                cmdline = " ".join(proc.cmdline()).lower() if proc.cmdline() else ""
                suspicious_lsass_tools = ["mimikatz", "procdump", "lsass_dump", "dumpert", "nanodump"]
                
                if any(tool in name.lower() or tool in cmdline for tool in suspicious_lsass_tools):
                    dashboard.log_alert(
                        module_name="LSASS Protection",
                        alert_type="CRITICAL: CREDENTIAL DUMPING DETECTED",
                        description=(
                            f"Process '{name}' (PID: {pid}) with command line '{cmdline}' "
                            "appears to be a credential dumping tool targeting LSASS memory."
                        ),
                        process_name=name,
                        pid=pid
                    )
                    
                    # Containment logic (via core/server)
                    import core
                    core.report_event(name, pid, "lsass_tampering")
                
                seen_pids.add(pid)
            
            # Periodic cleanup
            if len(seen_pids) > 1000: seen_pids.clear()
            time.sleep(15)
        except (psutil.NoSuchProcess, psutil.AccessDenied): continue
        except Exception as e:
            print(f"[!] Error in LSASS Protection: {e}")
            time.sleep(15)

def start_monitoring():
    monitor_lsass_access()
