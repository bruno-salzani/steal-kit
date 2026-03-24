
import time
import win32api
import win32con
import subprocess
from modules import dashboard

# Registry keys commonly used for persistence
STARTUP_KEYS = [
    (win32con.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
    (win32con.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
]

def get_registry_values(root, key_path):
    """Returns a dictionary of registry values for a given key."""
    values = {}
    try:
        key = win32api.RegOpenKeyEx(root, key_path, 0, win32con.KEY_READ)
        info = win32api.RegQueryInfoKey(key)
        for i in range(info[1]):
            val = win32api.RegEnumValue(key, i)
            values[val[0]] = val[1]
        win32api.RegCloseKey(key)
    except Exception: pass
    return values

def get_wmi_event_subscriptions():
    """Queries WMI for event filter/consumer/binding persistence."""
    try:
        # Check for WMI Event Consumers (Prompt 10 - 1.1)
        # Using wmic command line as a portable way to query WMI without 'wmi' library
        cmd = "wmic /namespace:\\\\root\\subscription path __EventFilter get Name"
        filters = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
        return filters.strip().split("\n")[1:] # Skip header
    except Exception:
        return []

def start_monitoring():
    print("Persistence (Registry & WMI) monitoring started.")
    
    # Create baseline for registry
    reg_baseline = {}
    for root, key_path in STARTUP_KEYS:
        reg_baseline[(root, key_path)] = get_registry_values(root, key_path)

    # Create baseline for WMI
    wmi_baseline = set(get_wmi_event_subscriptions())

    while True:
        try:
            # 1. Check Registry
            for (root, key_path), old_values in reg_baseline.items():
                current_values = get_registry_values(root, key_path)
                for name, val in current_values.items():
                    if name not in old_values or old_values[name] != val:
                        dashboard.log_alert(
                            module_name="Persistence Monitor",
                            alert_type="Registry Startup Modified",
                            description=f"New persistence entry detected in registry: {name} -> {val}"
                        )
                reg_baseline[(root, key_path)] = current_values
            
            # 2. Check WMI Event Subscriptions (Prompt 10)
            current_wmi = set(get_wmi_event_subscriptions())
            new_wmi = current_wmi - wmi_baseline
            if new_wmi:
                for filter_name in new_wmi:
                    if filter_name.strip():
                        dashboard.log_alert(
                            module_name="Persistence Monitor",
                            alert_type="WMI Event Subscription Detected",
                            description=f"New fileless persistence detected via WMI Event Filter: '{filter_name.strip()}'"
                        )
            wmi_baseline = current_wmi
                
            time.sleep(45) # Persistence checks can be less frequent
        except Exception as e:
            print(f"[!] Error in Persistence Monitor: {e}")
            time.sleep(45)
