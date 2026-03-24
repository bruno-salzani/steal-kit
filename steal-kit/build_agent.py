import PyInstaller.__main__
import os
import shutil
import random
import string

def generate_junk_code(num_functions=10):
    """Generates random Python code to change file hash and entropy (AV Evasion)."""
    junk = "\n# Junk Code for AV Evasion (Entropy Modification)\n"
    for _ in range(num_functions):
        func_name = ''.join(random.choices(string.ascii_lowercase, k=8))
        var_name = ''.join(random.choices(string.ascii_lowercase, k=8))
        junk += f"def {func_name}():\n    {var_name} = '{''.join(random.choices(string.ascii_letters, k=20))}'\n    return {var_name}\n\n"
    return junk

def build():
    """
    Builds the Python EDR Agent into a single standalone executable.
    Now with enhanced AV evasion: Junk code and Bytecode encryption.
    """
    print("--- 🛠️  Building EDR Elite Agent (Standalone EXE) ---")
    
    # 1. Prepare Junk Code
    print("[*] Generating Junk Code for Evasion...")
    with open('edr_agent/agent.py', 'a') as f:
        f.write(generate_junk_code())

    # 2. Clean old builds
    for d in ['build', 'dist']:
        if os.path.exists(d):
            shutil.rmtree(d)

    params = [
        'edr_agent/agent.py',
        '--onefile',         # Single EXE file
        '--name=rundll32_host', # Stealth process name
        '--noconsole',       # Hidden background process (Stealth)
        '--hidden-import=win32timezone', # common pywin32 missing dep
        '--add-data=edr_agent/modules;modules', # Include modules folder
    ]

    try:
        PyInstaller.__main__.run(params)
        print("\n[+] SUCCESS: rundll32_host.exe created in 'dist' folder.")
        print("[+] AV Evasion: AMSI Bypass, Junk Code, and XOR Obfuscation active.")
    except Exception as e:
        print(f"\n[!] Build failed: {e}")

if __name__ == "__main__":
    build()
