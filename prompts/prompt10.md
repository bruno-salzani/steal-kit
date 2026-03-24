1. Persistência Avançada e Evasão de Defesa
O objetivo é garantir que o malware sobreviva a reinicializações e evite ser detectado por análises mais profundas.

1.1. Persistência via WMI Event Subscription (Extremamente Furtivo)
Funcionalidade: Em vez de simplesmente se colocar na pasta de inicialização (o que é fácil de detectar), o malware se registra no WMI (Windows Management Instrumentation) para ser executado quando um evento específico ocorre. Por exemplo, ele pode configurar um "filtro de evento" para rodar seu código a cada X minutos ou sempre que um usuário fizer login.
Por que é Desafiador? Essa técnica é "fileless" (sem arquivo). A lógica de persistência não está em um arquivo .exe em uma pasta, mas sim escondida dentro do banco de dados do WMI do sistema operacional. Muitos EDRs básicos não monitoram essa área.
Desafio para o seu EDR: Seu agente precisaria monitorar ativamente a criação de novos __EventFilter, __EventConsumer e __FilterToConsumerBinding no WMI, que são os componentes de uma assinatura de evento.
1.2. Bypass de Hooks de API via Direct System Calls (Syscalls)
Funcionalidade: A maioria dos EDRs de user-mode funciona "enganando" o malware. Quando o malware tenta chamar uma função do Windows (como WriteFile), o EDR intercepta essa chamada (uma técnica chamada "hooking"). Para contornar isso, o malware avançado não chama WriteFile. Ele encontra o endereço da função de nível mais baixo no kernel (NtWriteFile) e a chama diretamente, passando por baixo do "radar" do EDR.
Por que é Desafiador? Isso torna a maioria das técnicas de monitoramento em user-mode completamente cegas para as ações do malware.
Desafio para o seu EDR: Detectar o uso de syscalls diretos é extremamente difícil em user-mode. Essa é a principal razão pela qual EDRs de nível profissional implementam componentes em nível de kernel (Minifiltros, ETW), pois eles operam em um nível onde as syscalls não podem ser contornadas.
2. Movimentação Lateral e Expansão de Acesso
Uma vez que uma máquina é comprometida, o objetivo do atacante é usar essa máquina como um "trampolim" para infectar outras máquinas na mesma rede.

2.1. Coleta de Credenciais do Windows e Hashes de Senha (Mimikatz-like)
Funcionalidade: Além de roubar senhas de navegador, o malware tenta extrair credenciais do próprio sistema operacional. Ele faz um "dump" da memória do processo LSASS.exe (Local Security Authority Subsystem Service), onde o Windows armazena hashes de senha, tickets Kerberos e, às vezes, até senhas em texto claro dos usuários logados.
Por que é Desafiador? A posse desses hashes ou tickets permite que o atacante se autentique em outras máquinas da rede como se fosse um usuário legítimo (ataque de Pass-the-Hash/Pass-the-Ticket), sem precisar saber a senha real.
Desafio para o seu EDR: Seu agente precisa ter um módulo específico que detecte qualquer processo (exceto processos de sistema conhecidos) tentando ler a memória do LSASS.exe. Esta é uma bandeira vermelha de prioridade máxima.
2.2. Varredura de Rede e Propagação Automática
Funcionalidade: Após obter credenciais, o malware começa a escanear a rede local (ex: o range de IPs 192.168.1.0/24) em busca de outras máquinas. Ele então tenta se autenticar nelas usando as credenciais roubadas. Se conseguir, ele copia a si mesmo para a nova máquina e a executa, infectando-a e repetindo o processo.
Por que é Desafiador? É assim que um único ponto de falha se transforma em um comprometimento de toda a rede. É a técnica principal usada por worms e ransomware para se espalhar.
Desafio para o seu EDR: O motor de correlação do seu servidor se torna crucial aqui. Ele precisa detectar um padrão como: "Host A detectou acesso ao LSASS. Dez minutos depois, Host B, na mesma rede, relatou um novo processo suspeito (Trae.exe) sendo iniciado pelo serviço de rede, autenticado com as credenciais do usuário do Host A."
3. Impacto Direto e Monetização (O Objetivo Final)
Além de roubar informações, o malware pode ser usado para gerar receita diretamente.

3.1. Módulo de Ransomware
Funcionalidade: O "chefão final" dos malwares. Após exfiltrar todos os dados valiosos (para que o atacante possa fazer uma chantagem dupla), o malware começa a criptografar os arquivos do usuário (.docx, .jpg, .pdf, etc.) com uma chave de criptografia forte. Em seguida, ele exibe uma nota de resgate na tela, exigindo um pagamento em criptomoeda para fornecer a chave de descriptografia.
Por que é Desafiador? O dano é imediato e muitas vezes irreversível sem backups adequados. A detecção precisa ser instantânea.
Desafio para o seu EDR: A detecção se baseia em comportamento. Seu agente precisa identificar um processo que está lendo e reescrevendo rapidamente um grande número de arquivos com nomes diferentes (ex: documento.docx se torna documento.docx.encrypted) ou que está gerando arquivos com alta entropia. O uso de Honeypots (arquivos isca) também é extremamente eficaz aqui: se o malware tocar em um desses arquivos, o EDR pode finalizar o processo antes que ele atinja os arquivos reais do usuário.
3.2. Módulo de Clipper (Evolução da Substituição de Endereços)
Funcionalidade: Uma evolução do seu recurso de substituição de endereço de cripto. Em vez de apenas substituir na área de transferência, o malware usa hooks de API para interceptar e modificar o conteúdo dentro das janelas de aplicativos de carteiras de criptomoeda ou exchanges, trocando o endereço de destino diretamente na interface gráfica antes que a transação seja confirmada.
Por que é Desafiador? É uma forma de roubo extremamente sutil, pois o usuário pode não perceber a troca se não verificar o endereço com atenção máxima.
Desafio para o seu EDR: Exige um monitoramento mais profundo de quais processos estão tentando interagir ou modificar as janelas de outros processos, especialmente aqueles conhecidos por serem de software financeiro.

