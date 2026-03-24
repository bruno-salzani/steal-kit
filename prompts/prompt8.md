Fase 0: O Blueprint - Redefinindo a Arquitetura e o Contrato de API
Antes de escrever qualquer código, precisamos definir como as duas partes (Agente Rust e Servidor Python) irão se comunicar. Este "contrato de API" é a fundação de todo o projeto.

1. Defina o Protocolo de Comunicação:

Protocolo: Usaremos REST/HTTP para a comunicação. É universal, fácil de depurar e perfeito para este caso de uso.
Formato de Dados: Todos os dados serão trocados em formato JSON.
2. Defina os Modelos de Dados (Data Models): Pense em quais informações o agente precisa enviar. Vamos criar um modelo JSON padrão para um alerta. Este será o "envelope" para todas as comunicações.

Modelo de Alerta (alert_model.json):

{
  "agent_id": "unique-agent-identifier-123",
  "timestamp_utc": "2023-10-27T10:00:00Z",
  "hostname": "DESKTOP-A3B6LV6",
  "username": "USER",
  "event_type": "Network.Connection.Suspicious", 
  "severity": "HIGH",
  "details": {
    "process_name": "powershell.exe",
    "process_pid": 4128,
    "destination_ip": "104.22.5.148",
    "destination_port": 443,
    "reason": "Process not in allowed list established connection to known C2 domain pattern."
  }
}
15 lines (15 loc) · 462 B



event_type: Um tipo de evento padronizado (ex: FileSystem.Access.Denied, Process.Injection.HashMismatch, Keylogging.HookInstalled).
details: Um objeto flexível para conter informações específicas de cada tipo de alerta.
3. Defina os Endpoints da API no Servidor: O servidor Python irá expor alguns "endereços" (endpoints) para o agente usar.

POST /api/v1/register: O agente chama este endpoint uma única vez ao ser iniciado para se "registrar" no servidor e talvez obter uma configuração inicial.
POST /api/v1/ingest: Este será o endpoint principal. O agente enviará todos os seus alertas para cá.
Agora que temos o plano, vamos construir as duas partes.

Fase 1: Construindo o Servidor Central em Python (O Cérebro)
O objetivo é transformar seu dashboard.py e core.py em um servidor de API robusto. Usaremos o framework FastAPI por sua performance e facilidade de uso.

Passo 1: Estruturar o Projeto do Servidor Crie uma nova pasta para o servidor para manter tudo organizado.

edr-plataform/
├── edr-server/
│   ├── main.py             # Arquivo principal da API
│   ├── models.py           # Definição dos modelos de dados (Pydantic)
│   ├── core.py             # Lógica de correlação e análise
│   └── requirements.txt
└── edr-agent-rust/         # (Pasta para o projeto Rust,
7 lines (7 loc) · 322 B

Passo 2: Instalar as Dependências Dentro de edr-server/requirements.txt, adicione:

fastapi
uvicorn[standard]
p
3 lines (3 loc) · 34 B

Instale com: pip install -r requirements.txt

Passo 3: Criar os Modelos de Dados com Pydantic Em edr-server/models.py, traduza o modelo JSON que definimos para uma classe Pydantic. Isso dará validação automática de dados.

