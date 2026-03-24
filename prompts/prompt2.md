Prompt de Projeto: Desenvolvimento de um Agente EDR Comportamental para Detecção de InfoStealers
Objetivo: Projetar e desenvolver um protótipo de um agente de Detecção e Resposta de Endpoint (EDR) especializado em identificar e mitigar information stealers (como o BlackCap) em tempo real, focando em análise comportamental em vez de assinaturas de arquivo.

Contexto: InfoStealers modernos utilizam técnicas avançadas para evitar a detecção por antivírus tradicionais. Eles ofuscam seu código, utilizam compiladores que geram executáveis com baixa taxa de detecção e injetam-se em processos legítimos. Uma abordagem de nível sênior se concentra em detectar as ações maliciosas, não apenas o arquivo em si.

Requisitos e Módulos do Projeto:

Módulo de Monitoramento de Processos e Sistema de Arquivos:
Desenvolva um serviço de baixo nível (rodando em background) que monitore o acesso a diretórios sensíveis de navegadores baseados em Chromium (Chrome, Edge, Brave), Firefox, e outros.
Gatilho de Alerta: Gere um alerta de alta prioridade quando um processo não autorizado (que não seja o próprio navegador) tentar ler arquivos como Login Data, Cookies, Web Data, e Local State.
Implemente a lógica para criar um "baseline" de processos confiáveis para reduzir falsos positivos.
Módulo de Detecção de Injeção de Processos:
Monitore a integridade dos diretórios de aplicativos de comunicação como Discord, Telegram, etc.
Gatilho de Alerta: Detecte a modificação inesperada de arquivos app.asar ou index.js do Discord, que é uma técnica comum para injeção de código malicioso para roubar tokens, senhas e informações de cartão de crédito no login.
Crie um sistema de verificação de hash para os arquivos principais da aplicação, comparando-os com hashes conhecidos e seguros.
Módulo de Análise de Tráfego de Rede (Egress):
Intercepte ou monitore o tráfego de saída (egress traffic), especialmente para domínios conhecidos de plataformas de comunicação usadas como C&C (Command and Control), como discord.com/api/webhooks/....
Gatilho de Alerta: Identifique padrões de exfiltração de dados: payloads de JSON grandes e codificados (ex: base64) sendo enviados via POST para um webhook, especialmente por processos que não deveriam estar fazendo isso.
Desenvolva um analisador de payload para procurar por palavras-chave indicativas de roubo de dados ("passwords", "cookies", "token", etc.) dentro do tráfego não criptografado ou em um ambiente de teste onde a descriptografia é possível.
Módulo Anti-Análise e Anti-Debug:
Implemente heurísticas para detectar técnicas de evasão que o próprio malware usa.
Gatilho de Alerta: Monitore chamadas de API do sistema que verificam a presença de máquinas virtuais (VMware, VirtualBox), sandboxes ou ferramentas de depuração (ex: tasklist, Process Hacker). O alerta é gerado quando um programa recém-executado tenta realizar essas verificações.
Dashboard de Resposta a Incidentes:
Crie uma interface simples (pode ser web ou CLI) que exiba os alertas gerados em tempo real.
Para cada alerta, forneça um relatório detalhado:
Nome e PID do processo suspeito.
Ação maliciosa detectada (ex: "Tentativa de leitura do banco de dados de senhas do Chrome").
Caminho completo do arquivo executável.
Ações de resposta automática sugeridas ou executadas (ex: "Processo finalizado", "Arquivo colocado em quarentena", "Regra de firewall de saída criada para bloquear o IP de destino").
Desafios de Nível Sênior:

Performance: O agente deve ter um impacto mínimo nos recursos do sistema (CPU e memória) para ser viável em um ambiente real.
Stealth: O próprio agente deve ser robusto contra tentativas de desativação por parte do malware.
Redução de Falsos Positivos: A lógica de detecção deve ser sofisticada o suficiente para distinguir entre um comportamento malicioso real e uma ação legítima de, por exemplo, um software de backup.
Arquitetura: Projetar uma arquitetura modular e extensível, permitindo adicionar novos vetores de detecção facilmente.