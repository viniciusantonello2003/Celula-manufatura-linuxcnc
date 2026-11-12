# SEÇÃO 4: DESENVOLVIMENTO E EXPLORAÇÃO PRELIMINAR

## 4.1. Exploração de Soluções e Construção de Modelos/Protótipos Iniciais

* **Processo de Fabricação/Montagem Preliminar:**  
  O comissionamento preliminar concentrou-se no torno CNC Denford Mirac PC e na sua infraestrutura eletromecânica herdada de ciclos anteriores de desenvolvimento. Inicialmente, foi restabelecida a integração física e elétrica entre a máquina e o computador de controle dedicado operando o LinuxCNC, permitindo o diagnóstico do estado dos componentes já instalados no painel elétrico e na câmara de usinagem.  
  Posteriormente, foram executadas intervenções físicas de diagnóstico e manutenção no hardware de controle:
  * *Recuperação do Sistema Computacional:* Identificou-se a inoperância do computador industrial alojado no gabinete devido a uma avaria na fonte de alimentação, a qual foi prontamente substituída. Na sequência, corrigiu-se uma perda intermitente de sinal de vídeo causada por mau contato no cabeamento, restabelecendo a operação visual do sistema.
  * *Inspeção Mecânica da Placa de Fixação:* Na análise física dos elementos de fixação da peça, constatou-se que as castanhas do torno apresentavam desalinhamento de passo, sendo programada a sua desmontagem, limpeza e remontagem ordenada para assegurar a concentricidade do eixo-árvore.
  * *Infraestrutura de Comunicação Remota Assistida:* Foi estabelecido um canal de comunicação em rede local através do protocolo seguro SSH (*Secure Shell*, porta 22) entre a estação de desenvolvimento do operador e o computador embarcado do torno, viabilizando o gerenciamento remoto da máquina sem a necessidade de operação física direta no teclado do gabinete. Essa etapa de configuração de rede, parametrização de permissões e resolução de dependências no terminal Linux foi conduzida com o auxílio interativo do agente inteligente Antigravity, que guiou o operador na execução e validação dos comandos operacionais diretamente no host Debian.

* **Desafios Iniciais de Construção:**  
  * *Auditoria de Componentes Legados:* O primeiro desafio consistiu em auditar as condições herdadas da máquina, visto que nem todos os dispositivos mapeados em software possuíam correspondência física ativa. Constatou-se, por exemplo, que a função de iluminação interna da cabine de usinagem constava na interface, porém sem o elemento emissor de luz (lâmpada/luminária) ou chicote associado devidamente conectado no interior da máquina.
  * *Acionamento Inadvertido do Spindle na Inicialização (Risco Crítico de Segurança):* Ao ligar a chave seccionadora geral e iniciar o computador, observou-se que o motor do eixo-árvore (*spindle*) entrava em rotação descontrolada durante o processo de *boot* do sistema operacional, cessando o movimento somente após o carregamento completo do ambiente Linux. Esse comportamento evidencia uma flutuação de nível lógico (*floating state*) nos pinos de controle da placa de interface/inversor antes da inicialização do daemon do LinuxCNC, representando uma condição crítica de segurança que exige intervenção por intertravamento em hardware.
  * *Degradação de Componentes Legados:* A ocorrência simultânea de falhas na fonte de alimentação e no cabo de vídeo evidenciou a vulnerabilidade do hardware legado a desgastes por tempo de uso.
  * *Falha Mecânica e Elétrica no Fim de Curso do Eixo X:* Durante as rotinas de movimentação, o sistema passou a acusar de forma persistente e indevida o acionamento do limite de curso no eixo X. Na tentativa de diagnosticar a falha na máquina, ocorreu a quebra física acidental do sensor do eixo X. O componente danificado foi prontamente substituído por um novo sensor; no entanto, o comportamento anômalo permaneceu ativo em software, indicando que a causa raiz não se limita à integridade física da peça.
  * *Gerenciamento de Sessão Gráfica Remota via SSH:* Ao disparar a interface visual da máquina a partir de um terminal remoto, surgiu a necessidade de contornar as restrições de permissão do servidor gráfico Xorg, exigindo a amarração explícita do ambiente à tela física (`DISPLAY=:0`) e a sincronização do cookie de autorização (`~/.Xauthority`).

