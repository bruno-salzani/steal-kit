Excelente. Você está pronto para a parte mais gratificante do projeto: dar vida à arquitetura híbrida. Detalhar estes próximos passos é crucial, pois é aqui que a teoria se transforma em código funcional e robusto.

Vamos quebrar cada um desses três objetivos em um guia técnico e prático.

Próximo Passo 1: Portar a Lógica (Módulo por Módulo) de Python para Rust
Objetivo: Recriar as capacidades de detecção do seu agente Python no novo agente Rust, mantendo a organização modular. Escolheremos um módulo como exemplo prático: o Analisador de Tráfego de Rede.

Passo 1.1: Organizar a Estrutura de Módulos em Rust Rust usa um sistema de módulos explícito. Para manter o código limpo, vamos criar um diretório modules dentro de src/.

Crie a seguinte estrutura de arquivos:
    edr-agent-rust/
    └── src/
        ├── modules/
        │   ├── mod.rs
        │   └── network_analyzer.rs
        └── main.rs
6 lines (6 loc) · 162 B

No arquivo src/modules/mod.rs, declare quais arquivos fazem parte deste diretório de módulos. Este arquivo age como uma "cola".
    // src/modules/mod.rs
    
2 lines (2 loc) · 112 B

No seu arquivo src/main.rs, agora você pode importar e usar o código do seu novo módulo:
    // src/main.rs
    mod modules; // Diz ao main
2 lines (2 loc) · 105 B

Passo 1.2: Escrever a Lógica de Detecção em network_analyzer.rs Vamos recriar a funcionalidade que você tinha com psutil, mas agora usando sysinfo em Rust. O objetivo é o mesmo: encontrar processos não autorizados fazendo conexões de rede.

// src/modules/network_analyzer.rs
use sysinfo::{System, SystemExt, ProcessExt, NetworkExt, NetworksExt};
use crate::{Alert, send_alert}; // Importa as estruturas do main.rs
use reqwest::Client;
use tokio::time::{sleep, Duration};
use std::collections::HashMap;
pub async fn monitor_network(client: Client) {
    println!("[REDE] Módulo de Monitoramento de Rede (Rust) Iniciado.");
    let mut sys = System::new_all();
    // Lista de processos que podem legitimamente fazer conexões "barulhentas"
    let allowed_processes = ["Discord.exe", "chrome.exe", "firefox.exe", "msedge.exe", "Update.exe"];
    loop {
        sys.refresh_processes();
        sys.refresh_networks();
        for (pid, process) in sys.processes() {
            // REGRA DE DETECÇÃO:
            // Se o processo não está na lista de permissões e tem atividade de rede,
            // ele se torna um candidato a análise mais profunda.
            if!allowed_processes.contains(&process.name()) {
                
                // Em sysinfo, a atividade de rede é cumulativa.
                // Precisamos verificar se a atividade está aumentando.
                // Para simplificar, vamos gerar um alerta se um processo não permitido
                // tiver qualquer atividade de rede registrada.
                // Uma versão avançada guardaria o estado anterior para ver a diferença.
                let network_usage = process.disk_usage().total_written_bytes + process.disk_usage().total_read_bytes;
                if network_usage > 0 { // Simplificação: qualquer atividade é notada
                    
                    // --- Um candidato a alerta foi encontrado! ---
                    // Em um cenário real, você faria uma análise mais profunda aqui.
                    // Ex: verificar para qual IP ele está se conectando (requer crates mais avançadas).
                    // Por agora, vamos criar e enviar o alerta.
                    
                    println!("[REDE] Atividade suspeita detectada do processo: {}", process.name());
                    let mut details = HashMap::new();
                    details.insert("process_name".to_string(), serde_json::json!(process.name()));
                    details.insert("process_pid".to_string(), serde_json::json!(pid.as_u32()));
                    details.insert("cumulative_network_bytes".to_string(), serde_json::json!(network_usage));
                    let network_alert = Alert {
                        agent_id: "rust-agent-001".to_string(),
                        timestamp_utc: chrono::Utc::now().to_rfc3339(),
                        hostname: sys.host_name().unwrap_or_else(|| "Unknown".to_string()),
                        username: "CurrentUser".to_string(), // Obter o usuário real é um passo adicional
                        event_type: "Network.Activity.Suspicious".to_string(),
                        severity: "MEDIUM".to_string(),
                        details: details,
                    };
                    // Envia o alerta para o servidor Python
                    if let Err(e) = send_alert(&client, &network_alert).await {
                        eprintln!("[REDE] Falha ao enviar alerta de rede: {}", e);
                    }
                }
            }
        }
        
        // Pausa antes da próxima verificação
        sleep(Duration::from_secs(20)).await;
    }
}
67 lines (55 loc) · 3.3 KB



