
import threading
import time
import psutil
from modules import dashboard

# Event history for correlation (Key: PID, Value: {event_type: timestamp})
EVENT_HISTORY = {}
HISTORY_LOCK = threading.Lock()
CORRELATION_WINDOW_SECONDS = 120

def kill_process(pid):
    """
    Attempts to terminate a suspicious process.
    """
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        proc.terminate() # or proc.kill() for immediate SIGKILL
        print(f"[!!!] AUTOMATIC CONTAINMENT: Process {name} (PID: {pid}) has been TERMINATED.")
        return True
    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
        print(f"[!] Failed to terminate process {pid}: {e}")
        return False

def report_event(process_name, pid, event_type):
    """
    Core engine that correlates multiple suspicious activities from the same process.
    Called by modules to report findings.
    """
    with HISTORY_LOCK:
        now = time.time()
        if pid not in EVENT_HISTORY:
            EVENT_HISTORY[pid] = {"name": process_name, "events": {}}
        
        # Add current event
        EVENT_HISTORY[pid]["events"][event_type] = now
        
        # Cleanup old events
        for p_id in list(EVENT_HISTORY.keys()):
            for e_type in list(EVENT_HISTORY[p_id]["events"].keys()):
                if now - EVENT_HISTORY[p_id]["events"][e_type] > CORRELATION_WINDOW_SECONDS:
                    del EVENT_HISTORY[p_id]["events"][e_type]
            if not EVENT_HISTORY[p_id]["events"]:
                del EVENT_HISTORY[p_id]

        # Correlation Logic: Keylogging + Network Activity = Critical Threat
        if pid in EVENT_HISTORY:
            events = EVENT_HISTORY[pid]["events"]
            if "keylogging" in events and "outbound_network" in events:
                dashboard.log_alert(
                    module_name="CORRELATION ENGINE",
                    alert_type="CRITICAL: ACTIVE DATA STEALER DETECTED",
                    description=(
                        f"Process '{process_name}' (PID: {pid}) has performed BOTH keylogging AND "
                        f"suspicious network activity within {CORRELATION_WINDOW_SECONDS} seconds. "
                        "This indicates a 99.9% probability of an active info-stealer exfiltrating data."
                    ),
                    process_name=process_name,
                    pid=pid
                )
                
                # AUTOMATIC RESPONSE as per prompt4.md requirements
                kill_process(pid)
