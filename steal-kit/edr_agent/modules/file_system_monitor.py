
import time
import os
import psutil
import win32process
import win32gui
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from modules import dashboard

SENSITIVE_FILES = [
    # Browsers
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Local", "Google", "Chrome", "User Data"), "process": "chrome.exe", "label": "Chrome Data"},
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Local", "BraveSoftware", "Brave-Browser", "User Data"), "process": "brave.exe", "label": "Brave Data"},
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Roaming", "Opera Software", "Opera GX Stable"), "process": "opera.exe", "label": "OperaGX Data"},
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Roaming", "Mozilla", "Firefox", "Profiles"), "process": "firefox.exe", "label": "Firefox Data"},
    
    # Crypto Wallets (Prompt 1 Feature)
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Roaming", "Exodus"), "process": "exodus.exe", "label": "Exodus Wallet"},
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Roaming", "Metamask"), "process": "chrome.exe", "label": "Metamask Extension"},
    
    # Games (Prompt 1 Feature)
    {"path": os.path.join(os.environ["USERPROFILE"], "AppData", "Roaming", ".minecraft"), "process": "javaw.exe", "label": "Minecraft Data"},
    {"path": os.path.join(os.environ["PROGRAMFILES(X86)"], "Steam", "config"), "process": "steam.exe", "label": "Steam Config"},
]

def get_suspect_processes(trusted_process_name):
    suspects = []
    try:
        hwnd = win32gui.GetForegroundWindow()
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        foreground_proc = psutil.Process(pid)
        if foreground_proc.name().lower() != trusted_process_name.lower():
            suspects.append({"name": foreground_proc.name(), "pid": pid, "reason": "Foreground process access"})
    except Exception: pass

    now = time.time()
    for proc in psutil.process_iter(['pid', 'name', 'create_time']):
        try:
            if now - proc.info['create_time'] < 15:
                name = proc.info['name'].lower()
                if name != trusted_process_name.lower() and name not in ['py.exe', 'python.exe', 'cmd.exe', 'conhost.exe']:
                    suspects.append({"name": proc.info['name'], "pid": proc.info['pid'], "reason": "Recently started process"})
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    return suspects

class MyEventHandler(FileSystemEventHandler):
    def on_modified(self, event): self.process_event(event, "modified")
    def on_created(self, event): self.process_event(event, "created")
    
    def process_event(self, event, event_type):
        if event.is_directory: return
        for target in SENSITIVE_FILES:
            if event.src_path.lower().startswith(target["path"].lower()):
                suspects = get_suspect_processes(target["process"])
                if suspects:
                    for s in suspects:
                        dashboard.log_alert(
                            module_name="File Monitor (BlackCap Intel)",
                            alert_type=f"Unauthorized {target['label']} Access",
                            description=f"Suspect process tried to access sensitive path: {event.src_path}",
                            process_name=s['name'],
                            pid=s['pid']
                        )

def start_monitoring():
    event_handler = MyEventHandler()
    observer = Observer()
    monitored_paths = set()
    for target in SENSITIVE_FILES:
        path = target["path"] if os.path.isdir(target["path"]) else os.path.dirname(target["path"])
        if os.path.exists(path) and path not in monitored_paths:
            observer.schedule(event_handler, path, recursive=True)
            monitored_paths.add(path)
            print(f'[*] Monitoring: {target["label"]}')
    observer.start()
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: observer.stop()
    observer.join()