---

## 4.2. Configurações e Programação Exploratória

* **Configuração de Ambiente de Desenvolvimento:**  
  * *Carregamento da Base de Software e PyVCP:* Foi carregado o ambiente do LinuxCNC a partir dos arquivos de parametrização herdados (`.ini` e `.hal`), incluindo a inicialização do painel virtual customizado desenvolvido em PyVCP (*Python Virtual Control Panel*). Este painel fornece uma interface gráfica dedicada para monitoramento de estados e controle manual de periféricos auxiliares do torno.
  * *Parametrização do Sistema Operacional e Rede:* Para permitir a atualização de pacotes e o acesso à rede externa, corrigiram-se as configurações de data e hora do sistema operacional via terminal Linux (NTP/terminal), e reconfigurou-se a interface de rede do computador host (atribuição de novo endereço IP e rota).
  * *Readequação da Sub-rede do CLP:* A alteração de endereço IP do computador host provocou a interrupção imediata na comunicação com o CLP da máquina (que operava sob endereço IP estático na faixa anterior). Para restabelecer o enlace, foi necessário reconfigurar o IP do próprio CLP, harmonizando ambos os dispositivos na mesma sub-rede local.
  * *Integração do Agente Autônomo ao Ambiente Operacional:* Foi estruturado o ambiente de cooperação técnica por meio da integração do agente de IA Antigravity ao ecossistema do torno. A ferramenta atuou de maneira híbrida, tanto recomendando instruções de linha de comando para o operador quanto executando inspeções automatizadas de arquivos, mapeamento de diretórios e validação de parâmetros de tempo real no Debian Linux.

* **Testes de Programação de Prova de Conceito:**  
  * *Testes Operacionais e Barramento de Sinais:* Realizou-se o teste da camada de comunicação e troca de sinais entre o LinuxCNC (através do HAL — *Hardware Abstraction Layer*) e a lógica de controle implementada no CLP da máquina. Foram executados testes manuais e comandos diretos em modo MDI (*Manual Data Input*), comprovando a capacidade de envio e recebimento de instruções básicas em código G e o processamento adequado das instruções de intertravamento.
  * *Validação do Painel PyVCP:* Foram validados os botões da interface gráfica PyVCP para abertura/fechamento de porta, acionamento das castanhas e giro da torre de ferramentas.
  * *Diagnóstico de Conectividade:* Foram utilizados testes de eco (*ping*) e scripts de verificação de sockets de rede para certificar a estabilidade da troca de mensagens entre o PC e o CLP após a unificação da faixa de IP.
  * *Dispacho e Orquestração de Comandos por Inteligência Artificial:* Conduziu-se uma prova de conceito para avaliar a capacidade do agente em localizar a configuração oficial do torno e disparar sua inicialização gráfica sem intervenção manual no console local. O agente interpretou as variáveis de ambiente necessárias, contornou peculiaridades de codificação de caracteres (acentuação no caminho `"Área de trabalho"`) e realizou com êxito a chamada do LinuxCNC AXIS exibida no monitor físico da máquina.

---

## 4.3. Planejamento de Testes e Validações Futuras (com foco no anteprojeto)

