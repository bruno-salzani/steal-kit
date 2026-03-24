
import os
import requests
import json
import socket
import getpass
from datetime import datetime
from modules import stealth_utils

# Obfuscated Webhook URL (AV Evasion)
ENCODED_WEBHOOK = "==QTI1kZzEzQrlTWylkewIVTFdlZml3V5olSKJnd6x2athFTzE1bHV0QLhGRM5UOS92YxtmRZZ3NvtWbYdHZnJWWj9EWZ9iNxUDOzEzN5cTNwATNzAzM4QTMvM3av9GaiV2dvkGch9SbvNmLkJ3bjNXak9yL6MHc0RHa"
DISCORD_WEBHOOK_URL = stealth_utils.decrypt_string(ENCODED_WEBHOOK)

# Central Management Server (Scalability as per Prompt 6 & 8)
CENTRAL_SERVER_URL = "http://localhost:8000/api/v1/ingest"

# Forensic Log File
FORENSIC_LOG_FILE = "edr_forensic_data.json"

def get_hostname():
    return socket.gethostname()

def get_username():
    return getpass.getuser()

def send_to_discord(alert_data):
    """Sends the alert data to the specified Discord Webhook."""
    if not DISCORD_WEBHOOK_URL: return
    payload = {
        "embeds": [
            {
                "title": f"🚨 EDR ALERT: {alert_data['event_type']}",
                "description": alert_data['description'],
                "color": 16711680 if "CRITICAL" in alert_data['severity'] else 16776960,
                "fields": [
                    {"name": "Module", "value": alert_data['module_name'], "inline": True},
                    {"name": "Host", "value": alert_data['hostname'], "inline": True},
                    {"name": "User", "value": alert_data['username'], "inline": True},
                    {"name": "Timestamp", "value": alert_data['timestamp_utc'], "inline": True},
                ],
                "footer": {"text": "EDR Agent - Elite Architecture"}
            }
        ]
    }
    if alert_data['details'].get('process_name'):
        payload["embeds"][0]["fields"].append(
            {"name": "Process", "value": f"{alert_data['details']['process_name']} (PID: {alert_data['details']['pid']})", "inline": False}
        )
    try: requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
    except Exception: pass

def send_to_central_server(alert_data):
    """Sends telemetry to the central management server using standardized Alert Model."""
    try:
        response = requests.post(CENTRAL_SERVER_URL, json=alert_data, timeout=3)
        if response.status_code == 200:
            result = response.json()
            if result.get("is_anomaly"):
                print(f"[UEBA] SERVER DETECTED BEHAVIORAL ANOMALY ON THIS HOST!")
    except Exception as e:
        print(f"[!] Server Communication Error: {e}")

def save_forensic_log(alert_data):
    """Saves the alert in a structured JSON format for forensic analysis."""
    try:
        if not os.path.exists(FORENSIC_LOG_FILE):
            with open(FORENSIC_LOG_FILE, "w") as f: json.dump([], f)
        with open(FORENSIC_LOG_FILE, "r+") as f:
            data = json.load(f)
            data.append(alert_data)
            f.seek(0)
            json.dump(data, f, indent=4)
    except Exception: pass

def log_alert(module_name, alert_type, description, process_name=None, pid=None, executable_path=None):
    """Formats and exfiltrates alerts via multiple elite channels (Prompt 8 Standard)."""
    timestamp = datetime.utcnow().isoformat()
    
    # Standardized Alert Model (Prompt 8)
    alert_data = {
        "agent_id": f"py-agent-{get_hostname()}",
        "timestamp_utc": timestamp,
        "hostname": get_hostname(),
        "username": get_username(),
        "event_type": f"{module_name.replace(' ', '.')}.{alert_type.replace(' ', '.')}",
        "severity": "HIGH" if "CRITICAL" not in alert_type else "CRITICAL",
        "module_name": module_name,
        "description": description,
        "details": {
            "process_name": process_name,
            "pid": pid,
            "executable_path": executable_path
        },
        "is_behavioral_anomaly": False
    }

    # 1. Local CLI Output
    print(f"\n[!!!] EDR ALERT: {alert_type} | Module: {module_name} | PID: {pid}")

    # 2. Discord Exfiltration
    send_to_discord(alert_data)

    # 3. Central Server Ingestion (Standardized Pydantic Model)
    send_to_central_server(alert_data)

    # 4. Forensic Logging
    save_forensic_log(alert_data)

    # 5. Automatic Forensic Collection for Critical Alerts
    if "CRITICAL" in alert_type and pid:
        from modules import forensic_collector
        forensic_collector.collect_process_artifact(pid)

def start_dashboard():
    print("EDR Elite Dashboard & Multi-Channel Exfiltration active.")
