use sysinfo::{System, SystemExt, ProcessExt, DiskUsage};
use crate::{Alert, send_alert};
use reqwest::Client;
use tokio::time::{sleep, Duration};
use std::collections::HashMap;
use chrono;

pub async fn monitor_network(client: Client, agent_id: String, hostname: String) {
    println!("[REDE] Módulo de Monitoramento de Rede (Rust) Iniciado.");
    let mut sys = System::new_all();
    let username = whoami::username();
    
    // Processos confiáveis que podem legitimamente fazer conexões
    let allowed_processes = ["Discord.exe", "chrome.exe", "firefox.exe", "msedge.exe", "Update.exe", "EDR_Agent_Elite.exe"];

    loop {
        sys.refresh_processes();
        
        for (pid, process) in sys.processes() {
            let proc_name = process.name();
            
            // REGRA DE DETECÇÃO (Prompt 9):
            // Se o processo não está na lista de permissões e tem atividade de disco/rede cumulativa
            if !allowed_processes.contains(&proc_name) {
                let usage = process.disk_usage();
                let total_activity = usage.total_written_bytes + usage.total_read_bytes;
                
                if total_activity > 0 {
                    let mut details = HashMap::new();
                    details.insert("process_name".to_string(), serde_json::json!(proc_name));
                    details.insert("pid".to_string(), serde_json::json!(pid.as_u32()));
                    details.insert("total_activity_bytes".to_string(), serde_json::json!(total_activity));

                    let alert = Alert {
                        agent_id: agent_id.clone(),
                        timestamp_utc: chrono::Utc::now().to_rfc3339(),
                        hostname: hostname.clone(),
                        username: username.clone(),
                        event_type: "Network.Activity.Suspicious".to_string(),
                        severity: "MEDIUM".to_string(),
                        description: format!("Suspicious activity from unauthorized process: {}", proc_name),
                        module_name: "Rust Network Analyzer".to_string(),
                        details,
                        is_behavioral_anomaly: false,
                    };

                    if let Err(e) = send_alert(&client, &alert).await {
                        eprintln!("[REDE] Falha ao enviar alerta de rede: {}", e);
                    }
                }
            }
        }
        
        sleep(Duration::from_secs(20)).await;
    }
}