# edr-server/models.py
from pydantic import BaseModel
from typing import Dict, Any
class Alert(BaseModel):
    agent_id: str
    timestamp_utc: str
    hostname: str
    username: str
    event_type: str
    severity: str
    details: Dict[str, Any
12 lines (11 loc) · 250 B

Passo 4: Criar o Servidor de API em main.py Este será o ponto de entrada para todas as comunicações do agente.

# edr-server/main.py
from fastapi import FastAPI, HTTPException
from models import Alert
import core # Importa seu motor de correlação
app = FastAPI(title="EDR Central Server")
print("--- Servidor Central EDR Iniciado ---")
print("Aguardando alertas dos agentes...")
@app.get("/")
def read_root():
    return {"status": "EDR Server is running"}
@app.post("/api/v1/ingest")
async def ingest_alert(alert: Alert):
    """
    Recebe, processa e correlaciona um alerta enviado por um agente.
    """
    print("\n--- ALERTA RECEBIDO ---")
    print(f"Agente: {alert.agent_id} | Host: {alert.hostname}")
    print(f"Tipo: {alert.event_type} | Severidade: {alert.severity}")
    print(f"Detalhes: {alert.details}")
    # Aqui você chama a lógica do seu motor de correlação
    # Exemplo:
    # is_critical = core.process_and_correlate(alert)
    # if is_critical:
    # print("[CRÍTICO] Ameaça complexa detectada! Iniciando resposta...")
    # core.initiate_response(alert.agent_id, alert.details.get('process_pid'))
    
    return {"status": "Alert received and processed"}
# Para executar o servidor:
# No terminal, na pasta edr-server/, rode
35 lines (28 loc) · 1.2 KB



Para rodar o servidor: Abra um terminal na pasta edr-server/ e execute uvicorn main:app --reload. Agora você tem um servidor rodando e pronto para receber alertas na porta 8000.

Fase 2: Migrando o Agente para Rust (O Sensor)
Agora a parte desafiadora e recompensadora. Vamos construir o novo agente em Rust que irá conversar com nosso servidor Python.

Passo 1: Preparar o Ambiente Rust

Instale o Rust: Siga as instruções em rustup.rs.
Crie o Projeto: No terminal (fora da pasta do servidor), execute: cargo new edr-agent-rust.
Passo 2: Adicionar as Dependências (Crates) Abra o arquivo Cargo.toml na pasta edr-agent-rust/ e adicione as bibliotecas (crates) que vamos precisar:

[dependencies]
sysinfo = "0.29"      # Equivalente ao psutil para info de sistema
tokio = { version = "1", features = ["full"] } # Para multithreading assíncrono
reqwest = { version = "0.11", features = ["json"] } # Para fazer requisições HTTP
serde = { version = "1.0", features = ["derive"] } # Para serializar/desserializar JSON
serde_json = "1.0"
6 lines (6 loc) · 348 B

Execute cargo build no terminal (dentro da pasta do agente) para baixar as dependências.

Passo 3: Estruturar o Código do Agente Rust Dentro da pasta src/, você pode criar um arquivo main.rs (o orquestrador) e uma pasta modules/ para cada detector, assim como no seu projeto Python.

Passo 4: Implementar a Comunicação com o Servidor Primeiro, vamos fazer o agente enviar um alerta de teste.

// src/main.rs
// Importa as crates e módulos necessários
use reqwest::Client;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use tokio::time::{sleep, Duration};
// Define a estrutura do Alerta em Rust, espelhando o modelo Pydantic
#[derive(Serialize, Deserialize, Debug)]
struct Alert {
    agent_id: String,
    timestamp_utc: String,
    hostname: String,
    username: String,
    event_type: String,
    severity: String,
    details: HashMap<String, serde_json::Value>,
}
// Função assíncrona para enviar o alerta
async fn send_alert(client: &Client, alert: &Alert) -> Result<(), reqwest::Error> {
    let server_url = "http://127.0.0.1:8000/api/v1/ingest";
    println!("Enviando alerta para o servidor: {:?}", alert.event_type);
    client.post(server_url)
       .json(alert)
       .send()
       .await?;
    
    Ok(())
}
#[tokio::main]
async fn main() {
    println!("--- Agente EDR (Rust) Iniciado ---");
    
    let http_client = Client::new();
    
    // Loop principal do agente
    loop {
        // --- SIMULAÇÃO DE UMA DETECÇÃO ---
        // Aqui você chamaria seus módulos de detecção.
        // Se um deles detectar algo, ele cria um objeto Alert.
        
        // Exemplo: Simular um alerta de rede suspeita
        let mut details = HashMap::new();
        details.insert("process_name".to_string(), serde_json::json!("malware.exe"));
        details.insert("destination_ip".to_string(), serde_json::json!("6.6.6.6"));
        let test_alert = Alert {
            agent_id: "rust-agent-001".to_string(),
            timestamp_utc: chrono::Utc::now().to_rfc3339(),
            hostname: "DESKTOP-RUST".to_string(),
            username: "RustUser".to_string(),
            event_type: "Network.Connection.Suspicious".to_string(),
            severity: "HIGH".to_string(),
            details: details,
        };
        // Envia o alerta para o servidor Python
        if let Err(e) = send_alert(&http_client, &test_alert).await {
            eprintln!("Falha ao enviar alerta: {}", e);
        }
        // Pausa antes da próxima simulação/verificação
        sleep(Duration::from_secs(15)).await;
    }
}
69 lines (57 loc) · 2.1 KB



Passo 5: Rodar e Integrar

Inicie o Servidor Python: Em um terminal, navegue até edr-server/ e execute uvicorn main:app --reload.
Inicie o Agente Rust: Em outro terminal, navegue até edr-agent-rust/ e execute cargo run.
Você verá o agente Rust imprimir "Enviando alerta..." e, no terminal do servidor Python, a mensagem "ALERTA RECEBIDO" aparecerá, mostrando os dados que o agente Rust enviou.

Parabéns! Você acabou de criar a espinha dorsal de um sistema EDR de arquitetura híbrida.