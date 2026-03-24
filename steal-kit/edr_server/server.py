
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from models import Alert, Registration
import core  # Import our server-side correlation engine
import uvicorn
import json
import os
from datetime import datetime
from typing import Dict, List

app = FastAPI(title="🛡️ EDR Elite Management Server")

# --- WebSocket Management ---
# Key: Agent ID (e.g., Hostname), Value: WebSocket object
CONNECTED_AGENTS: Dict[str, WebSocket] = {}

# Behavioral Baselines (UEBA-lite)
# Key: Hostname, Value: Set of known/common process names
BEHAVIORAL_BASELINE = {}
BASELINE_FILE = "edr_behavioral_baseline.json"
STORAGE_FILE = "central_edr_storage.json"

def load_baseline():
    global BEHAVIORAL_BASELINE
    if os.path.exists(BASELINE_FILE):
        try:
            with open(BASELINE_FILE, "r") as f:
                BEHAVIORAL_BASELINE = json.load(f)
        except Exception: BEHAVIORAL_BASELINE = {}

def save_baseline():
    with open(BASELINE_FILE, "w") as f:
        json.dump(BEHAVIORAL_BASELINE, f, indent=4)

@app.on_event("startup")
async def startup_event():
    load_baseline()

# --- Telemetry Ingestion with Pydantic (Prompt 8 & 9) ---
@app.post("/api/v1/ingest")
async def ingest_telemetry(alert: Alert):
    """
    Elite Telemetry Ingestion with Pydantic Validation & UEBA-lite Analysis.
    (Professional Level Improvement 2.1 & Prompt 8)
    """
    hostname = alert.hostname
    proc_name = alert.details.get("process_name")
    module = alert.module_name
    
    # --- 1. UEBA-lite Logic ---
    is_anomaly = alert.is_behavioral_anomaly
    if proc_name:
        if hostname not in BEHAVIORAL_BASELINE:
            BEHAVIORAL_BASELINE[hostname] = []
        
        if proc_name not in BEHAVIORAL_BASELINE[hostname]:
            # This is a new process for this host!
            # If it's performing sensitive actions, it's highly suspicious.
            if module in ["Network Monitor", "File Monitor", "Keylog Detector"]:
                is_anomaly = True
                print(f"[UEBA ALERT] Behavioral Anomaly: Process '{proc_name}' never seen before on {hostname} is performing {module} actions!")
            
            # Learn the behavior (after alert)
            BEHAVIORAL_BASELINE[hostname].append(proc_name)
            save_baseline()

    # --- 2. Server-Side Correlation (Prompt 9) ---
    is_critical_threat = core.process_and_correlate(alert)
    if is_critical_threat:
        print(f"[CORE] CRITICAL THREAT DETECTED: Automated response recommended for {hostname}")

    # --- 3. Store event ---
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = {
        "server_received": timestamp, 
        "is_behavioral_anomaly": is_anomaly,
        "is_critical_threat": is_critical_threat,
        "payload": alert.dict()
    }
    with open(STORAGE_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")
    
    return {
        "status": "received", 
        "id": timestamp, 
        "is_anomaly": is_anomaly,
        "is_critical_threat": is_critical_threat
    }

@app.post("/api/v1/register")
async def register_agent(reg: Registration):
    """Register a new agent (Prompt 8)"""
    print(f"[*] REGISTERING NEW AGENT: {reg.agent_id} at {reg.hostname} ({reg.ip_address})")
    return {"status": "success", "message": f"Agent {reg.agent_id} registered"}

# --- Dashboard API Endpoints (Prompt 9) ---
@app.get("/api/dashboard/alerts", response_model=List[Dict])
async def get_all_alerts():
    """Endpoint for the dashboard to fetch all registered alerts."""
    alerts = []
    if os.path.exists(STORAGE_FILE):
        try:
            with open(STORAGE_FILE, "r") as f:
                lines = f.readlines()
                for line in lines:
                    alerts.append(json.loads(line))
        except Exception: pass
    return alerts

@app.get("/api/dashboard/hosts")
async def get_monitored_hosts():
    """Endpoint to list all hosts that have reported alerts."""
    hosts = set()
    if os.path.exists(STORAGE_FILE):
        try:
            with open(STORAGE_FILE, "r") as f:
                lines = f.readlines()
                for line in lines:
                    data = json.loads(line)
                    hosts.add(data['payload']['hostname'])
        except Exception: pass
    return {"hosts": sorted(list(hosts))}

# --- WebSocket Bi-directional Command Channel (Improvement 3.2) ---
@app.websocket("/ws/v1/command/{agent_id}")
async def command_websocket(websocket: WebSocket, agent_id: str):
    await websocket.accept()
    CONNECTED_AGENTS[agent_id] = websocket
    print(f"[WS] Agent connected: {agent_id}")
    try:
        while True:
            # Receive heartbeat or responses from agent
            data = await websocket.receive_text()
            # print(f"[WS] Received from {agent_id}: {data}")
    except WebSocketDisconnect:
        if agent_id in CONNECTED_AGENTS:
            del CONNECTED_AGENTS[agent_id]
        print(f"[WS] Agent disconnected: {agent_id}")

# --- Management Dashboard ---
@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    # Load recent alerts
    alerts = []
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, "r") as f:
            lines = f.readlines()
            # Get last 10 alerts
            for line in lines[-10:]:
                alerts.append(json.loads(line))
    
    alerts_html = ""
    for alert in reversed(alerts):
        payload = alert['payload']
        severity_class = "severity-critical" if "CRITICAL" in payload.get('alert_type', '') or alert['is_behavioral_anomaly'] else "severity-high"
        alerts_html += f"""
        <div class="card {severity_class}">
            <strong>{payload.get('alert_type', 'Telemetry')}</strong> - {payload.get('hostname')} - {alert['server_received']}<br>
            <small>{payload.get('description', '')}</small><br>
            Process: {payload.get('process_name')} (PID: {payload.get('pid')})
        </div>
        """

    agents_html = ""
    for agent_id in CONNECTED_AGENTS.keys():
        agents_html += f"""
        <div class="agent-card">
            <span>🖥️ {agent_id}</span>
            <div class="actions">
                <button onclick="sendCommand('{agent_id}', 'isolate_host')">Isolate Host</button>
                <button onclick="sendCommand('{agent_id}', 'restore_network')">Restore Network</button>
                <button onclick="sendCommand('{agent_id}', 'collect_artifact', {{'pid': prompt('Enter PID:')}})">Collect Forensics</button>
            </div>
        </div>
        """

    html_content = f"""
    <html>
        <head>
            <title>🛡️ EDR Elite Management Dashboard</title>
            <meta http-equiv="refresh" content="30">
            <style>
                :root {{ --primary: #00e676; --bg: #0a0a0a; --card-bg: #151515; --text: #e0e0e0; }}
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: var(--bg); color: var(--text); padding: 20px; margin: 0; }}
                h1, h2 {{ color: var(--primary); text-transform: uppercase; letter-spacing: 2px; }}
                .container {{ display: flex; gap: 20px; }}
                .panel {{ flex: 1; background: var(--card-bg); padding: 20px; border-radius: 12px; border: 1px solid #333; height: 85vh; overflow-y: auto; }}
                .card {{ background: #202020; padding: 15px; border-radius: 8px; margin-bottom: 12px; border-left: 5px solid #444; }}
                .severity-critical {{ border-left-color: #ff1744; background: #2a1010; }}
                .severity-high {{ border-left-color: #ffea00; }}
                .agent-card {{ display: flex; justify-content: space-between; align-items: center; background: #202020; padding: 12px; border-radius: 8px; margin-bottom: 8px; border: 1px solid #333; }}
                button {{ background: var(--primary); color: black; border: none; padding: 8px 15px; border-radius: 4px; cursor: pointer; font-weight: bold; transition: 0.2s; }}
                button:hover {{ background: #00c853; transform: scale(1.05); }}
                .actions {{ display: flex; gap: 5px; }}
                ::-webkit-scrollbar {{ width: 8px; }}
                ::-webkit-scrollbar-thumb {{ background: #333; border-radius: 4px; }}
            </style>
            <script>
                async function sendCommand(agentId, command, params = {{}}) {{
                    const response = await fetch(`/api/v1/command/${{agentId}}?cmd=${{command}}`, {{ 
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify(params)
                    }});
                    const result = await response.json();
                    console.log(result);
                    alert(`Command Sent: ${{command}}\\nStatus: ${{result.status}}`);
                }}
            </script>
        </head>
        <body>
            <header style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
                <h1>🛡️ EDR Elite Command & Control</h1>
                <div style="background: #111; padding: 10px; border-radius: 8px; border: 1px solid var(--primary);">
                    STATUS: <span style="color: var(--primary);">OPERATIONAL</span> | AGENTS: {len(CONNECTED_AGENTS)}
                </div>
            </header>
            
            <div class="container">
                <div class="panel">
                    <h2>Recent Alerts & Anomalies</h2>
                    {alerts_html or "<p>Waiting for telemetry...</p>"}
                </div>
                
                <div class="panel">
                    <h2>Active Endpoints</h2>
                    {agents_html or "<p>No agents online.</p>"}
                </div>
            </div>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/api/v1/command/{agent_id}")
async def trigger_command(agent_id: str, cmd: str, params: Dict = None):
    if agent_id not in CONNECTED_AGENTS:
        return {"status": "error", "message": "Agent not found"}
    
    websocket = CONNECTED_AGENTS[agent_id]
    command_payload = {
        "command": cmd, 
        "params": params or {},
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        await websocket.send_text(json.dumps(command_payload))
        return {"status": "success", "command": cmd, "agent": agent_id}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    print("--- Starting EDR Elite Central Server (UEBA & WebSockets Enabled) ---")
    uvicorn.run(app, host="0.0.0.0", port=8000)
