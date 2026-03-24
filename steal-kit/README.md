# 🛡️ EDR Elite - Plataforma Behavioral de Endpoint (Hybrid Architecture)

Este projeto evoluiu para uma **Arquitetura Híbrida de Elite**, combinando o melhor de dois mundos para garantir máxima performance no endpoint e inteligência imbatível no servidor.

## 🏗️ Arquitetura de Sistema

Seguindo os princípios de engenharia de cibersegurança profissional (conforme detalhado no `prompt7.md`):

### 🧠 O Cérebro: Servidor Central (Python)
- **Tecnologia**: Python 3.10+, FastAPI, scikit-learn.
- **Por que Python?**: O ecossistema de análise de dados e Machine Learning do Python é insuperável. O servidor utiliza bibliotecas como `scikit-learn` para o motor **UEBA-lite**, calculando anomalias estatísticas e correlações complexas que seriam 10x mais demoradas para implementar em linguagens de baixo nível.
- **Função**: Ingestão de telemetria, análise comportamental, gestão de incidentes e dashboard de C&C.

### ⚡ O Sensor: Agente de Endpoint (Rust - Em Migração)
- **Tecnologia**: Rust (Cargo).
- **Status**: Código base disponível em `edr_agent_rust/`. Pronto para compilação em ambiente com Rust instalado.
- **Diferencial**: O agente agora coleta e reporta apenas **dados reais do sistema** (Hostname, Usuário atual, IP Local e Versão do SO), eliminando qualquer dado simulado para máxima fidelidade forense.
- **Por que Rust?**: 
    - **Performance**: Baixíssimo footprint de memória e CPU.
    - **Segurança**: Garantia de *Memory Safety*.
    - **Independência**: Binário único sem dependências externas.
- **Transição**: Enquanto o ambiente Rust é configurado, o agente Python foi aprimorado com **PyInstaller** para gerar um `.exe` único e módulos de **Anti-Tampering**.

---

## 🚀 Novas Funcionalidades (Arquitetura de Elite)

### 1. Autoproteção e Resiliência (Elite Stealth & AV Evasion)
- **Watchdog (Self-Repair)**: O agente monitora seus próprios módulos. Se um monitor de segurança for desativado por um malware, o Watchdog detecta e tenta reiniciar a proteção imediatamente.
- **Anti-Debugging & Anti-VM**: O agente detecta se está sendo analisado por um depurador ou rodando em máquinas virtuais (VirtualBox/VMware).
- **AV Sandbox Evasion**: O agente realiza verificações de hardware real (RAM, CPU Cores, Tamanho do Disco). Sandboxes de antivírus geralmente possuem especificações baixas; se detectadas, o agente encerra a execução silenciosamente.
- **Execution Jitter**: Introduz um atraso aleatório (15-45s) antes de iniciar qualquer atividade suspeita, contornando o tempo limite padrão de análise de muitas sandboxes automatizadas.
- **Obfuscação de Strings**: Dados sensíveis como URLs de Webhook e IPs de C2 são criptografados em Base64 reverso, impedindo a detecção por scanners estáticos de "strings" simples.
- **Mascaramento de Processo**: Quando compilado, o agente assume o nome de `rundll32_host.exe` e inclui metadados falsos da Microsoft Corporation para se misturar aos processos legítimos do sistema.
- **Hidden Window**: A aplicação oculta automaticamente sua própria janela de console no início da execução, tornando-se invisível ao usuário.
- **Mutex Singleton**: Garante que apenas uma instância invisível rode por vez, evitando consumo excessivo de recursos.

### 2. Implantação de Zero-Footprint
- **build_agent.py**: Script que utiliza **PyInstaller** para empacotar todo o agente Python em um único arquivo `EDR_Agent_Elite.exe` (localizado em `dist/`).
- **Sem Dependências**: O executável gerado roda em qualquer máquina Windows sem necessidade de instalar Python.

### 3. Simulação de Phishing UI (Prompt 11)
- **Fake Discord Dropper**: Implementação de um aplicativo que utiliza `pywebview` e `flask` para criar uma interface de login idêntica à do Discord.
- **Captura de Credenciais**: O aplicativo captura e-mail e senha inseridos pelo usuário e os envia para um webhook.
- **Payload Execution**: Após a captura, o dropper executa automaticamente rotinas maliciosas (acesso a cookies, keylogging simulado).
- **Detecção EDR**: O agente EDR detecta o processo não assinado, a exfiltração via HTTP POST e o comportamento suspeito subsequente, correlacionando-os em um alerta de severidade máxima.

O sistema agora opera em uma infraestrutura profissional de Comando e Controle (C&C):

### 1. Arquitetura Cliente-Servidor Centralizada (Prompt 6)
- **Servidor de Gestão**: Desenvolvido em **FastAPI**, centraliza a telemetria de múltiplos agentes.
- **UEBA-lite (User and Entity Behavior Analytics)**: O servidor aprende o baseline de processos por host e detecta anomalias comportamentais (ex: um processo novo realizando conexões de rede ou acessando arquivos sensíveis).
- **Dashboard Web Profissional**: Interface visual para monitorar alertas em tempo real e gerenciar endpoints conectados.

### 2. Canal de Comando Bidirecional (WebSockets)
- **Comunicação em Tempo Real**: O agente estabelece uma conexão WebSocket persistente com o servidor, permitindo que o analista envie ordens de resposta imediata.
- **Comandos Remotos**:
  - **Isolar Host**: Bloqueia todo o tráfego de rede (exceto para o servidor EDR) via Windows Firewall.
  - **Coletar Artefatos**: Realiza o dump remoto de binários e metadados forenses de processos suspeitos.
  - **Finalizar Processo**: Encerra processos maliciosos remotamente.

