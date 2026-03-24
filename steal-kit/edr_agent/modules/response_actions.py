
import os
import subprocess

def isolate_host():
    """
    Isolates the host from the network using Windows Firewall.
    (Professional Level Improvement 3.2)
    """
    print("[!!!] TRIGGERING HOST ISOLATION...")
    try:
        # 1. Create a rule to block all outbound traffic
        subprocess.run([
            "netsh", "advfirewall", "firewall", "add", "rule", 
            "name=EDR_ISOLATION_OUT", "dir=out", "action=block"
        ], check=True, capture_output=True)
        
        # 2. Create a rule to block all inbound traffic
        subprocess.run([
            "netsh", "advfirewall", "firewall", "add", "rule", 
            "name=EDR_ISOLATION_IN", "dir=in", "action=block"
        ], check=True, capture_output=True)
        
        print("[+] Host successfully isolated via Windows Firewall.")
        return True
    except Exception as e:
        print(f"[!] Failed to isolate host: {e}")
        return False

def restore_network():
    """Restores network by removing EDR isolation rules."""
    try:
        subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", "name=EDR_ISOLATION_OUT"], capture_output=True)
        subprocess.run(["netsh", "advfirewall", "firewall", "delete", "rule", "name=EDR_ISOLATION_IN"], capture_output=True)
        print("[+] Network connectivity restored.")
    except Exception: pass

def kill_process_by_pid(pid):
    """Enhanced process termination."""
    try:
        os.system(f"taskkill /F /PID {pid}")
        return True
    except Exception: return False
