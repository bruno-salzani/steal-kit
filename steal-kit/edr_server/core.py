from datetime import datetime, timedelta
from collections import defaultdict
from typing import List, Dict
from models import Alert

# In-memory "database" for recent events per host (Prompt 9)
# In production, use Redis or a real DB.
recent_events: Dict[str, List[Dict]] = defaultdict(list)
CORRELATION_WINDOW = timedelta(minutes=2)

def process_and_correlate(alert: Alert) -> bool:
    """
    Core engine that correlates multiple suspicious activities from the same host.
    (Prompt 9 Improvement)
    """
    now = datetime.utcnow()
    hostname = alert.hostname
    
    # 1. Cleanup old events from window
    recent_events[hostname] = [
        event for event in recent_events[hostname]
        if now - event['internal_timestamp'] < CORRELATION_WINDOW
    ]
    
    # 2. Store current event
    current_event_info = {
        "internal_timestamp": now,
        "type": alert.event_type,
        "details": alert.details,
        "severity": alert.severity
    }
    recent_events[hostname].append(current_event_info)
    
    # 3. Correlation Logic (Rule 1: Keylogging + Outbound Network)
    event_types = {event['type'] for event in recent_events[hostname]}
    
    # Standardized types from our agents:
    # Python: Keylog.Detector.Keylogging.Detected, Network.Monitor.Exfiltration.Pattern.Detected
    # Rust: Network.Activity.Suspicious
    
    is_keylogging = any("Keylog" in t for t in event_types)
    is_network = any("Network" in t for t in event_types)
    is_lsass = any("LSASS" in t for t in event_types)
    is_ransomware = any("Ransomware" in t or "HONEYPOT" in t for t in event_types)
    
    # --- CORRELATION RULES (Prompt 10) ---

    # 1. Keylogger + Outbound Network
    if is_keylogging and is_network:
        print(f"[CORE] CRITICAL CORRELATION DETECTED on {hostname}: Keylogger behavior + Network Activity!")
        recent_events[hostname].clear()
        return True

    # 2. Ransomware / Honeypot activity (Direct Critical)
    if is_ransomware:
        print(f"[CORE] CRITICAL THREAT on {hostname}: RANSOMWARE ACTIVITY DETECTED!")
        # For ransomware, we don't necessarily clear, but we return critical status
        return True

    # 3. Credential Dumping (LSASS)
    if is_lsass:
        print(f"[CORE] CRITICAL THREAT on {hostname}: CREDENTIAL DUMPING (LSASS) ATTEMPT!")
        return True

    # 4. Lateral Movement Correlation (Prompt 10 - 2.2)
    # Pattern: LSASS access followed by scanning or new network connections from network services
    if is_lsass and is_network:
        print(f"[CORE] CRITICAL CORRELATION on {hostname}: LSASS access followed by Network Activity (Potential Lateral Movement)")
        return True
        
    return False