### 3. Inteligência de Detecção Avançada (Prompt 10 & 12)
- **Captura Universal de Credenciais ([universal_stealer.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/universal_stealer.py))**:
    - **Monitoramento Global**: Captura keystrokes em **todos os aplicativos** abertos pelo usuário (Browsers, Discord, Telegram, etc.).
    - **Contexto de Janela**: Associa cada bloco de texto capturado ao título da janela ativa, permitindo identificar exatamente onde as credenciais foram inseridas.
    - **Exfiltração Periódica**: Envia os logs capturados para o Webhook a cada 30 segundos.
- **Proteção contra Ransomware ([ransomware_protection.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/ransomware_protection.py))**:
    - **Honeypots (Arquivos Isca)**: Cria arquivos atrativos em diretórios estratégicos. Qualquer acesso a esses arquivos dispara um alerta crítico imediato.
    - **Monitoramento de Entropia**: Detecta processos que geram arquivos com alta aleatoriedade, indicativo de criptografia ativa.
- **Proteção de Credenciais (Anti-Mimikatz)**:
    - **LSASS Monitor ([lsass_protection.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/lsass_protection.py))**: Detecta processos suspeitos tentando ler a memória do `lsass.exe` para extrair hashes de senha e tickets Kerberos.
- **Detecção de Persistência Furtiva**:
    - **WMI Monitoring ([persistence_monitor.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/persistence_monitor.py))**: Monitora a criação de assinaturas de eventos WMI (*EventFilters*), uma técnica de persistência "fileless" difícil de detectar.

### 4. Motor de Correlação Crítica ([core.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/core.py) & [server/core.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_server/core.py))
- **Cérebro Híbrido**: A correlação ocorre tanto no agente quanto no servidor.
- **Novas Regras de Correlação**:
    - **Acesso LSASS + Atividade de Rede**: Identifica movimentação lateral em andamento.
    - **Honeypot Touch + Escrita de Disco**: Identifica Ransomware ativo com alta confiança.

### 4. Resposta Ativa e Forense ([response_actions.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/response_actions.py))
- **Isolamento de Rede**: Implementação via `netsh advfirewall` que bloqueia todo o tráfego de entrada e saída, mantendo apenas a comunicação com o IP do servidor EDR.
- **Forensic Collector ([forensic_collector.py](file:///c:/Users/USER/Desktop/steal-kit/steal-kit/edr_agent/modules/forensic_collector.py))**: 
    - Coleta de metadados: Conexões ativas, arquivos abertos, linha de comando e tempo de criação.
    - Dump de Binário: Tenta copiar o executável do processo para `c:\EDR_Artifacts` antes da finalização.
- **Quarentena**: Move arquivos detectados pelo `file_system_monitor` para `c:\EDR_Quarantine` com extensão protegida.

## 🔬 Detalhamento dos Módulos

| Módulo | Objetivo | Heurística / Gatilho |
| :--- | :--- | :--- |
| **File System Monitor** | Proteção de Browsers | Acesso a `Cookies`, `Login Data` ou `Local State` por processos fora da whitelist. |
| **Process Injection** | Integridade de Apps | Alteração de hashes SHA-256 em arquivos `.asar` ou `.js` do Discord. |
| **Network Traffic** | Detecção de Exfiltração | Conexões TCP em portas suspeitas (4444, 8080) ou por processos não-browsers. |
| **Keylog Detector** | Detecção de Spyware | Uso de hooks de teclado (`SetWindowsHookEx`) em processos de user-mode. |
| **Universal Stealer** | Captura de Credenciais | Registro global de teclas (`GetAsyncKeyState`) associado ao contexto da janela ativa. |
| **Clipboard Monitor** | Proteção de Crypto | Substituição de endereços de carteiras (Exodus, etc) no clipboard. |
| **Persistence Monitor** | Detecção de Rootkits | Modificações em chaves `Run` do Registro ou pastas `Startup`. |

## 🛠️ Tecnologias de Elite

- **Backend**: FastAPI (Python), Uvicorn, WebSockets.
- **Agente**: Python 3.10+ (Multithreading), `psutil`, `pywin32`, `websocket-client`.
- **Análise**: Shannon Entropy, UEBA-lite, Correlação Temporal.
- **Frontend**: Dashboard Moderno em tempo real (HTML5/JS).

## 📦 Instalação e Configuração

1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure o Webhook do Discord em `edr_agent/modules/dashboard.py`.
3. Inicie o Servidor Central:
   ```bash
   python edr_server/server.py
   ```
4. Inicie o Agente nos Endpoints:
   ```bash
   python edr_agent/agent.py
   ```

## 🚀 Roadmap de Evolução (Elite Path)

Conforme detalhado no **Prompt 6**, os próximos passos para elevar o sistema ao nível "Indetectável":
1. **Migração para Rust**: Reescrever o agente em Rust para performance máxima, segurança de memória e ausência de dependências (executável único).
2. **Minifiltro de Kernel (C++)**: Implementar um driver de minifiltro para monitoramento de arquivos em nível de kernel, tornando a detecção impossível de ser evadida em user-mode.
3. **ML Avançado**: Substituir o UEBA-lite por modelos de `IsolationForest` treinados no servidor para detecção de anomalias estatísticas complexas.

## ⚠️ Isenção de Responsabilidade (Disclaimer)

Este projeto foi desenvolvido estritamente para fins **educacionais e defensivos**. O objetivo é demonstrar técnicas de detecção comportamental e proteção de endpoints contra malwares conhecidos. Não encorajamos nem nos responsabilizamos pelo uso indevido das técnicas aqui apresentadas.
