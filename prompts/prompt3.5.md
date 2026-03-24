

Simulação e Detecção em User-Mode
Como não podemos usar o Sysmon (que opera em nível de kernel), vamos fortalecer nossa detecção em nível de usuário (user-mode), que era sua sugestão inteligente.

Vamos focar em:

Monitoramento com watchdog: Usaremos a biblioteca watchdog de Python. Ela não é tão poderosa quanto o Sysmon, mas para o nosso propósito, ela pode nos dizer quando um arquivo em um diretório monitorado foi acessado ou modificado.
Identificação do Processo: O desafio do watchdog é que ele nos diz o que aconteceu (o arquivo X foi acessado), mas não quem fez (qual processo acessou). Para contornar isso, podemos usar uma técnica heurística:
Quando o watchdog detectar um acesso, nosso agente EDR irá imediatamente verificar qual processo estava em primeiro plano (GetForegroundWindow) ou quais processos que não são de navegador estão em execução e foram iniciados recentemente.
Embora não seja uma prova definitiva, a correlação temporal (o arquivo de cookies foi lido 2 segundos depois que o processo 'malware.exe' foi iniciado) é um indicador extremamente forte.
Fortalecer Outros Módulos: Agora, os outros módulos se tornam ainda mais importantes. Se não podemos ter certeza de quem acessou o arquivo, podemos ter certeza sobre:
Detecção de Keylogging: Monitorar chamadas para SetWindowsHookEx.
Análise de Rede: Procurar por conexões para webhooks do Discord ou outros padrões de C2.
Detecção de Injeção: Verificar a integridade dos arquivos do Discord.