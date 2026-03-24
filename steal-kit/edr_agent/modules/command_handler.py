import websocket
import json
import threading
import time
import socket
from modules import response_actions
from modules import forensic_collector

SERVER_WS_URL = "ws://localhost:8000/ws/v1/command/"

def on_message(ws, message):
    """Handles incoming commands from the EDR Server."""
    try:
        data = json.loads(message)
        command = data.get("command")
        params = data.get("params", {})
        print(f"[*] RECEIVED REMOTE COMMAND: {command}")

        if command == "isolate_host":
            success = response_actions.isolate_host()
            ws.send(json.dumps({"status": "executed", "command": "isolate_host", "success": success}))
        
        elif command == "restore_network":
            success = response_actions.restore_network()
            ws.send(json.dumps({"status": "executed", "command": "restore_network", "success": success}))
        
        elif command == "kill_process":
            pid = params.get("pid")
            if pid:
                success = response_actions.kill_process_by_pid(pid)
                ws.send(json.dumps({"status": "executed", "command": "kill_process", "pid": pid, "success": success}))
        
        elif command == "collect_artifact":
            pid = params.get("pid")
            if pid:
                artifact_path = forensic_collector.collect_process_artifact(pid)
                ws.send(json.dumps({"status": "executed", "command": "collect_artifact", "pid": pid, "artifact_path": artifact_path}))

    except Exception as e:
        print(f"[!] Error processing remote command: {e}")

def on_error(ws, error):
    print(f"[!] WebSocket Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print(f"[*] WebSocket Connection Closed: {close_msg}")

def on_open(ws):
    print("[*] WebSocket Connection Established with EDR Server.")

def start_command_channel():
    """
    Establishes a persistent WebSocket connection for remote command execution.
    (Professional Level Improvement 3.2)
    """
    hostname = socket.gethostname()
    ws_url = f"{SERVER_WS_URL}{hostname}"
    
    print(f"[*] Connecting to Command Channel at {ws_url}...")
    
    while True:
        try:
            ws = websocket.WebSocketApp(
                ws_url,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close
            )
            ws.run_forever()
        except Exception as e:
            print(f"[!] Command Channel Connection Failed: {e}. Retrying in 10s...")
        
        time.sleep(10)

def start_monitoring():
    # This is the entry point for agent.py
    start_command_channel()
