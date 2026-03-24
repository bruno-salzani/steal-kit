
import time
import re
import psutil
import win32clipboard
from modules import dashboard

# Crypto Address Patterns (BTC, ETH, etc.)
CRYPTO_PATTERNS = [
    r"^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$", # BTC
    r"^0x[a-fA-F0-9]{40}$",               # ETH
    r"^X[1-9A-HJ-NP-Za-km-z]{33}$",      # DASH
]

def get_clipboard_text():
    try:
        win32clipboard.OpenClipboard()
        data = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
        win32clipboard.CloseClipboard()
        return data
    except Exception: return None

def start_monitoring():
    print("Clipboard Hijacking monitoring started.")
    last_clipboard_data = ""

    while True:
        try:
            current_data = get_clipboard_text()
            if current_data and current_data != last_clipboard_data:
                # Check if the new data is a crypto address
                is_crypto = any(re.match(pattern, current_data.strip()) for pattern in CRYPTO_PATTERNS)
                
                if is_crypto:
                    # If a crypto address is copied, we check for suspicious processes
                    # that might be monitoring the clipboard.
                    # In User-Mode, we look for recently started processes or foreground windows.
                    import core
                    # Heuristic: If a crypto address is in clipboard, notify core
                    # Note: This is more complex to prove 'replacement' without drivers, 
                    # but we can alert on the 'context'.
                    dashboard.log_alert(
                        module_name="Clipboard Monitor",
                        alert_type="Sensitive Data Copied",
                        description="A cryptocurrency address was detected in the clipboard. Monitoring for hijacking attempts."
                    )
                
                last_clipboard_data = current_data
            
            time.sleep(5)
        except Exception: time.sleep(5)