* **Estratégia de Testes Preliminares:**  
  Com base nos requisitos identificados e nas anomalias observadas, foram estruturados os seguintes planos de teste para as fases subsequentes:
  * *Diagnóstico Elétrico e Lógico do Limite do Eixo X:* Planeja-se investigar a continuidade do chicote elétrico com multímetro (para descartar curto-circuito ou rompimento de cabo) e auditar a lógica booleana do sinal no arquivo de configuração (`Denford_Mirac_PC.hal`), verificando se o pino de entrada associado ao eixo X está configurado com a polaridade correta (normalmente aberto versus normalmente fechado, ou ausência de resistor de *pull-up/pull-down*).
  * *Projeto e Teste de Intertravamento Físico de Emergência:* Desenvolver e testar um circuito de proteção por relé ou circuito de *watchdog* que mantenha a linha de habilitação (*enable*) do inversor de frequência em nível baixo de forma forçada até que o LinuxCNC sinalize operação segura, impedindo o giro do *spindle* no *boot*.
  * *Mapeamento e Correção da Iluminação:* Investigar a saída digital do CLP associada ao comando inoperante de iluminação para avaliar a instalação de uma luminária LED integrada à cabine.
  * *Validação Dimensional e Batimento das Castanhas:* Após a remontagem ordenada das castanhas, planeja-se medir a concentricidade e o desvio radial (*runout*) com um relógio comparador centesimal acoplado a uma barra retificada de calibração.
  * *Ensaios de Latência e Integridade de Rede:* Monitorar se o tráfego compartilhado na interface de rede introduz atrasos (*jitter*) na resposta aos comandos da interface PyVCP.
  * *Planejamento de Atualização do Sistema Operacional (Debian Linux):* Está previsto o planejamento e ensaio de migração da distribuição Debian para uma versão mais recente e com suporte ativo (como o Debian 12 *Bookworm*), acompanhada de um kernel de tempo real atualizado (*PREEMPT_RT*). Esse procedimento exige a criação prévia de uma imagem de backup do disco atual e a validação de compatibilidade da versão do LinuxCNC com a nova base de bibliotecas (incluindo a transição do ecossistema legado em Python 2.7 para Python 3).
  * *Protocolos de Segurança para Operação Assistida por IA:* Implementar rotinas de intertravamento lógico que exijam confirmação presencial obrigatória (*human-in-the-loop*) antes que rotinas disparadas via IA possam energizar acionamentos ou movimentar eixos mecânicos.

---

## 4.4. Execução de Testes de Prova de Conceito e Resultados Preliminares

* **Resultados de Testes de Componentes Isolados:**  
  * *Sensores de Fim de Curso e Referenciamento (Home):* Enquanto os sensores do eixo longitudinal (Z) mantiveram funcionamento regular, o eixo transversal (X) apresentou uma anomalia persistente, permanecendo com o sinal de limite ativado continuamente na interface. Mesmo após a substituição física do sensor do eixo X (que havia sido quebrado durante os ensaios de diagnóstico), a interface e o HAL mantiveram a leitura de acionamento constante, caracterizando uma falha pendente de depuração elétrica e lógica.
  * *Atuadores Auxiliares e Periféricos:* Foram acionados e aprovados individualmente os mecanismos auxiliares pneumáticos/eletromecânicos através dos botões da interface: abertura e fechamento da porta de proteção, abertura e fechamento das castanhas da placa de fixação, e a rotina de giro e indexação da torre de ferramentas.
  * *Iluminação Interna:* O comando no painel virtual não produziu resposta física, indicando a ausência ou desconexão da lâmpada interna.
  * *Fonte de Alimentação e Sinal de Vídeo:* Testados em bancada após substituição, mantendo tensões estáveis e exibição gráfica contínua.
  * *Canal SSH:* Testado com sucesso, permitindo tráfego bidirecional estável de comandos e respostas de terminal entre o computador pessoal do operador e o host da máquina.

