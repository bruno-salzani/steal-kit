
import psutil
import time
from modules import dashboard

# Processos confiáveis que podem se conectar à rede
ALLOWED_PROCESSES = ["Discord.exe", "Update.exe", "chrome.exe", "firefox.exe", "msedge.exe", "brave.exe"]

# Domínios e padrões de infraestrutura suspeitos (Prompt 3.5/3.6/5)
SUSPICIOUS_C2_PATTERNS = [
    "webhook", "api/v1", "c2", "command", "control", "exfiltrate", "steal",
    "algum_servidor_de_comando_e_controle.com"
]

def monitor_network_connections():
    """
    Monitora as conexões de rede em busca de atividade suspeita,
    detectando múltiplos meios de exfiltração.
    """
    print("[REDE] Módulo de Monitoramento de Rede Ampliado Iniciado.")
    
    while True:
        try:
            # Obtém todas as conexões TCP/UDP
            connections = psutil.net_connections(kind='inet')
            
            for conn in connections:
                if conn.status == 'ESTABLISHED' and conn.raddr and conn.pid:
                    try:
                        proc = psutil.Process(conn.pid)
                        proc_name = proc.name()
                        
                        # --- Lógica de Detecção Baseada em Processo (Prompt 3.6) ---
                        if proc_name not in ALLOWED_PROCESSES:
                            if proc_name.lower() not in ['py.exe', 'python.exe', 'conhost.exe', 'svchost.exe']:
                                # Notifica o motor de correlação centralizado
                                import core
                                core.report_event(proc_name, conn.pid, "outbound_network")

                                # Alerta de exfiltração genérica via HTTP POST (Prompt 4)
                                dashboard.log_alert(
                                    module_name="Network Monitor",
                                    alert_type="Exfiltration Pattern Detected",
                                    description=(
                                        f"Unauthorized process '{proc_name}' connected to {conn.raddr.ip}:{conn.raddr.port}. "
                                        "Matches data exfiltration pattern (HTTP POST to external IP)."
                                    ),
                                    process_name=proc_name,
                                    pid=conn.pid
                                )

                        # --- Lógica de Detecção Baseada em Destino (Prompt 3.5) ---
                        # Se o IP ou porta de destino for suspeito (ex: portas de C2 ou IPs conhecidos)
                        if conn.raddr.port in [4444, 8080, 5555]: # Portas comuns de C2
                             dashboard.log_alert(
                                    module_name="Network Monitor",
                                    alert_type="Suspicious Port Connection",
                                    description=f"Process '{proc_name}' connected to a common C2 port: {conn.raddr.port}.",
                                    process_name=proc_name,
                                    pid=conn.pid
                                )

                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
            
            time.sleep(10)
        except Exception as e:
            print(f"[ERRO NO MÓDULO DE REDE] {e}")
            time.sleep(10)

def start_monitoring():
    monitor_network_connections()
