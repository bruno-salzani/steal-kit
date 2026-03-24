
import os
import shutil
import psutil
import json
from datetime import datetime

QUARANTINE_DIR = "c:\\EDR_Quarantine"
ARTIFACTS_DIR = "c:\\EDR_Artifacts"

def ensure_dirs():
    for d in [QUARANTINE_DIR, ARTIFACTS_DIR]:
        if not os.path.exists(d):
            os.makedirs(d)

def collect_process_artifact(pid):
    """
    Collects forensic artifacts from a suspicious process.
    (Professional Level Improvement 3.2)
    """
    ensure_dirs()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    artifact_folder = os.path.join(ARTIFACTS_DIR, f"proc_{pid}_{timestamp}")
    os.makedirs(artifact_folder)

    try:
        proc = psutil.Process(pid)
        exe_path = proc.exe()
        
        # 1. Collect Metadata
        metadata = {
            "pid": pid,
            "name": proc.name(),
            "exe": exe_path,
            "cmdline": proc.cmdline(),
            "create_time": datetime.fromtimestamp(proc.create_time()).isoformat(),
            "connections": [str(c) for c in proc.connections()],
            "open_files": [f.path for f in proc.open_files()]
        }
        with open(os.path.join(artifact_folder, "metadata.json"), "w") as f:
            json.dump(metadata, f, indent=4)

        # 2. Collect Binary (if possible)
        if os.path.exists(exe_path):
            shutil.copy2(exe_path, os.path.join(artifact_folder, "binary_dump.bin"))
            print(f"[FORENSICS] Binary and metadata collected for PID {pid} in {artifact_folder}")
        
        return artifact_folder
    except Exception as e:
        print(f"[!] Forensic collection failed for PID {pid}: {e}")
        return None

def quarantine_file(file_path):
    """Moves a suspicious file to the EDR quarantine."""
    ensure_dirs()
    if not os.path.exists(file_path): return False
    try:
        filename = os.path.basename(file_path)
        dest = os.path.join(QUARANTINE_DIR, f"{filename}.quarantine")
        shutil.move(file_path, dest)
        print(f"[!] FILE QUARANTINED: {file_path} -> {dest}")
        return True
    except Exception as e:
        print(f"[!] Failed to quarantine {file_path}: {e}")
        return False
