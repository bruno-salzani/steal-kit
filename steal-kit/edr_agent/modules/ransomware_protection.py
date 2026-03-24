import os
import time
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from modules import dashboard
import psutil
import win32gui
import win32process

# Bait directories (Honeypots) - Prompt 10
HONEYPOT_DIR = "c:\\EDR_Honeypot"
BAIT_FILES = ["Financial_Report_2026.docx", "Private_Keys.txt", "Passwords.kdbx", "Backup_Vault.zip"]

class HoneypotHandler(FileSystemEventHandler):
    """
    Monitors honeypot files. Any touch is a critical threat.
    (Prompt 10 Implementation)
    """
    def on_modified(self, event):
        if not event.is_directory:
            self.report_tampering(event.src_path, "MODIFIED")

    def on_deleted(self, event):
        if not event.is_directory:
            self.report_tampering(event.src_path, "DELETED")

    def report_tampering(self, file_path, action):
        # Identify process (Heuristic)
        pid, name = self.get_culprit_process()
        
        dashboard.log_alert(
            module_name="Ransomware Protection",
            alert_type="CRITICAL: HONEYPOT TAMPERED",
            description=(
                f"Bait file '{file_path}' was {action}. "
                "This is a high-confidence indicator of active Ransomware or Data Theft."
            ),
            process_name=name,
            pid=pid
        )
        
        # Immediate containment via core correlation (will be handled by server/core)
        import core
        core.report_event(name, pid, "ransomware_behavior")

    def get_culprit_process(self):
        """Heuristically identify the process using foreground window or recent processes."""
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            proc = psutil.Process(pid)
            return pid, proc.name()
        except:
            return None, "Unknown"

def setup_honeypots():
    """Creates the bait files if they don't exist."""
    if not os.path.exists(HONEYPOT_DIR):
        os.makedirs(HONEYPOT_DIR)
    
    for filename in BAIT_FILES:
        path = os.path.join(HONEYPOT_DIR, filename)
        if not os.path.exists(path):
            with open(path, "w") as f:
                f.write("CONFIDENTIAL DATA - DO NOT MODIFY - EDR PROTECTED")

def monitor_honeypots():
    setup_honeypots()
    event_handler = HoneypotHandler()
    observer = Observer()
    observer.schedule(event_handler, HONEYPOT_DIR, recursive=False)
    observer.start()
    print(f"[*] Ransomware Honeypot monitoring active in {HONEYPOT_DIR}")
    try:
        while True:
            time.sleep(10)
    except:
        observer.stop()
    observer.join()

def start_monitoring():
    monitor_honeypots()
