
import time
import psutil
import os
from modules import dashboard

SUSPICIOUS_TOOLS = [
    "wireshark.exe", "processhacker.exe", "x64dbg.exe", "ida64.exe", "vmtoolsd.exe", "vboxservice.exe"
]

def check_anti_analysis_heuristics():
    """
    Monitors for processes attempting to detect analysis environments or debuggers.
    """
    suspects = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info['name'].lower()
            cmdline = " ".join(proc.info['cmdline']).lower() if proc.info['cmdline'] else ""
            
            # 1. Detection of processes commonly used to detect analysis tools
            if any(tool in name for tool in SUSPICIOUS_TOOLS):
                # If these are running, it might be the analyst (us) or malware checking them
                pass 

            # 2. Monitoring for commands used by malware for environmental checks
            if "wmic" in name or "tasklist" in name:
                # Common anti-debug/anti-VM check: wmic baseboard get manufacturer
                if any(term in cmdline for term in ["baseboard", "bios", "vmware", "virtualbox", "qemu"]):
                    suspects.append({
                        "name": name,
                        "pid": proc.info['pid'],
                        "reason": f"Suspicious environmental check via command line: {cmdline}"
                    })

            # 3. Detection of processes checking for VM artifacts
            if "systeminfo" in name:
                suspects.append({
                    "name": name,
                    "pid": proc.info['pid'],
                    "reason": "Process executed systeminfo, often used for environment profiling."
                })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return suspects

def start_monitoring():
    print("Anti-Analysis detection monitoring started.")
    while True:
        suspects = check_anti_analysis_heuristics()
        if suspects:
            for s in suspects:
                dashboard.log_alert(
                    module_name="Anti-Analysis Detector",
                    alert_type="Environment Profiling Detected",
                    description=f"Potential evasion technique detected: {s['reason']}",
                    process_name=s['name'],
                    pid=s['pid']
                )
        time.sleep(15)
