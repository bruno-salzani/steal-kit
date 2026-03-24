use tokio;
use sysinfo::{System, SystemExt, ProcessExt};
use reqwest;
use serde::{Serialize, Deserialize};
use std::time::{Duration};
use std::sync::Arc;
use tokio::sync::Mutex;
use std::collections::HashMap;
use chrono;

mod modules; // Import Rust modules

// Elite Agent Configuration
const SERVER_API_URL: &str = "http://localhost:8000/api/v1/ingest";
const REGISTER_URL: &str = "http://localhost:8000/api/v1/register";
const WS_URL: &str = "ws://localhost:8000/ws/v1/command/";

#[derive(Serialize, Deserialize, Debug, Clone)]
pub struct Alert {
    pub agent_id: String,
    pub timestamp_utc: String,
    pub hostname: String,
    pub username: String,
    pub event_type: String,
    pub severity: String,
    pub description: String,
    pub module_name: String,
    pub details: HashMap<String, serde_json::Value>,
    pub is_behavioral_anomaly: bool,
}

#[derive(Serialize, Deserialize, Debug)]
struct Registration {
    agent_id: String,
    hostname: String,
    os_version: String,
    ip_address: String,
}

pub async fn send_alert(client: &reqwest::Client, alert: &Alert) -> Result<(), reqwest::Error> {
    println!("[*] Sending alert to server: {}", alert.event_type);
    client.post(SERVER_API_URL)
        .json(alert)
        .send()
        .await?;
    Ok(())
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("============================================================");
    println!("--- 🛡️  EDR ELITE AGENT (RUST) : HIGH PERFORMANCE SENSOR ---");
    println!("      Architecture: Hybrid (Rust Sensor + Python Brain)");
    println!("============================================================");

    let hostname = hostname::get()?.to_string_lossy().to_string();
    let username = whoami::username();
    let local_ip = local_ip_address::local_ip().map(|ip| ip.to_string()).unwrap_or_else(|_| "0.0.0.0".to_string());
    
    let agent_id = format!("rust-agent-{}", hostname);
    let client = reqwest::Client::new();
    let system = Arc::new(Mutex::new(System::new_all()));

    // Registration (Prompt 8 - Real Data)
    let reg = Registration {
        agent_id: agent_id.clone(),
        hostname: hostname.clone(),
        os_version: format!("{} {}", whoami::distro(), whoami::arch()),
        ip_address: local_ip.clone(),
    };
    
    match client.post(REGISTER_URL).json(&reg).send().await {
        Ok(_) => println!("[+] Agent registered successfully as {} ({}).", username, local_ip),
        Err(e) => eprintln!("[!] Registration failed: {}", e),
    }

    let mut tasks = vec![];

    // 1. Module: Process Monitor (sysinfo)
    let sys_clone = system.clone();
    let hostname_clone = hostname.clone();
    let username_clone = username.clone();
    let agent_id_clone = agent_id.clone();
    let client_clone = client.clone();
    let process_task = tokio::spawn(async move {
        println!("[*] Rust Process Monitor module active.");
        loop {
            let mut sys = sys_clone.lock().await;
            sys.refresh_processes();
            
            for (pid, process) in sys.processes() {
                if process.name().to_lowercase().contains("malware") {
                    let mut details = HashMap::new();
                    details.insert("process_name".to_string(), serde_json::json!(process.name()));
                    details.insert("pid".to_string(), serde_json::json!(pid.as_u32()));

                    let alert = Alert {
                        agent_id: agent_id_clone.clone(),
                        timestamp_utc: chrono::Utc::now().to_rfc3339(),
                        hostname: hostname_clone.clone(),
                        username: username_clone.clone(),
                        event_type: "Process.Suspicious.Name".to_string(),
                        severity: "HIGH".to_string(),
                        description: format!("Detected suspicious process name: {}", process.name()),
                        module_name: "Rust Process Monitor".to_string(),
                        details,
                        is_behavioral_anomaly: false,
                    };
                    let _ = send_alert(&client_clone, &alert).await;
                }
            }
            tokio::time::sleep(Duration::from_secs(10)).await;
        }
    });
    tasks.push(process_task);

    // 2. Module: Network Analyzer (Prompt 9)
    let hostname_clone = hostname.clone();
    let agent_id_clone = agent_id.clone();
    let client_clone = client.clone();
    let network_task = tokio::spawn(async move {
        modules::network_analyzer::monitor_network(client_clone, agent_id_clone, hostname_clone).await;
    });
    tasks.push(network_task);

    println!("\nTodos os módulos Rust estão em execução em paralelo (Tasks Tokio).");

    // Wait for all tasks (infinite loops)
    for task in tasks {
        let _ = task.await;
    }

    Ok(())
}
