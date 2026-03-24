
import os
import hashlib
import glob
import time
from modules import dashboard

BASELINE_HASHES = {}

def get_file_hash(file_path):
    """Calculates the SHA-256 hash of a file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except FileNotFoundError:
        return None

def create_baseline():
    """Creates a baseline of file hashes for Discord."""
    discord_path = os.path.join(os.environ["LOCALAPPDATA"], "Discord")
    if not os.path.exists(discord_path):
        return

    for app_dir in glob.glob(os.path.join(discord_path, "app-*")):
        for root, _, files in os.walk(app_dir):
            for file in files:
                if file in ["app.asar", "index.js"]:
                    file_path = os.path.join(root, file)
                    BASELINE_HASHES[file_path] = get_file_hash(file_path)
    print("Baseline created for Discord files.")

def start_monitoring():
    print("Process injection monitoring started.")
    create_baseline()

    while True:
        for file_path, baseline_hash in BASELINE_HASHES.items():
            current_hash = get_file_hash(file_path)
            if current_hash and current_hash != baseline_hash:
                dashboard.log_alert(
                    module_name="Process Injection Detector",
                    alert_type="Discord File Modified",
                    description=f"File {file_path} has been modified!"
                )
        time.sleep(10)  # Check every 10 seconds