Repita o Passo 1.2 para cada módulo: Crie um novo arquivo .rs na pasta modules, declare-o no mod.rs e escreva a lógica de detecção para aquele vetor específico (injeção de processo, acesso a arquivos, etc.).

Próximo Passo 2: Multithreading em Rust com Tokio
Objetivo: Fazer com que cada módulo de detecção rode em seu próprio "espaço", em paralelo, sem que um bloqueie o outro. Se o monitor de rede estiver lento, ele não deve impedir o monitor de arquivos de funcionar.

Passo 2.1: Modificar main.rs para Usar Tarefas (Tasks) Tokio tokio::spawn é a forma idiomática de criar uma "green thread" ou tarefa assíncrona. Ela roda de forma concorrente com outras tarefas.

// src/main.rs (versão aprimorada com multithreading)
mod modules; // Importa nosso diretório de módulos
use modules::network_analyzer::monitor_network; // Importa a função específica
//... (o resto das importações e a definição da struct Alert e da função send_alert)...
#[tokio::main]
async fn main() {
    println!("--- Agente EDR (Rust) Iniciado ---");
    
    let http_client = Client::new();
    let mut tasks = vec![];
    // --- Inicia o Módulo de Monitoramento de Rede ---
    let network_client = http_client.clone(); // Clona o client para a nova task
    let network_task = tokio::spawn(async move {
        monitor_network(network_client).await;
    });
    tasks.push(network_task);
    println!("[CORE] Módulo de Rede despachado para uma task separada.");
    // --- Inicia o Módulo de Detecção de Injeção (Exemplo) ---
    // let injection_client = http_client.clone();
    // let injection_task = tokio::spawn(async move {
    // modules::process_injection::monitor_injection(injection_client).await;
    // });
    // tasks.push(injection_task);
    // println!("[CORE] Módulo de Injeção de Processo despachado.");
    println!("\nTodos os módulos estão em execução em paralelo.");
    // Espera que todas as tarefas terminem (neste caso, nunca, pois são loops infinitos)
    for task in tasks {
        let _ = task.await;
    }
}
37 lines (29 loc) · 1.4 KB



O que mudou?

Clonagem do Cliente: http_client é clonado para cada tarefa. reqwest::Client é projetado para ser clonado de forma barata e segura.
tokio::spawn: Envolvemos a chamada de cada módulo em tokio::spawn. Isso imediatamente despacha a função para ser executada no "background" pelo runtime do Tokio.
async move: Informa ao Rust para mover a posse das variáveis (como o network_client) para dentro da nova tarefa.
Aguardar Tarefas: O loop for task in tasks garante que o programa principal não termine enquanto as tarefas estiverem rodando.
Agora, cada módulo opera de forma independente, exatamente como no seu agente Python com a biblioteca threading.

Próximo Passo 3: Enriquecer o Servidor Python
Objetivo: Transformar o servidor de um simples "receptor de alertas" para o cérebro da operação, capaz de correlacionar eventos e servir dados para um futuro dashboard.

Passo 3.1: Implementar o Motor de Correlação em core.py A correlação transforma múltiplos alertas de baixa confiança em um único incidente de alta confiança.