* **Resultados de Testes de Ideias de Solução:**  
  * *Recuperação de Comunicação com o CLP:* A hipótese de divergência de sub-redes foi confirmada; a reprogramação do IP do CLP restaurou instantaneamente 100% da telemetria e controle da interface PyVCP.
  * *Auditoria Reversa e Depuração de Arquivos HAL:* O uso assistido do agente Antigravity na auditoria dos diretórios permitiu identificar inconsistências críticas na base herdada. Constatou-se que pastas de configurações antigas (como `/home/mirac/linuxcnc/configs/Mirac/` e `Denford_Mirac_PC`) continham referências a arquivos faltantes e pinos HAL inexistentes (`sim-hardware.X2bothsw-out`), o que impedia sua execução. A análise automatizada identificou que a versão ativa e funcional era aquela lançada pelo atalho da Área de Trabalho (`/home/mirac/Área de trabalho/Denford_Mirac_PC/Denford_Mirac_PC.ini`), eliminando o tempo que seria gasto tentando reparar configurações obsoletas.
  * *Inicialização e Sessão Gráfica Remota:* A prova de conceito de acionamento do LinuxCNC pelo agente Antigravity via SSH obteve êxito pleno. O agente estruturou a injeção do cookie de autorização do Xorg e as variáveis de ambiente, abrindo a interface gráfica AXIS diretamente no monitor do torno sem falhas de autenticação gráfica.
  * *Estruturação da Base de Conhecimento e Governança Técnica:* O processo colaborativo resultou na criação de documentação técnica persistente do projeto, compilando dados cinemáticos da máquina (`trivkins` XZ), topologia de rede, mapa de pinos HAL, histórico cronológico de lições aprendidas e diretrizes de segurança operacional.

* **Comparação com Expectativas Iniciais:**  
  * *Operacionalidade Básica:* O funcionamento imediato dos sensores de limite em Z, da torre de ferramentas e dos acionamentos das castanhas e porta atendeu positivamente à expectativa inicial.
  * *Comportamento do Spindle e Fim de Curso em X:* Divergiram criticamente do esperado, revelando falhas de segurança e integridade de sinal que exigem projetos dedicados de mitigação.
  * *Integração com IA e Eficiência no Diagnóstico:* Superou as expectativas iniciais. Inicialmente concebida como uma ferramenta consultiva, a IA atuou como co-piloto ativo de engenharia, reduzindo drasticamente o tempo necessário para rastrear configurações legadas válidas, diagnosticar falhas de rede entre PC e CLP e solucionar incompatibilidades de ambiente de terminal entre Windows e Linux.

---

## 4.5. Análise Crítica dos Estudos Preliminares e Identificação de Riscos

* **Principais Desafios Identificados:**  
  * *Segurança do Trabalho e Norma Regulamentadora (NR-12):* O giro espontâneo do motor principal na energização constitui uma não conformidade severa de segurança. A resolução desta falha mediante circuito de intertravamento físico em hardware passa a ser um dos objetivos prioritários antes de qualquer teste de corte real.
  * *Depuração de Sinais Fantasmas e Vulnerabilidade de Sensores:* A persistência da falha de limite no eixo X após a troca do hardware destaca o risco de problemas na cadeia de sinal (ruído elétrico, fiação intermediária ou inversão lógica em software). Além disso, a quebra mecânica ocorrida ressalta a importância de proteções físicas para os sensores de fim de curso.
  * *Obsolescência do Sistema Operacional e Repositórios:* A versão atual do Debian (versão 10) encontra-se descontinuada, o que acarreta riscos de segurança, encerramento de repositórios oficiais e dependência de pacotes legados (como Python 2.7). A migração planejada para uma distribuição atualizada com kernel de tempo real representa um desafio técnico crucial para a sustentabilidade do projeto.
  * *Segregação de Redes de Controle e Operação:* A perda de conexão com o CLP ao alterar o IP do PC alerta para a vulnerabilidade de utilizar uma única interface de rede. Recomenda-se a adoção de interfaces físicas segregadas (uma exclusiva para o CLP e outra para rede corporativa/SSH).
  * *Riscos de Execução Autônoma de Comandos via IA:* A capacidade de despacho de comandos de terminal por agentes autônomos impõe a necessidade de barreiras de segurança rigorosas (*guardrails*), garantindo que comandos com potencial de acionamento mecânico ou elétrico nunca sejam executados sem supervisão e confirmação humana no local da máquina.
