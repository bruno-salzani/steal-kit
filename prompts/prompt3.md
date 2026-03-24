
# Plano de Desenvolvimento do Agente EDR

## Arquitetura

O agente EDR será desenvolvido em Python e terá uma arquitetura modular, composta pelos seguintes componentes:

*   **Coletor de Eventos:** Um serviço de baixo nível que monitora continuamente o sistema em busca de atividades suspeitas.
*   **Mecanismo de Análise:** Um conjunto de módulos que analisam os eventos coletados e geram alertas.
*   **Dashboard de Resposta a Incidentes:** Uma interface de linha de comando (CLI) que exibe os alertas e permite que o usuário tome ações de resposta.

## Módulos de Análise

### 1. Monitoramento de Processos e Sistema de Arquivos

*   **Objetivo:** Detectar tentativas de acesso não autorizado a arquivos e diretórios sensíveis.
*   **Alvos:**
    *   **Navegadores (Chromium/Firefox):** `Login Data`, `Cookies`, `Web Data`, `Local State`.
    *   **Aplicações:** Steam, Minecraft, Metamask, Exodus, Roblox, NationGlory.
*   **Lógica de Detecção:**
    *   Monitorar o acesso a esses arquivos e diretórios.
    *   Gerar um alerta quando um processo não autorizado (que não seja o próprio aplicativo) tentar ler ou modificar esses arquivos.
    *   Manter uma lista de processos confiáveis para reduzir falsos positivos.

### 2. Detecção de Injeção de Processos

*   **Objetivo:** Detectar a modificação de arquivos de aplicativos de comunicação para injetar código malicioso.
*   **Alvos:** Discord, Telegram, etc.
*   **Lógica de Detecção:**
    *   Monitorar a integridade dos arquivos `app.asar` e `index.js` do Discord.
    *   Calcular e armazenar os hashes desses arquivos.
    *   Gerar um alerta se os hashes forem modificados.

### 3. Análise de Tráfego de Rede (Egress)

*   **Objetivo:** Detectar a exfiltração de dados para servidores de Comando e Controle (C&C).
*   **Alvos:** Webhooks do Discord (`discord.com/api/webhooks/...`).
*   **Lógica de Detecção:**
    *   Monitorar o tráfego de saída para URLs de webhooks do Discord.
    *   Analisar o tamanho e o conteúdo dos payloads enviados para essas URLs.
    *   Gerar um alerta se um payload grande e codificado (ex: base64) for enviado para um webhook por um processo suspeito.

### 4. Detecção de Técnicas Anti-Análise

*   **Objetivo:** Detectar técnicas de evasão usadas pelo malware para evitar a detecção.
*   **Alvos:** Chamadas de API do sistema para detectar máquinas virtuais, sandboxes e ferramentas de depuração.
*   **Lógica de Detecção:**
    *   Monitorar chamadas de API do sistema que verificam a presença de VMware, VirtualBox, etc.
    *   Gerar um alerta quando um processo recém-executado tentar realizar essas verificações.

## Dashboard de Resposta a Incidentes (CLI)

*   **Objetivo:** Fornecer uma interface para visualizar alertas e tomar ações de resposta.
*   **Funcionalidades:**
    *   Exibir alertas em tempo real.
    *   Fornecer um relatório detalhado para cada alerta:
        *   Nome e PID do processo suspeito.
        *   Ação maliciosa detectada.
        *   Caminho completo do arquivo executável.
    *   Sugerir ou executar ações de resposta automática:
        *   Finalizar o processo suspeito.
        *   Colocar o arquivo em quarentena.
        *   Criar uma regra de firewall para bloquear o tráfego de rede.

## Cronograma de Desenvolvimento

1.  **Análise do `token-grabber`:** Concluída.
2.  **Projeto da arquitetura do EDR:** Concluída.
3.  **Implementação do Coletor de Eventos.**
4.  **Implementação do Módulo de Monitoramento de Processos e Sistema de Arquivos.**
5.  **Implementação do Módulo de Detecção de Injeção de Processos.**
6.  **Implementação do Módulo de Análise de Tráfego de Rede (Egress).**
7.  **Implementação do Módulo de Detecção de Técnicas Anti-Análise.**
8.  **Implementação do Dashboard de Resposta a Incidentes (CLI).**
9.  **Testes e refinamento.**