# edr-server/core.py
from datetime import datetime, timedelta
from collections import defaultdict
# Um "banco de dados" em memória para armazenar eventos recentes por host.
# Em um projeto real, isso seria substituído por Redis ou um banco de dados real.
recent_events = defaultdict(list)
CORRELATION_WINDOW = timedelta(minutes=2) # Janela de tempo para correlacionar eventos
def process_and_correlate(alert):
    """
    Processa um novo alerta e verifica se ele se correlaciona com eventos recentes.
    """
    now = datetime.utcnow()
    hostname = alert.hostname
    # Remove eventos antigos que saíram da janela de correlação
    recent_events[hostname] = [
        event for event in recent_events[hostname]
        if now - event['timestamp'] < CORRELATION_WINDOW
    ]
    # Armazena o evento atual
    current_event_info = {
        "timestamp": now,
        "type": alert.event_type,
        "details": alert.details
    }
    recent_events[hostname].append(current_event_info)
    # --- LÓGICA DE CORRELAÇÃO ---
    # REGRA 1: Keylogging seguido por Atividade de Rede
    event_types_in_window = {event['type'] for event in recent_events[hostname]}
    if "Keylogging.HookInstalled" in event_types_in_window and \
       "Network.Activity.Suspicious" in event_types_in_window:
        
        # Encontrou uma correlação!
        print(f"[CORE] CORRELAÇÃO CRÍTICA DETECTADA no host {hostname}: Keylogger com exfiltração de dados!")
        
        # Limpa os eventos para não alertar de novo sobre a mesma correlação
        recent_events[hostname].clear() 
        return True # Retorna True para indicar um incidente crítico
    return False
45 lines (36 loc) · 1.6 KB



Integre isso no main.py:

# edr-server/main.py (dentro da função ingest_alert)
#...
import core
@app.post("/api/v1/ingest")
async def ingest_alert(alert: Alert):
    # ... (imprime o alerta recebido)
    is_critical = core.process_and_correlate(alert)
    if is_critical:
        # Aqui você pode iniciar uma resposta automática, como enviar um alerta para um canal separado
        print("Ação de resposta automática seria iniciada aqui.")
    
    return {"status
13 lines (11 loc) · 467 B

Passo 3.2: Construir a API para o Dashboard Web O seu futuro dashboard (em React, Vue, etc.) precisará de endpoints para buscar os dados.

Armazenamento: Primeiro, precisamos salvar os alertas. Modifique o main.py para salvar cada alerta em um arquivo JSON (simulando um banco de dados).
    # edr-server/main.py
    import json
    DB_FILE = "alerts_db.json"
    def save_alert_to_db(alert: Alert):
        try:
            with open(DB_FILE, "r+") as f:
                data = json.load(f)
                data.append(alert.dict())
                f.seek(0)
                json.dump(data, f, indent=4)
        except (FileNotFoundError, json.JSONDecodeError):
            with open(DB_FILE, "w") as f:
                json.dump([alert.dict()], f, indent=4)
    # Dentro de ingest_alert, chame save_alert_to
17 lines (14 loc) · 534 B

Crie os Endpoints da API do Dashboard: Adicione estas novas rotas ao seu main.py.
    # edr-server/main.py
    from typing import List
    @app.get("/api/dashboard/alerts", response_model=List[Alert])
    async def get_all_alerts():
        """
        Endpoint para o dashboard buscar todos os alertas registrados.
        """
        try:
            with open(DB_FILE, "r") as f:
                alerts = json.load(f)
                return alerts
        except FileNotFoundError:
            return []
    @app.get("/api/dashboard/hosts")
    async def get_monitored_hosts():
        """
        Endpoint para listar todos os hosts que reportaram alertas.
        """
        try:
            with open(DB_FILE, "r") as f:
                alerts = json.load(f)
                hostnames = sorted(list(set(alert['hostname'] for alert in alerts)))
                return {"hosts": hostnames}
        except FileNotFoundError:
            return {"hosts": []}
27 lines (25 loc) · 881 B



Agora, você tem um servidor que não apenas recebe dados, mas também os analisa e os prepara para serem consumidos por uma interface de usuário, completando o ciclo de uma plataforma de segurança profissional.