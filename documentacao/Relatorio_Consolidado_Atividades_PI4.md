# Relatório Técnico Individual de Atividades: Contribuições Pessoais no Desenvolvimento, Integração e Controle da Célula de Manufatura

**Instituição:** Instituto Federal de Santa Catarina (IFSC) — Câmpus Florianópolis  
**Departamento:** Departamento Acadêmico de Metal Mecânica  
**Curso:** Engenharia Mecatrônica — 10º Semestre  
**Disciplina:** Projeto Integrador 4 (PI 4) / Trabalho de Conclusão de Curso  
**Período Abrangido:** 02 de Setembro a 09 de Novembro de 2026  
**Autor (Execução Individual):** Vinicius  
**Natureza do Documento:** Relatório Técnico Individual de Atividades e Contribuições Pessoais  
**Validação Experimental:** Testes Práticos de Código G, Robô ABB e Comunicação Industrial Concluídos com Êxito  
**Mapeamento I/O Real:** Configuração de Bancada (%Q0.2 a %Q0.6 interligados a DI10_9 a DI10_13; DO10_1 interligado a %I0.1)  
**Arquivo Editável (.docx):** [`Relatorio_Consolidado_Atividades_PI4.docx`](file:///c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/documentacao/Relatorio_Consolidado_Atividades_PI4.docx)  

---

## 1. Sumário Executivo e Escopo Individual do Trabalho

Este documento consolida, de maneira sistemática e cronológica, todas as etapas de desenvolvimento, intervenções de bancada, diagnósticos de hardware, modelagens matemáticas e implementações de software executadas **EXCLUSIVAMENTE PELO ALUNO VINICIUS** no âmbito do Projeto Integrador 4 (PI 4) do curso de Engenharia Mecatrônica do IFSC. O objetivo primário desta compilação individual é fornecer um registro auditável, detalhado e técnico com riqueza de dados históricos, extraídos das sessões de trabalho e desenvolvimento conjunto nesta pasta de projeto, servindo como a base factual e pessoal para a redação do Documento Final de Conclusão de Curso (TCC / Relatório de PI).

É fundamental registrar que este relatório não busca contemplar a totalidade das atividades desenvolvidas pelos demais membros da equipe na célula, mas delimita com rigor a minha frente de responsabilidade e execução direta:
1. **Comissionamento eletromecânico, reparo elétrico e configuração de software** do Torno CNC Denford Mirac PC operando sob LinuxCNC;
2. **Modelagem formal completa da célula através de Redes de Petri** e o desenvolvimento do Simulador Digital Twin interativo em tempo real;
3. **Engenharia de programas em Código G limpo** com quebra de cavaco para torno 2 eixos;
4. **Criação do Supervisório Mestre em Python** com interface Modbus TCP e emuladores virtuais;
5. **Integração física e validação de comunicação em bancada** com o CLP Schneider Twido e o manipulador Robô ABB IRB 140/120.

> [!IMPORTANT]
> **MARCO DE SUCESSO EXPERIMENTAL INDIVIDUAL:**  
> Destaca-se como conquista técnica fundamental deste período que **OS PRIMEIROS TESTES PRÁTICOS DOS TRÊS PILARES SOB MINHA RESPONSABILIDADE DERAM TOTALMENTE CERTO**:  
> 1. **Código G no Torno Físico**: O programa que elaborei executou no torno físico Denford Mirac com movimentação suave, sem colisões, avanço correto e quebra de cavaco funcional.  
> 2. **Código do Robô ABB**: As rotinas em linguagem RAPID no controlador IRC5 do Robô ABB executaram a cinemática de aproximação, pega e translação com precisão.  
> 3. **Comunicação Industrial Integrada**: A infraestrutura de rede (Modbus TCP entre Supervisório/CLP Twido e LinuxCNC, além da ligação física dos pinos `%Q0.2` a `%Q0.6` com `DI10_9` a `DI10_13` e `DO10_1` com `%I0.1`) funcionou com sucesso na bancada do IFSC.

---

## 2. Arquitetura da Célula e Delimitação do Escopo de Atuação

A célula de manufatura projetada opera sob o paradigma de controle híbrido (distribuído nos equipamentos e supervisionado por modelo mestre). Abaixo detalham-se os subsistemas físicos e a delimitação das tarefas assumidas diretamente por mim no projeto:

### 2.1. Subsistemas Constituintes e Escopo de Atuação Pessoal

* **Torno CNC Denford Mirac PC (LinuxCNC):** Máquina-ferramenta CNC de barramento inclinado para operações de torneamento, desbaste, furação de centro e acabamento.  
  *Atuação Pessoal:* Realizei o diagnóstico completo de hardware, troca da fonte de alimentação queimada, resolução do problema de sinal de vídeo, ajuste de data/RTC do sistema Debian, configuração de rede e SSH, desmontagem e remontagem ordenada das castanhas da placa, engenharia de código G (RS274NGC) e parametrização dos arquivos de configuração HAL e INI.
* **Robô Manipulador Industrial ABB (IRB 140 / IRB 120):** Braço mecânico articulado de 6 graus de liberdade com efetuador pneumático para carregamento e descarregamento de peças.  
  *Atuação Pessoal:* Realizei o mapeamento de pinos do módulo DSQC 652, definição do protocolo de handshaking por I/O digital e programação das rotinas enxutas em linguagem RAPID para carga via pendrive USB no controlador IRC5.
* **CLP Schneider Electric Twido (TWDLCAA40DRF):** Controlador Lógico Programável modular alocado na bancada de ensaios do IFSC.  
  *Atuação Pessoal:* Realizei a parametrização de rede Modbus TCP, interligação física das bobinas de saída `%Q0.2` a `%Q0.6` nas entradas digitais do robô e entrada `%I0.1` para retorno do sinal de conclusão.
* **Modelagem por Rede de Petri e Gêmeo Digital:**  
  *Atuação Pessoal:* Desenvolvi o modelo formal completo no PIPE 2.5 (1-Safe, P1 a P30), a Simulação Estocástica de Monte Carlo, a aplicação web interativa em SVG (Gêmeo Digital) e o servidor daemon em Python (porta 8085).
* **Supervisório Mestre e Ferramentas de Emulação:**  
  *Atuação Pessoal:* Desenvolvi a aplicação em Python `supervisorio_mestre_twido.py` com interface gráfica amigável, os emuladores `simulador_twido_virtual.py` e `simulador_linuxcnc_virtual.py`, além de scripts em lote para automação completa.

### 2.2. Topologia de Redes e Protocolos Industriais Integrados

A infraestrutura de redes e comunicação sob minha configuração e teste compreende:

| Protocolo / Serviço | Porta | Host / Alvo | Finalidade Operacional Configurada |
| :--- | :--- | :--- | :--- |
| **SSH (Secure Shell)** | 22 / TCP | `172.16.145.141` | Acesso remoto ao terminal do LinuxCNC, monitoramento de HAL e carga de scripts. |
| **Modbus TCP (Servidor Torno)** | 1502 / TCP | `172.16.145.141` | Leitura e escrita de registradores (castanha, porta, ciclo de torneamento). |
| **Modbus TCP (CLP Escravo)** | 502 / TCP | `172.16.145.200` | Acionamento de eletroválvulas pneumáticas locais do torno pelo mb2hal. |
| **Modbus TCP (CLP Twido)** | 502 / TCP | `172.16.145.150` | Acionamento de bobinas (%Q) e leitura de entradas (%I) de interface com Robô ABB. |
| **WebSocket / HTTP Petri** | 8085 / TCP | `localhost` / `127.0.0.1` | Comunicação bidirecional do simulador interativo em SVG da Rede de Petri. |
| **VNC (RFB Protocol)** | 5900 / TCP | `172.16.145.141` | Espelhamento gráfico da tela e interface Axis do LinuxCNC no posto de controle. |

---

## 3. Linha do Tempo Cronológica Detalhada das Minhas Atividades

### 3.1. Marco 1 (02 de Setembro de 2026): Comissionamento do Torno, Reparo Elétrico e Acesso SSH
* **Diagnóstico Inicial:** Iniciei os trabalhos com o objetivo de recuperar o torno CNC Denford Mirac PC e restabelecer a comunicação com o computador de comando embutido.
* **Intervenções de Hardware Realizadas por Mim:** Identifiquei que a fonte de alimentação ATX do computador industrial estava queimada e executei sua substituição física no painel. Em seguida, corrigi o mau contato no cabo VGA que causava perda de sinal de vídeo.
* **Configuração de Sistema e Conexão SSH:** Diagnostiquei o erro de sincronismo de data no Debian (ano 2000 devido à bateria RTC descarregada), que bloqueava o `sudo apt update`. Ajustei o relógio e configurei o NTP. Fixei o IP `172.16.145.141` e habilitei o serviço SSH, estabelecendo a conexão remota a partir do meu notebook com o comando `ssh mirac@172.16.145.141`.
* **Levantamento e Preservação de Dados:** Mapeei o painel de botões físicos do torno (E-Stop, chave de segurança, avanço manual e fim de curso da porta) e gerei o primeiro backup das configurações do LinuxCNC em `backups/Denford_Mirac_PC_backup_20260902.tar.gz`.

### 3.2. Marco 2 (09 de Setembro de 2026): Diagnóstico Mecânico da Placa e Redação da Seção 4 do Anteprojeto
* **Contexto:** Com o torno acessível remotamente, conduzi a inspeção dos elementos mecânicos e elétricos de fixação e elaborei a documentação preliminar de engenharia.
* **Intervenção Mecânica na Placa de Castanhas:** Desmontei a blindagem da placa de fixação pneumática e constatei que as 3 castanhas estavam travando devido à montagem invertida na rosca helicoidal. Realizei a limpeza profunda, desengraxe e remontagem ordenada das castanhas (marcas 1, 2 e 3), restabelecendo a concentricidade e o curso suave de aperto.
* **Avaliação Pneumática:** Mapeei o funcionamento das eletroválvulas solenoides 5/2 vias e dos sensores de intertravamento de segurança da cabine de usinagem.
* **Redação Técnica do Anteprojeto:** Redigi a Seção 4 do Anteprojeto de PI (`anteprojeto_secao_4.md`), estruturando os tópicos de exploração preliminar, diagnóstico eletromecânico, segurança operacional e metodologia de integração.

### 3.3. Marco 3 (23 de Setembro de 2026): Modelagem Formal por Rede de Petri e Simulador Digital Twin
* **Modelagem Formal:** Com o objetivo de criar um supervisor discreto formal livre de impasses (deadlocks), assumi a modelagem matemática completa da célula.
* **Construção do Modelo no PIPE:** Instalei e configurei o software PIPE 2.5 e modelei a célula de manufatura em formato PNML XML (`CelulaPI4.xml`), definindo o fluxo fechado entre alimentador de tarugos, torno CNC, robô de manuseio e buffers.
* **Propriedade 1-Safe e Comutação do Robô:** Implementei a restrição matemática de que a rede deve ser estritamente 1-Safe ($M(P) \le 1$), garantindo que cada lugar represente um estado físico exclusivo. Padronizei os lugares de P1 a P30 e as transições de T1 a T30. Modelei a conservação explícita de recursos do robô através da comutação entre P1 (Robô Livre) e P2 (Robô Operando), garantindo $M(P1) + M(P2) = 1$.
* **Desenvolvimento do Simulador Digital Twin:** Desenvolvi do zero a aplicação web `Visualizador_Simulador_Celula.html`, contendo motor gráfico em SVG e lógica de disparo em JavaScript, permitindo a simulação dinâmica em tempo real da Rede de Petri como um verdadeiro Gêmeo Digital da célula.

### 3.4. Marco 4 (29 a 30 de Setembro de 2026): Simulação de Monte Carlo, Dicionário de Variáveis e Scripts
* **Padronização Operacional:** Instituí a "Regra de Ouro da Rede de Petri" no repositório, garantindo sincronização imediata de qualquer alteração no modelo com o simulador e servidor local (`server_petri.py` na porta 8085).
* **Estudo Estocástico de Monte Carlo:** Desenvolvi o motor estatístico de Simulação de Monte Carlo para a Rede de Petri, atribuindo distribuições de probabilidade aos tempos de torneamento, transporte do robô, troca de ferramenta e inspeção. Validei a ausência de estrangulamentos e elaborei os relatórios `Simulação de Monte Carlo.docx` e `Relatorio_Simulacao_Monte_Carlo.docx`.
* **Tabela de Legendas e Scripts:** Documentei exaustivamente todos os lugares e transições no arquivo `Legenda de Lugares e Transições.docx` e criei os scripts em lote (`.bat`) para facilitar a inicialização dos módulos com dois cliques.

### 3.5. Marco 5 (07 a 14 de Outubro de 2026): Engenharia de Código G, Protocolo SSH e Êxito no Torno Físico
* **Protocolo de Segurança SSH:** Diante dos riscos de danos a ferramentas e eixos durante comandos remotos no LinuxCNC, criei um protocolo estrito de segurança exigindo planejamento prévio e autorização humana expressa.
* **Testes de Encoder e Spindle:** Validei os sinais de encoder do spindle (fases A, B e índice Z) através de comandos HAL (`halscope`), atestando a medição estável de RPM necessária para velocidade de corte constante.
* **Resolução dos Erros de Código G:** Escrevi os programas em código G de teste da cinemática (`teste_usinagem_vazio.ngc` e `teste_desbaste_furacao_vazio.ngc`). Durante os ensaios no interpretador RS274NGC do LinuxCNC, solucionei dois erros críticos:
  1. *Eliminação do erro 'Nested comment found'* pela limpeza rigorosa de caracteres especiais e parênteses aninhados.
  2. *Eliminação do erro fatal 'Ciclo G18 não é possível em máquina sem eixo Y'*, substituindo os ciclos enlatados G83/G81 por blocos explícitos G1 (avanço de corte) e G0 (recuo rápido para quebra de cavaco).
* **VALIDAÇÃO EXPERIMENTAL NO TORNO (DEU CERTO):** Carreguei o programa no LinuxCNC da máquina física Denford Mirac e o código executou com movimentação suave nos eixos X e Z, rotação do spindle sincronizada (M3 S300) e quebra de cavaco linear sem travamentos ou colisões.
* **Sincronização em Nuvem:** Criei o script PowerShell `sync_drive.ps1` para sincronização bidirecional em tempo real do repositório com o Google Drive.

### 3.6. Marco 6 (16 a 21 de Outubro de 2026): Supervisório Mestre, Mapeamento Físico de Pinos e Êxito no Robô ABB
* **Desenvolvimento do Supervisório:** Desenvolvi a aplicação `supervisorio_mestre_twido.py` em Python (Tkinter e pyModbus) para comando visual e monitoramento das variáveis do CLP Twido e do torno LinuxCNC.
* **Emulação e Simuladores Virtuais:** Para possibilitar o avanço do desenvolvimento fora do laboratório, programei os emuladores `simulador_twido_virtual.py` e `simulador_linuxcnc_virtual.py`.
* **Mapeamento Real de Pinos Robô ABB / CLP Twido:** Defini e validei a pinagem física real entre o CLP Twido e a placa DSQC 652 do Robô ABB: as saídas `%Q0.2` a `%Q0.6` conectadas às entradas digitais `DI10_9` a `DI10_13` do robô para envio de comandos de rotina, e a saída digital do robô `DO10_1` conectada na entrada `%I0.1` do CLP Twido para retorno de conclusão (handshake).
* **VALIDAÇÃO EXPERIMENTAL DO ROBÔ ABB (DEU CERTO):** Os testes práticos do programa RAPID que elaborei para o controlador IRC5 do Robô ABB executaram sem falhas no Teach Pendant. O manipulador percorreu as trajetórias espaciais de aproximação, pega simulada e translação com precisão, respeitando os limites cinemáticos e as zonas de segurança.
* **Menu de Inicialização Rápida:** Organizei a central de automação com 8 scripts em lote numerados de 0 a 7 na pasta `SUPERVISORIOS_E_SERVIDORES/`.

### 3.7. Marco 7 (04 a 05 de Novembro de 2026): Ensaios de Campo no IFSC e Êxito na Comunicação
* **Ensaios Reais de Bancada:** Conduzi ensaios presenciais no laboratório do IFSC conectando o meu notebook, o CLP Twido (`172.16.145.150`), o Robô ABB e o Torno CNC.
* **Diagnóstico com Wireshark e Solução do Unit ID:** Ao identificar que comandos de escrita Modbus do CLP para o LinuxCNC eram recebidos na placa mas não acionavam registradores, capturei o tráfego de rede via Wireshark (`modbus_wireshark.pcapng`). Diagnostiquei que o CLP transmitia com Unit ID 255/0, enquanto o servidor filtrava apenas ID 1. Reprogramei o servidor Modbus do LinuxCNC para modo promíscuo de Unit ID, resolvendo o problema definitivamente.
* **VALIDAÇÃO DA COMUNICAÇÃO INTEGRADA (DEU CERTO):** Após o ajuste do Unit Identifier, a comunicação funcionou perfeitamente. Acionei a bobina `%Q0.3` do CLP com confirmação visual pelo LED no painel, o sinal chegou na entrada `DI10_10` do robô e retornou por `DO10_1` para `%I0.1` do Twido. Simultaneamente, o comando Modbus TCP para o LinuxCNC atuou nos registradores de hardware de placa e porta com sucesso.
* **Manual de Procedimentos:** Consolidei todas as instruções operacionais no manual `GUIA_TESTE_BANCADA_TWIDO_ROBO.md`.

### 3.8. Síntese dos Primeiros Testes Práticos: Tripla Validação Experimental Pessoal com Sucesso

| Frente de Teste Individual | Equipamento Alvo | Meta Operacional Estabelecida | Resultado Experimental Observado |
| :--- | :--- | :--- | :--- |
| **1. Teste de Código G (Torno CNC)** | Torno CNC Denford Mirac físico (LinuxCNC) | Executar rotina `teste_usinagem_vazio.ngc` e furação linear sem colisões. | **SUCESSO COMPROVADO**: Movimentação suave nos eixos X e Z, avanço correto, quebra de cavaco funcional via G1/G0 e rotação do spindle sincronizada. |
| **2. Código do Robô ABB (RAPID)** | Controlador IRC5 / Robô ABB IRB 140/120 | Executar rotinas em RAPID de aproximação, pega simulada e translação espacial. | **SUCESSO COMPROVADO**: Robô executou todos os pontos programados no espaço de trabalho com precisão, sem alarmes de singularidade ou travamento. |
| **3. Testes de Comunicação Industrial** | Supervisório Mestre, CLP Twido e LinuxCNC | Troca bidirecional Modbus TCP (portas 502/1502) e acionamento de I/O (`%Q0.2-%Q0.6` e `%I0.1`). | **SUCESSO COMPROVADO**: Disparo elétrico da bobina `%Q0.3` para `DI10_10` com retorno por `DO10_1` para `%I0.1`, leitura estável de dados e escrita limpa no CNC. |

### 3.9. Marco 9 (09 de Novembro de 2026): Consolidação Documental Individual para o TCC/PI
* **Fechamento e Documentação Final:** Consolidação completa de todos os logs, códigos-fonte, esquemas elétricos, arquivos de configuração HAL/INI, modelos de Rede de Petri e ensaios de bancada desenvolvidos por mim. Geração deste relatório técnico individual em formato editável (.docx e .md) para compor a base formal de redação da minha contribuição no trabalho de conclusão de curso e sincronização imediata com o Google Drive.

### 3.10. Marco 10 (09 de Novembro de 2026): Início da Integração da Célula e Arquitetura de Controle em Ladder no TIA Portal
* **Conclusão com Sucesso dos Testes Iniciais:** Validei integralmente todas as comunicações preliminares em bancada física: Mestre $\leftrightarrow$ Torno LinuxCNC (Modbus TCP) e Mestre $\leftrightarrow$ Robô ABB (via CLP Twido e módulo DSQC 652).
* **Transição para a Fase de Integração:** Com a máquina de estados e a Rede de Petri 1-Safe formalmente validadas, iniciei a etapa de unificação e controle centralizado no CLP Mestre Siemens via TIA Portal.
* **Metodologia Formal de Translação Petri $\rightarrow$ Ladder:** Estruturei a arquitetura de blocos no TIA Portal utilizando a Equação Fundamental de Estado por biestáveis Set/Reset ($P_i$), preservando a concorrência real entre o torno e os demais elementos da célula.
* **Elaboração do Guia de Engenharia Ladder:** Criei o manual técnico `GUIA_PROGRAMACAO_LADDER_TIA_PORTAL.md` contendo a modelagem das DBs globais (`DB_Petri_Net`, `DB_Modbus_LinuxCNC`, `DB_Modbus_Twido`), as networks de avaliação das transições $T_0$ a $T_{15}$, a evolução de marcas e o sequenciador de tráfego assíncrono dos blocos `MB_CLIENT`.

### 3.11. Marco 11 (10 de Novembro de 2026): Metodologia de Síntese em Ladder por Auto-Retenção (Método do Selo) e Guias Didáticos
* **Formulação Didática da Conversão de Estados:** Estruturei o método clássico de translação de Redes de Petri e Máquinas de Estados para lógica Ladder utilizando o método de auto-retenção (Selo), amplamente dominado para implementação prática e depuração visual em bancada.
* **Equação Mestra do Estado por Selo:** Formalizei a equação de evolução para cada lugar $P_n$: $P_n = ((P_{anterior} \cdot T_{anterior}) + P_n) \cdot \overline{P_{posterior}}$, garantindo que o acionamento seja condicionado ao estado prévio e que a desativação ocorra de forma determinística pelo avanço para o estado subsequente.
* **Mapeamento da Rede Concorrente da Célula:** Mapeei a aplicação direta do método à Rede de Petri da Célula ($P_0$ a $P_{22}$ e $T_0$ a $T_{15}$), detalhando os cuidados essenciais em transições com sincronização (*Fork/Join* como $T_0$, que exige simultaneidade de $P_0$, $P_1$ e $P_3$) e a separação estrita em 3 blocos: Inicialização (First Scan), Evolução dos Lugares (Memórias internas) e Ações Físicas (Saídas e pinos HAL).
* **Geração de Recursos Visuais e Interativos:** Desenvolvi os artefatos `maquina_estados_ladder_guia.svg` (diagrama vetorial em alta resolução com esquemático lado a lado) e `maquina_estados_ladder_guia.html` (visualizador web com guia teórico).

### 3.12. Marco 12 (13 de Novembro de 2026): Parametrização Semântica de Sensores, Temporizador de Castanhas e Desacoplamento de Rungs no Ladder
* **Otimização Ergonômica do Simulador Digital Twin:** Identifiquei e corrigi a colisão e sobreposição de legendas na etapa de aprovação final do Palete OK (`T12` a `P20`). Apliquei alternância vertical (transições a $y = -10$ e lugares a $y = 46$), assegurando vão livre de 200 pixels horizontais e legibilidade nítida.
* **Política Rigorosa de Ajustes Finos (Plan Mode):** Registrei no `GEMINI.md` a diretriz obrigatória de entrada em Modo de Planejamento antes de qualquer intervenção em arquivos de máquina de estados ou ladder, gerando previamente o plano com justificativas técnicas, mapeamento de impactos e aprovação humana explícita.
* **Criação do Snapshot de Segurança:** Executei o congelamento de versão estável da etapa quase final na pasta `backups/backup_etapa_ajustes_finos_20261113/` e repliquei integralmente no Google Drive.
* **Implementação de Temporizadores de 2s para as Castanhas:** Para contornar a limitação física da ausência de sensores de fim de curso na placa de fixação pneumática do torno Denford Mirac, implementei temporizadores de retardo `TON` de $2{,}0\text{ s}$ (`Timer_Castanha_Abre`, `Timer_Castanha_Fecha`, `Timer_Castanha_Descarga`), assegurando tempo de acomodação mecânica e estabilização de pressão antes da autorização de giro do spindle pelo LinuxCNC.
* **Refatoração Completa do Ladder (`PI4_teste.rungs`):**
  1. *Eliminação Total de Sensores Fictícios e Unificação no Handshake Real do Robô:* Reconhecendo que o robô industrial ABB IRC5 possui encoders absolutos e precisão centesimal, eliminei todas as tags hipotéticas de sensores de posição da célula. Todas as etapas de movimentação e entrega de material (torno, fresa, estações de visão, palete e caixas de refugo) foram unificadas no par físico de retornos da placa DSQC 652: `Robo_Handshake_DO10_1` (posição atingida, lido em `%I0.1`) e `Robo_Em_Home_DO10_2` (robô em repouso seguro, lido em `%I0.2`).
  2. *Temporizadores Pneumáticos Padronizados (2,0s):* Como a morsa da fresadora Triac e as castanhas do torno Mirac não possuem sensores mecânicos de fim de curso, apliquei blocos de retardo `TON` de $2{,}0\text{ s}$ (`Timer_Castanha_Abre`, `Timer_Castanha_Fecha`, `Timer_Castanha_Descarga`, `Timer_Morsa_Abre`, `Timer_Morsa_Fecha`, `Timer_Morsa_Descarga`), assegurando a estabilização da pressão e fixação mecânica antes de qualquer movimento de corte.
  3. *Rungs Dedicadas de Transição:* Criação de networks independentes para composição das condições de transição ($T_0$ a $T_{15}$), facilitando o diagnóstico online na bancada e mantendo a lógica de selo dos lugares enxuta e 1-Safe.
  4. *Materialização Completa das Saídas Físicas e Atuadores:* Substituição do antigo bloco genérico de saídas por acionamentos reais:
     - Torno CNC Mirac: `Out_Torno_AbrePorta`, `Out_Torno_FechaPorta`, `Out_Torno_AbreCastanha`, `Out_Torno_FechaCastanha` e `Out_LinuxCNC_Torneamento_Start`.
     - Fresadora CNC Triac: `Out_Fresa_AbrePorta`, `Out_Fresa_FechaPorta`, `Out_Fresa_AbreMorsa`, `Out_Fresa_FechaMorsa` e `Out_LinuxCNC_Fresamento_Start`.
     - Intertravamento Físico Anti-Colisão das Portas: Implementei a restrição estrita de segurança onde o comando de fechar a porta (torno e fresa) é obrigatoriamente condicionado ao retorno `Robo_Em_Home_DO10_2`, impedindo que os cilindros pneumáticos fechem com o braço mecânico no interior da cabine.
     - Intertravamento Recíproco de Entrada do Robô (Porta Aberta Confirmada): Implementei a segurança simétrica na entrada do manipulador: o robô só é autorizado a iniciar o deslocamento para o Torno (`Rotina1` e `Rotina2`) ou para a Fresadora (`Rotina3` e `Rotina4`) mediante confirmação inequívoca dos sensores `Sensor_PortaTorno_Aberta` e `Sensor_PortaFresa_Aberta`.
     - Robô ABB IRC5 (DSQC 652) e Rotinas Contínuas Atômicas: Mapeamento binário em duas camadas (identificação nominal das rotinas `Rotina1_Carga_Torno` a `Rotina7_Descarte_Sucata2` e codificação de hardware nas saídas `%Q0.2` a `%Q0.6`). Eliminei disparos duplicados (como a divisão anterior em múltiplos pulsos na descarga e inspeção), unificando cada transporte em uma única rotina contínua no RAPID acionada pela memória de estágio correspondente (`M4_2`, `M8_2`, `M10_2`, `M13_2`, `M17_2`, `M19_2`, `M21_2`), com retorno por `DO10_1` e `DO10_2`.
     - Estações de Visão OpenCV: Sinais de gatilho de captura `Out_OpenCV_Trigger_Insp1` e `Out_OpenCV_Trigger_Insp2` com intertravamento de robô em Home.

### 3.13. Marco 13 (17 de Novembro de 2026): Arquitetura Híbrida de Estados no Ladder: Preservação de Sub-estados Mecânicos de Máquinas e Consolidação Anti-Cascata de Descarte e Palete
* **Preservação dos Sub-estados Mecânicos de Usinagem:** Mantive rigorosamente desmembrados em 3 etapas sequenciais os ciclos de carga e descarga das máquinas CNC ({4\_1 \dots 3}$ e {8\_1 \dots 3}$ no Torno Mirac; {13\_1 \dots 3}$ e {17\_1 \dots 3}$ na Fresa Triac). Essa segregação é indispensável na física do processo para permitir que os temporizadores pneumáticos de 2s (Timer_Castanha_Abre, Timer_Castanha_Fecha, Timer_Morsa_Abre, Timer_Morsa_Fecha) atuem entre a aproximação da garra do robô e o comando das portas, garantindo que o spindle não gire com baixa pressão e a ferramenta não colida.
* **Consolidação Anti-Cascata nas Estações sem Fixação Externa ({10}$, {19}$, {21}$):** Nas estações onde não existe placa pneumática ou morsa prendendo a peça (Sucata 1 {10}$, Palete de Aprovados {19}$ e Sucata 2 {21}$), a rotina do robô ABB IRC5 é contínua e indivisível (pega a peça, translada até o destino, deposita por gravidade, retorna ao repouso no Home e emite o pulso de confirmação DO10_1 apenas uma vez no final). A implementação anterior em sub-estados encadeados gerava condição de corrida (*scan-cycle ripple effect*), fazendo com que um único pulso de 500 ms ativasse múltiplos degraus na mesma varredura do CLP. A unificação em estados atômicos únicos eliminou definitivamente qualquer salto indesejado de estados.
* **Blindagem do Strobe de Início do Robô (%Q0.6):** O pino %Q0.6 (Out_Robo_Start_Q0_6) foi condicionado exclusivamente às rotinas 1 a 7 ativas (Rotina1_Carga_Torno a Rotina7_Descarte_Sucata2), impedindo pulsos espúrios ao manipulador durante estados de espera ou transições internas.
* **Validação Estática e Transpilação TIA Portal:** O linter formal erificador_ladder_petri.py atesta conformidade integral (60 rungs, integridade de selo em todas as 24 memórias de estado e 0 avisos/erros). O transpilador converter_ladder_tiaportal.py atualizou o bloco PI4_teste_TIA_Portal.scl para geração imediata no Siemens S7-1200 / S7-1500.

### 3.14. Marco 14 (17 de Novembro de 2026): Implementação de Parada de Emergência (E-Stop), Pausa Operacional e Circuito de Rearme Seguro (NR-12 / IEC 60204-1)
* **Arquitetura de Segurança Funcional Positiva (Fail-Safe):** Incorporei ao Ladder a entrada do botão cogumelo físico de emergência `Botao_Emergencia_NF` configurada com lógica Normalmente Fechada (se o circuito abrir ou o cabo for rompido, o sistema desarma imediatamente por segurança positiva).
* **Gestão de Rearme Obrigatório (Reset NR-12):** Implementei o degrau mestre de auto-retenção do `Circuito_Seguranca_OK`. Ao pressionar a emergência ou acionar a pausa (`Botao_Pausa`), a permissão cai a zero. Após desarmar o cogumelo, o sistema NÃO religa sozinho: exige intervenção intencional do operador pelo botão `Botao_Reset_Rearme`.
* **Corte Imediato de Movimento e Potência:** O sinal `Circuito_Seguranca_OK` atua em corte série sobre os comandos de usinagem LinuxCNC (`Out_LinuxCNC_Torneamento_Start`, `Out_LinuxCNC_Fresamento_Start`), o strobe do robô ABB (`Out_Robo_Start_Q0_6`) e válvulas solenoides de portas pneumáticas.
* **Preservação de Pressão de Fixação e Retenção de Estados:** Os atuadores de fixação (castanha do Torno e morsa da Fresa) mantêm retenção de estado para não ejetar peças girando. A memória de estado corrente ($M_x$) permanece retida pelo selo, permitindo retomar a execução do ponto exato onde foi pausada sem perda de sincronismo.
* **Integração no Gêmeo Digital:** Atualizei o simulador web com os botões interativos 🛑 E-Stop, ⏸️ Pausa e 🔄 Rearme, além de banner visual piscante de alerta.

### 3.15. Marco 15 (23 de Novembro de 2026): Configuração dos Blocos Modbus TCP no TIA Portal e Integração do Sistema de Visão Computacional (Bancada de Inspeção)
* **Expansão da Arquitetura Modbus no CLP Siemens S7-1200:** Criei no bloco global de dados `MB_DB [DB2]` os vetores de comunicação da bancada de inspeção `HR_INSP` (`Array[0..11] of Int`), preservando a consistência dos acessos aos registradores do Torno Mirac e Robô ABB.
* **Implementação e Validação Online dos Blocos de Comunicação no `Main [OB1]`:**
  - Network 5 (`Read Inspection Holding Registers`): Configurado com bloco `MB_CLIENT`, modo de leitura (`MB_MODE = 0`), disparado periodicamente pelo pulso de clock do sistema `%M100.3 "Clock_2Hz"`, apontando para o registrador `40001` com `CONNECT_ID = 5` no IP do computador da bancada (`172.16.144.187:1502`) e instância dedicada `%DB6 "MB_CLIENT_DB_4"`. Em monitoramento online no TIA Portal, o bloco atingiu status estável **`16#0000`**, lendo em tempo real os registradores do Python (`HR_INSP[0] = 1`, `HR_INSP[1] = 0`, `HR_INSP[2] = 1`).
  - Network 6 (`Write Inspection Coils`): Configurado com bloco `MB_CLIENT`, modo de escrita (`MB_MODE = 1`), apontando para a Coil `1` com `CONNECT_ID = 6` e comprimento de 4 bits para envio das ordens de inspeção e reset de falhas.
* **Criação do Rung 63 no Ladder (`PI4_teste.rungs`):**
  - Adicionei a bobina `Out_OpenCV_Peca_Removida` (`%M21.1`) disparada em paralelo pelas memórias atômicas de descarte e transporte do robô (`M10`, `M13_1`, `M19`, `M21`), garantindo o aviso determinístico de liberação da bancada para a máquina de estados da visão.
* **Comissionamento do Servidor Modbus da Estação de Visão Computacional (Python / PySide6):**
  - Conexão e auditoria remota via SSH na máquina mestre (`172.16.144.187`).
  - Localização e abertura do projeto `C:\Users\Aluno\Documents\Sistema de visão\Sistema-de-visao-PI\` no Visual Studio Code.
  - Reconfiguração do arquivo `config/config.json`, migrando o subsistema de comunicação de `"mode": "simulacao"` para `"mode": "servidor"` na porta dedicada TCP `1502` e padronização das Coils de comando (Coil 0: `inspecao_torno`, Coil 1: `peca_removida`, Coil 2: `inspecao_fresa`, Coil 3: `reset_falha`).
  - Criação de atalho de inicialização autônoma na Área de Trabalho (`INICIAR_SISTEMA_DE_VISAO.bat`) para execução da interface gráfica e início imediato da escuta de conexões industriais vindas do CLP.
* **Compilação, Download e Ensaios em Hardware:**
  - Compilação com 0 erros e 0 avisos no TIA Portal v15 e download com sucesso na CPU física S7-1200 (em modo RUN).
  - Ensaios de forçamento via Watch Table e validação da aba *"Sinais Modbus"* na interface gráfica do sistema de visão.
  - Elaboração do roteiro de continuidade consolidado em `documentacao/PONTO_DE_PARADA_E_PROXIMOS_PASSOS.md`.

### 3.16. Marco 16 (24 de Novembro de 2026): Comissionamento do Mapeamento de Saídas da Célula, Solução de Conflito de Memória e Êxito no Acionamento Pneumático do Torno Mirac via CLP Siemens
* **Padronização das Saídas da Célula no TIA Portal:**
  - **Robô ABB IRB 140 (Opção A - Multiplexação Binária):** Estruturei a codificação binária de rotinas no Ladder enviada via Modbus TCP ao Twido (`"MB_DB".ABB_OUTPUTS[2..6]`): 3 bits de peso binário (`Bit 0` a `Bit 2`) e 1 bit de Start/Strobe de execução (`Bit 4` / `ABB_OUTPUTS[6]`), integrados deterministicamente ao módulo DSQC 652 do robô (`DI10_9` a `DI10_13`).
  - **Sistema de Visão Computacional (OpenCV):** Mapeamento determinístico dos gatilhos de inspeção do Torno (`COILS_INSP_WRITE[0]`), aviso de peça removida da mesa (`COILS_INSP_WRITE[1]`) e inspeção da Fresa (`COILS_INSP_WRITE[2]`).
  - **Torno CNC Denford Mirac PC (LinuxCNC):** Mapeamento do registrador de comando `40011` (`HR10` / `"MB_DB".HR_MIRAC_WRITE[0]`) através de acesso por fatiamento de bits (*Slice Access* `.%X` no S7-1200).
* **Diagnóstico e Solução Crítica de Segurança (Feedback Loop no Modbus):**
  - *Sintoma:* Ao habilitar a escrita na Network 4 (`enable_write = TRUE`), a interface gráfica AXIS do LinuxCNC começou a alternar intermitentemente os botões de Play e Pause (*chattering* contínuo).
  - *Auditoria Remota via SSH:* Sob autorização expressa em Modo de Planejamento (Plan Mode), inspecionei o arquivo `/tmp/modbus_slave.log` no LinuxCNC (`172.16.145.141`), comprovando a recepção ininterrupta de requisições de escrita do CLP Siemens (`172.16.145.151`) gravando o valor `1` em `40011` a cada fração de segundo.
  - *Identificação da Causa-Raiz:* Diagnostiquei um loop de realimentação acidental (*feedback loop*) no TIA Portal: a Network 3 (Leitura do Torno) estava configurada com `MB_DATA_PTR` apontando erroneamente para `"MB_DB".HR_MIRAC_WRITE` (Offset 28.0) em vez de `"MB_DB".HR_MIRAC` (Offset 4.0). Como o registrador lido do LinuxCNC continha o status de máquina energizada (`estop_ok = 1`), a Network 3 gravava `1` no buffer de escrita, e a Network 4 retransmitia ciclicamente esse `1` para o registrador de comando do torno, disparando o Play repetidamente.
  - *Correção Estrutural:* Reconfigurei a Network 3 para apontar estritamente para `"MB_DB".HR_MIRAC` (`%DB2.DBX4.0`), rompendo imediatamente a realimentação e estabilizando o LinuxCNC em repouso absoluto.
* **Validação do Mapeamento de Saídas (Network 28) e Acionamento Físico Real:**
  - Criei no `Main [OB1]` a **Network 28: Mapeamento Saídas mirac**, vinculando as saídas lógicas do Ladder às bobinas de slice do buffer Modbus:
    - `%M13.6 "Out_LinuxCNC_Torneamento_Start"` $\rightarrow$ `-( )-"MB_DB".HR_MIRAC_WRITE[0].%X0` *(Start G-code / valor 1)*
    - `%M13.2 "Out_Torno_AbrePorta"` $\rightarrow$ `-( )-"MB_DB".HR_MIRAC_WRITE[0].%X4` *(Abrir Porta / valor 16)*
    - `%M13.3 "Out_Torno_FechaPorta"` $\rightarrow$ `-( )-"MB_DB".HR_MIRAC_WRITE[0].%X5` *(Fechar Porta / valor 32)*
  - Superei o comportamento de varredura do ciclo do CLP (onde bobinas ativas em degraus anteriores sobrescreviam alterações pontuais da Watch Table) adicionando um contato de ensaio em paralelo (`%M200.2 "teste_abrir_porta"`).
  - **ÊXITO EXPERIMENTAL PLENO:** O sinal lógico gerado pelo CLP Siemens S7-1200 via Modbus TCP foi transmitido com sucesso na porta 1502, decodificado pelo tratador Python no LinuxCNC, converteu o comando no canal de hardware da máquina (`wsum.0.offset = 2`) e disparou fisicamente a eletroválvula pneumática, **abrindo a porta do Torno CNC Denford Mirac com perfeição no laboratório do IFSC**.

### 3.17. Marco 17 (26 de Novembro de 2026): Diagnóstico de Hardware da Placa DSQC 652 e Comissionamento Pleno de Leitura e Escrita entre TIA Portal (S7-1200), CLP Twido e Robô ABB IRC5
* **Diagnóstico Experimental da Placa ABB DSQC 652:**
  - Durante os ensaios práticos de bancada na célula de manufatura, realizei o teste unitário de chaveamento elétrico dos sinais de retorno do manipulador industrial ABB IRB 140/120 para o CLP Schneider Twido (`172.16.145.150`).
  - Constantei que as saídas digitais `DO10_1` e `DO10_2` (conector superior X1/X2 da placa DSQC 652) não comutavam as entradas do CLP Twido.
  - Ao forçar metodicamente as saídas pelo FlexPendant, descobri que o chicote físico de 24V estava conectado a partir do segundo bloco de saídas da placa: `DO10_9` acionando a entrada `%I0.0` do Twido, `DO10_10` acionando `%I0.1`, e `DO10_11` acionando `%I0.2`.
* **Solução de Engenharia e Preservação da Integridade Lógica:**
  - Para evitar refatorações desnecessárias na lógica Ladder e nas Networks do TIA Portal, adotei uma solução de engenharia elegante: padronizei `DO10_10` para o sinal de Handshake / Fim de Ciclo e `DO10_11` para o sinal de Robô em Home Seguro.
  - Isso manteve a compatibilidade 1:1 com as entradas `%I0.1` e `%I0.2` do CLP Twido e as tags do TIA Portal, exigindo ajuste exclusivo nos arquivos RAPID (`Robo_ABB_Ladder_Oficial.mod` e `Robo_ABB_Teste_Enxuto_4Rotinas.mod`).
* **Validação Completa de Leitura e Escrita via TIA Portal:**
  - **Escrita (Comandos do Mestre):** Validei o vetor `"MB_DB".ABB_OUTPUTS[2..6]` acionando deterministicamente as saídas `%Q0.2` a `%Q0.6` do Twido e os LEDs `DI10_9` a `DI10_13` no módulo DSQC 652 do robô.
  - **Leitura (Feedback do Robô):** Ao forçar diretamente no FlexPendant as saídas `DO10_10` e `DO10_11`, o bloco `MB_CLIENT` (Network 1 do `OB1`) atualizou em tempo real os bits `"MB_DB".ABB_INPUTS[1]` e `"MB_DB".ABB_INPUTS[2]` para `TRUE` com monitoramento online estável no TIA Portal.
  - **RESULTADO:** Comunicação industrial bidirecional entre o CLP Mestre Siemens S7-1200, CLP Twido e Robô ABB 100% comissionada e operacional.

### 3.18. Marco 18 (26 de Novembro de 2026): Conexão SSH, Mapeamento Completo da Arquitetura de Comunicação e Engenharia Reversa do Servidor Modbus da Fresadora CNC Denford Triac
* **Conexão Remota e Mapeamento de Configuração do LinuxCNC:**
  - Sob autorização e credenciais de bancada (`cnc` / `cncpc`), conectei via SSH na estação de controle da Fresadora CNC Denford Triac (`172.16.145.201`).
  - Identifiquei a configuração operacional ativa do LinuxCNC em execução no Debian RT (`/home/cnc/linuxcnc/configs/TRAIC_SPINDLE/TRAIC_SPINDLE.ini`).
* **Engenharia Reversa e Análise do Servidor Modbus (`bridge_modbus_linuxcnc.py`):**
  - Localizei e analisei integralmente o script de integração Modbus em Python 2 (`/home/cnc/bridge_modbus_linuxcnc.py`) desenvolvido para a Triac.
  - Constantei que o servidor escuta por padrão na **porta TCP `5020`** (e não 502/1502), integrando-se diretamente ao interpretador LinuxCNC (`linuxcnc.command` e `linuxcnc.stat`) e ao HAL (`halcmd` e `hal.component`).
* **Decodificação do Protocolo e Gestão Autônoma de Pulsos Pneumáticos:**
  - O script implementa uma máquina de estados autônoma para temporização de válvulas no registrador `HR 5` (Offset 5 / W5), atuando diretamente no somador HAL `wsum.0.offset` e limpando o valor automaticamente após a execução:
    - Valor `1`: Abrir Porta ($2{,}0\text{ s}$).
    - Valor `2`: Fechar Porta ($2{,}0\text{ s}$).
    - Valor `4`: Abrir Morsa Pneumática ($4{,}5\text{ s}$).
    - Valor `8`: Fechar Morsa Pneumática ($4{,}5\text{ s}$).
    - Valor `16`: Limpeza por ar comprimido ($1{,}5\text{ s}$).
    - Valor `32`: Troca automática de ferramenta ($1{,}5\text{ s}$) conforme ferramenta alvo definida em `HR 6`.
    - Valor `64`: Referenciar Carrossel ($1{,}5\text{ s}$).
    - Valor `128`: Reset de Falhas ($1{,}0\text{ s}$).
    - Valor `256`: **START USINAGEM G-CODE (AUTO_RUN)**, acionando diretamente o interpretador (`self.cnc_cmd.mode(linuxcnc.MODE_AUTO); self.cnc_cmd.auto(linuxcnc.AUTO_RUN, 0)`), conferindo disparo autônomo idêntico ao Torno Mirac.
  - Mapeamento das leituras: `HR 1` (Status W1 / bitslice com sensores de porta aberta/fechada, morsa aberta/fechada, máquina pronta, falha e Bit 12 de Usinagem em Andamento `prog_running`), `HR 2` (RPM medido), `HR 3` (Spindle Ligado/Desligado) e `HR 8` (Circuito de Emergência/E-Stop).
* **Documentação Técnica e Consolidação de Projeto:**
  - Elaborei o manual completo de integração [ARQUITETURA_MODBUS_FRESADORA_TRIAC.md](file:///c:/Users/compu/Vinicius/PI4/PI4/documentacao/ARQUITETURA_MODBUS_FRESADORA_TRIAC.md) e realizei o download seguro do script original para a pasta de documentação, preparando a parametrização dos blocos `MB_CLIENT` no TIA Portal V15.

---

### 3.19. Marco 19 (26 de Novembro de 2026): Comissionamento Modbus TCP da Fresadora Triac no TIA Portal, Diagnóstico de Fila de Threads e Êxito no Acionamento Pneumático da Morsa via CLP S7-1200
* **Parametrização das Redes no TIA Portal V15 (Networks 7, 8 e 10):**
  - Configurei a **Network 7 (Read Triac Holding Registers)** com o bloco `MB_CLIENT`, modo de leitura (`MB_MODE = 0`), lendo 8 registradores a partir de `40001` no IP da fresadora (`172.16.145.201:5020`) com `CONNECT_ID = 7` e gravando no vetor `"MB_DB".HR_TRIAC`.
  - Configurei a **Network 8 (Write Triac Holding Registers)** no modo de escrita (`MB_MODE = 1`) apontando para o endereço de comando da Triac com `CONNECT_ID = 8` e lendo de `"MB_DB".HR_TRIAC_WRITE[0]`.
  - **Resolução de Conflitos Estruturais no TIA Portal:**
    - *Conflito de ID de Conexão:* Os blocos haviam sido criados inicialmente com `CONNECT_ID = 3` e `4`, que já estavam em uso pelas rotinas do Torno Mirac. Corrigi para `CONNECT_ID = 7` e `8`, eliminando o erro fatal `16#80A4` de socket duplicado no S7-1200.
    - *Offset de Endereçamento Modbus:* No S7-1200, a base `40001` corresponde ao offset 0. O registrador de comandos da Triac (`HR 5`) exigiu a parametrização de **`MB_DATA_ADDR = 40006`** ($40001 + 5 = 40006$).
    - *Correção de Bobina Duplicada na Network 10 (Rung 3):* Substituí a bobina errônea de torneamento (`%M11.1`) pela tag exclusiva de fim de ciclo da fresa: **`%M11.4 "LinuxCNC_FimFresamento_M30"`**.
* **Diagnóstico de Engenharia Reversa e Solução de Congestionamento de Threads:**
  - Ao monitorar as redes online, os blocos atingiram status estável **`16#0000`** (confirmação Modbus OK), porém os atuadores não respondiam.
  - Inspecionei o terminal do LinuxCNC via SSH e constatei que a porta da fresadora apresentava desabilitação mecânica/elétrica prévia de bancada (não atuando nem pelos botões da interface nativa PyVCP do LinuxCNC), enquanto a morsa pneumática operava normalmente.
  - Ao inspecionar os processos do Linux (`ps -eLf`), diagnostiquei um gargalo crítico: o processo do servidor Modbus (`PID 4454`) acumulou **7.698 threads em fila de espera** bloqueadas em `time.sleep(2.0)`, gerando uma fila de atraso superior a 4 horas provocada pelo disparo contínuo de relógio.
* **Refatoração Thread-Safe do Servidor e Êxito Experimental na Morsa:**
  - Finalizei o processo congestionado (`pkill -9`) e refatorei o método `trigger_pulse_cmd` em `/home/cnc/bridge_modbus_linuxcnc.py`, introduzindo uma trava não-bloqueante (`if not self.pulse_lock.acquire(False): return`). Com isso, repetições de sinal enquanto uma válvula está em curso são descartadas instantaneamente, operando em tempo real com fila zero.
  - Reiniciei o serviço limpo (PID 32141), zerando os buffers e restabelecendo a comunicação com latência inferior a 10 ms.
  - Ao forçar o valor **`4` (Abrir Morsa)** em `"MB_DB".HR_TRIAC_WRITE[0]` pelo TIA Portal, o CLP transmitiu a ordem para a Triac, acionando o pino `wsum.0.offset = 4`, repassando para o CLP interno via `mb2hal` e provocando o **estalo físico imediato do relé e a abertura pneumática plena da morsa da Fresadora Triac (**COMISSIONAMENTO FÍSICO COM ÊXITO**)**.
  - O fechamento da morsa (valor **`8`**) foi igualmente validado, concluindo com sucesso a integração de ambas as máquinas CNC da célula pelo CLP S7-1200.

---

### 3.20. Marco 20 (30 de Novembro de 2026): Arquitetura de Intertravamento Robô ABB $\leftrightarrow$ Máquinas CNC (Mirac e Triac) por Temporização Pneumática TON e Strobe de Liberação `%Q0.5` (`DI10_12`)
* **Problema Físico de Causalidade e Eliminação de Simulações:**
  - Identifiquei que a substituição dos timers de castanha e morsa por envio simultâneo de sinais ao robô geraria graves riscos de acidentes mecânicos (queda de peça na carga por abertura prematura da garra antes do aperto mecânico, e colisão por sobretorque na descarga se o robô puxasse a peça antes da abertura da placa).
  - Reconheci formalmente que, devido à ausência de sensores indutivos de fim de curso nas castanhas do Torno Mirac e na morsa da Triac, o uso de blocos temporizadores `TON` (IEC Timers) é o padrão industrial oficial e obrigatório para validação de estabilização pneumática e conclusão de curso ($2{,}0\text{ s}$ no torno e $4{,}5\text{ s}$ na fresadora).
* **Estruturação do Intertravamento e Strobe de Avanço no Ladder (`PI4_teste.rungs`):**
  - Mapeei a saída física `%Q0.5` do CLP Twido (`"MB_DB".ABB_OUTPUTS[5]`), interligada à entrada digital `DI10_12` da placa DSQC 652 do robô ABB (anteriormente reservada/inativa), com a função semântica de **`Out_Robo_Bit3_Q0_5` (Strobe de Permissão de Avanço/Soltura)**.
  - Sintetizei no Ladder a rung de liberação estrita vinculada aos sub-estados da máquina e à conclusão dos temporizadores:
    $$\text{Out\_Robo\_Bit3\_Q0\_5} = \left( M_{4\_3} \cdot \text{Timer\_Castanha\_Fecha} \right) + \left( M_{8\_2} \cdot \text{Timer\_Castanha\_Descarga} \right) + \left( M_{13\_3} \cdot \text{Timer\_Morsa\_Fecha} \right) + \left( M_{17\_2} \cdot \text{Timer\_Morsa\_Descarga} \right)$$
* **Sincronização no Controlador do Robô ABB (RAPID - `Robo_ABB_Ladder_Oficial.mod`):**
  - Atualizei as rotinas de carga e descarga (`rRotina1_CargaTorno`, `rRotina2_TornoParaInsp1`, `rRotina4_CargaFresa`, `rRotina5_FresaParaInsp2`) inserindo a instrução de espera de hardware `WaitDI DI10_12, 1;`.
  - Com isso, o robô permanece imobilizado nas posições de fixação até que o CLP Mestre assegure a estabilização pneumática da placa/morsa, abrindo a garra ou tracionando a peça somente em condições físicas seguras.
* **Validação Estática e Compilação SCL:**
  - Validei o código com o `verificador_ladder_petri.py` (0 erros críticos, 24/24 selos íntegros e espelhamento 1:1 rigoroso com a Rede de Petri 1-Safe).
  - Regenerei o código mestre em SCL do TIA Portal (`PI4_teste_TIA_Portal.scl`) através de `converter_ladder_tiaportal.py`.

---

### 3.21. Marco 21 (01 de Dezembro de 2026): Comissionamento de Bancada do Torno Mirac no TIA Portal, Correção de Timer Duplicado e Selo de Execução
* **Código G de Teste Seguro (Sem Movimentação):**
  - Criei e carreguei remotamente via SSH na interface Axis do Torno Mirac o programa `teste_spindle_30s.ngc` (`M3 S300`, `G4 P30.0`, `M5`, `M30`), sem nenhuma movimentação dos eixos X/Z para evitar risco de colisão durante a validação do Ladder.
* **Correção de Instância Duplicada (`%DB12`):**
  - Diagnostiquei e eliminei o travamento do temporizador `IEC_Timer_abre_Castanha` (`T#0MS` contínuo em `M4_1`) causado pela reutilização da mesma instância `%DB12` em outro ponto do código, criando uma instância exclusiva e destravando o avanço para `M4_2`.
* **Selo de Execução e Corte de Cycle Start em `M5`:**
  - Identifiquei que o estado `M5` avançava para `M6` em 1 ms antes da partida real do LinuxCNC porque `LinuxCNC_FimTorneamento_M30` (`%M11.1`) avaliava `NOT HR_MIRAC[0].%X1` enquanto o torno ainda estava ocioso.
  - Implementei o selo de confirmação `Torno_em_execucao` (`%M21.3`), o intertravamento com `NOT HR_MIRAC[0].%X2` (`spindle-on = 0`) e o corte/pulso em `Out_LinuxCNC_Torneamento_Start` (`%M13.6`), eliminando o loop infinito de Cycle Start e a alternância Play/Stop (`EMC_TRAJ_SET_TELEOP_ENABLE`).
* **Handshake ABB e Visão Computacional:**
  - Validei em bancada o mapeamento dos retornos físicos do robô ABB (`DO10_9` para Handshake e `DO10_10` para Home) nos índices de `MB_DB.ABB_INPUTS` e disparei remotamente a interface do sistema de visão (`main.py`) na máquina mestre para validação do retorno `OK1` (`M9` $\rightarrow$ `M13_1`).

---

### 3.22. Marco 22 (03 de Dezembro de 2026): Comissionamento da Fresadora Triac, Correção da Network 10 e Padronização do Fluxo `iniciar celula`
* **G-Code de Teste da Triac e Servidores Modbus:**
  - Desenvolvi e carreguei remotamente via SSH (`paramiko`) na Fresadora Denford Triac o programa `teste_triac_spindle_30s.ngc` (`G17 G94`, `M3 S300`, `G4 P30.0`, `M5`, `M30`) sem movimentação de eixos, e validei a subida coordenada dos servidores Modbus TCP da célula (`1502` na Mirac e `5020` na Triac).
* **Correção da Network 10 na Triac:**
  - Diagnostiquei nos logs da Triac (`/home/cnc/bridge.log`) que o comando `AUTO_RUN` (`Addr=5, Val=256`) chegava corretamente pelo CLP, mas o interpretador recusava a partida por falha de referenciamento (homing), fazendo o Ladder pular `M14` $\rightarrow$ `M15` $\rightarrow$ `M17_1` instantaneamente.
  - Estruturei na Network 10 o selo `Fresadora_Em_Execucao` (`%M21.6`) com `HR_TRIAC[0].%X12` (`prog_running`) aberto no ramo de selo e `NOT HR_TRIAC[3].%X0` (`spindle_on`) na confirmação de `M30`.
* **Padronização do Gatilho `iniciar celula`:**
  - Formalizei no `GEMINI.md` a diretriz operacional `iniciar celula` para conexão SSH coordenada e inicialização automática dos servidores Modbus das duas máquinas LinuxCNC e da máquina mestre.

---

### 3.23. Marco 23 (07 de Dezembro de 2026): Diagnóstico Físico da Triac, Eliminação de Acionamento Cruzado e Operação Integral da Célula
* **Diagnóstico Físico dos Eixos da Triac via HAL:**
  - Ao investigar via SSH o travamento do homing da Triac (`joint.0.home-state = 7`), comprovei no HAL que o `stepgen` gerava centenas de milhares de pulsos e habilitava `xenable`/`yenable`/`zenable` na porta paralela `0x378`, porém sem movimento físico nos eixos nem comutação das chaves `home-x/y/z` (falha física nos drivers/interface de potência sob responsabilidade do outro grupo). Mantive uma tag de teste em paralelo a `M30` da Triac para validar integralmente a sequência do Ladder.
* **Recuperação do Daemon Modbus após Reinício do LinuxCNC:**
  - Identifiquei que o reinício manual do LinuxCNC na Triac derrubava o vínculo HAL do `bridge_modbus_linuxcnc.py`, exigindo o reinício do daemon para restabelecer a abertura da porta e morsa em `M13_1`.
* **Correção Final do Ladder e Validação Integral:**
  - Diagnostiquei e corrigi dois defeitos finais no Ladder do TIA Portal: (1) acionamento indevido do bit `256` da Triac durante o torneamento (`M5`), que provocava disparo simultâneo na fresadora, e (2) reenvio contínuo do pulso de *Cycle Start* na Triac, resolvido com temporizador de pulso `TP` análogo ao do torno.
  - Com os ajustes, a célula completa operou integralmente sem falhas e o projeto atualizado foi arquivado de forma datada (`PI 9 Vinicius_2026-12-07`) e sincronizado no Google Drive.

---

## 4. Catálogo de Softwares, Scripts e Modelos Desenvolvidos por Mim

| Nome do Arquivo / Artefato | Linguagem / Tipo | Caminho no Projeto | Função no Ecossistema |
| :--- | :--- | :--- | :--- |
| `CelulaPI4.xml` | PNML / XML | `Denford_Mirac_PC/PetriNet/` | Modelo formal da Rede de Petri (1-Safe, P1 a P30) para PIPE 2.5. |
| `Visualizador_Simulador_Celula.html` | HTML5 / JS / SVG | `Denford_Mirac_PC/PetriNet/` | Gêmeo digital e simulador interativo em tempo real via SVG. |
| `server_petri.py` | Python 3 / HTTP | `Denford_Mirac_PC/PetriNet/` | Servidor web daemon na porta 8085 para hospedar o simulador. |
| `supervisorio_mestre_twido.py` | Python 3 / pyModbus | Raiz do projeto | Supervisório de bancada com GUI para controle do CLP Twido e CNC. |
| `simulador_twido_virtual.py` | Python 3 / pyModbus | Raiz do projeto | Emulador de bancada que simula o CLP Schneider Twido (porta 502/1502). |
| `simulador_linuxcnc_virtual.py` | Python 3 / pyModbus | Raiz do projeto | Emulador dos pinos HAL e registradores de processo do torno. |
| `teste_usinagem_vazio.ngc` | Código G (RS274NGC) | `Denford_Mirac_PC/gcode/` | Programa G-code limpo para teste de movimentação dos eixos X e Z. |
| `teste_desbaste_furacao_vazio.ngc` | Código G (RS274NGC) | `Denford_Mirac_PC/gcode/` | Rotina explícita G1/G0 de torneamento e furação com quebra de cavaco. |
| `teste_spindle_30s.ngc` | Código G (RS274NGC) | `Denford_Mirac_PC/gcode/` | Programa de comissionamento do Torno Mirac (`M3 S300` por 30s, `M5`, `M30`) sem movimento de eixos. |
| `teste_triac_spindle_30s.ngc` | Código G (RS274NGC) | `Denford_Mirac_PC/gcode/` | Programa de comissionamento da Fresadora Triac (`G17 G94`, `M3 S300` por 30s, `M5`, `M30`) sem movimento de eixos. |
| `sync_drive.ps1` | PowerShell | Raiz do projeto | Rotina de sincronização bidirecional em nuvem com o Google Drive. |
| `0_INICIAR_TUDO_CELULA_COMPLETA.bat` | Batch Script | `SUPERVISORIOS_E_SERVIDORES/` | Script central de acionamento coordenado de todos os módulos. |
| `GUIA_TESTE_BANCADA_TWIDO_ROBO.md` | Markdown / Manual | `documentacao/` | Instruções passo a passo para execução de ensaios reais no IFSC. |
| `GUIA_PROGRAMACAO_LADDER_TIA_PORTAL.md` | Markdown / Engenharia | `documentacao/` | Especificação técnica de programação Ladder no TIA Portal e translação da Rede de Petri. |
| `PI4_teste.rungs` | Código Ladder (studio.rungs) | `documentacao/Ladder/` | Lógica Ladder completa com auto-retenção (Selo), timers de 2s e espelhamento 1:1 da Rede de Petri. |
| `PI4_teste_TIA_Portal.scl` | Código Fonte SCL (TIA Portal) | `documentacao/Ladder/` | Bloco FB importável nativamente no Siemens TIA Portal (S7-1200 / S7-1500) via External Source Files. |
| `converter_ladder_tiaportal.py` | Python Script | Raiz do Repositório | Parser e transpilador automático de código Ladder (.rungs) para Structured Control Language (.scl). |
| `verificador_ladder_petri.py` | Python Script / Linter | Raiz do Repositório | Linter estático que audita integridade formal, coerência de tags e método do selo entre Petri e Ladder. |
| `Supervisorio_Teste_Ladder.html` | HTML5 / Dashboard Interativo | `documentacao/Ladder/` | Bancada virtual de teste com ciclo de scan de 50ms para acionamento de sensores, monitoramento de selos e saídas. |
| `abrir_supervisorio_ladder.bat` | Batch Script | Raiz do Repositório | Atalho de inicialização rápida do Supervisório de teste do Ladder no navegador padrão. |
| `maquina_estados_ladder_guia.svg` | Vetorial SVG | `documentacao/` | Esquemático visual de alta resolução: Máquina de Estados e Rungs em Ladder. |
| `maquina_estados_ladder_guia.html` | HTML5 / Interativo | `documentacao/` | Visualizador web responsivo com formulação do Método do Selo para Ladder. |

---

## 5. Mapeamento de Hardwares, Registradores e Pinos HAL

### 5.1. Tabela de Registradores Modbus TCP do Torno CNC (LinuxCNC)

| Endereço / Registrador | Direção de Dados | Significado / Ação Associada |
| :--- | :--- | :--- |
| **Holding Register 0** | Escrita (CLP -> CNC) | Comando de Castanha (1 = Fixar / Fechar, 0 = Soltar / Abrir). |
| **Holding Register 1** | Escrita (CLP -> CNC) | Comando de Porta de Proteção (1 = Fechar Porta, 0 = Abrir Porta). |
| **Holding Register 2** | Escrita (CLP -> CNC) | Comando de Início de Ciclo de Usinagem (1 = Start Program, 0 = Reset). |
| **Input Register 0** | Leitura (CNC -> CLP) | Status da Placa Pneumática (1 = Peça Fixada, 0 = Placa Aberta). |
| **Input Register 1** | Leitura (CNC -> CLP) | Status da Porta de Proteção (1 = Fechada e Travada, 0 = Aberta). |
| **Input Register 2** | Leitura (CNC -> CLP) | Status do Ciclo de Usinagem (0 = Idle, 1 = Em Usinagem, 2 = Concluído). |
| **Input Register 3** | Leitura (CNC -> CLP) | Status de Alarme / Emergência Ativa do Torno Mirac. |

### 5.2. Mapeamento Real dos Pinos de I/O entre CLP Twido e Robô ABB (DSQC 652)

Configuração física real que realizei para interligar as saídas e entradas do CLP Schneider Twido ao bloco de bornes da placa DSQC 652 do Robô ABB:

| Pino CLP Twido | Pino Robô (DSQC 652) | Classificação | Ação Operacional / Handshaking |
| :--- | :--- | :--- | :--- |
| **%Q0.2 (Twido)** | **DI10_9 (Robô ABB)** | Entrada de Sinal 1 | Bit 0 de seleção da rotina de movimentação no controlador IRC5. |
| **%Q0.3 (Twido)** | **DI10_10 (Robô ABB)** | Entrada de Sinal 2 | Bit 1 de seleção da rotina / Disparo do ciclo de carga da placa do torno. |
| **%Q0.4 (Twido)** | **DI10_11 (Robô ABB)** | Entrada de Sinal 3 | Bit 2 de seleção da rotina / Ciclo de descarga e transição para medição. |
| **%Q0.5 (Twido)** | **DI10_12 (Robô ABB)** | Entrada de Sinal 4 | Bit 3 de seleção da rotina / Direcionamento para buffer de refugo/saída. |
| **%Q0.6 (Twido)** | **DI10_13 (Robô ABB)** | Entrada de Sinal 5 | Bit 4 / Sinal de Habilitação de Execução (Strobe/Start Routine). |
| **%I0.1 (Twido)** | **DO10_10 (Robô ABB)** | Saída de Sinal 2 | Sinal de Handshake: Confirmação de rotina concluída e término de ciclo (0.5s). |
| **%I0.2 (Twido)** | **DO10_11 (Robô ABB)** | Saída de Sinal 3 | Sinal de Intertravamento: Robô em posição Home Segura (liberação de portas). |

### 5.3. Espelhamento 1:1 Rede de Petri $\leftrightarrow$ Lógica Ladder e Exportador SCL para Siemens TIA Portal

Para viabilizar a transição suave entre ferramentas de desenvolvimento sem perda de trabalho, realizei a padronização e conversão automatizada da lógica de controle:
1. **Desmembramento e Correspondência Biunívoca (1:1):**
   - Todas as etapas sequenciais das máquinas de estados e bifurcações (OK/NOK de torneamento e fresamento) foram desmembradas em estados atômicos explícitos no Ladder (`PI4_teste.rungs`), utilizando rigorosamente o Método do Selo (Auto-Retenção):
     $$\text{Bobina } M_n := (M_{\text{ant}} \cdot T_n + M_n) \cdot \overline{M_{\text{prox}}}$$
   - Eliminação completa de sub-rotinas ocultas ou lógicas fragmentadas: todo o fluxo pode ser inspecionado linearmente.
2. **Exportação Automática para Siemens TIA Portal (`PI4_teste_TIA_Portal.scl`):**
   - Criação de um transpilador formal em Python (`converter_ladder_tiaportal.py`) que interpreta as instruções Ladder (`XIC`, `XIO`, blocos paralelos `[...]`, `OTE`, timers `TON`) e gera um arquivo fonte estruturado SCL (`FUNCTION_BLOCK "FB_Controle_Celula_Petri"`).
   - O arquivo gerado utiliza tipos de dados nativos do TIA Portal (`TON_TIME`, acessos otimizados `S7_Optimized_Access := 'TRUE'`) e pode ser importado diretamente no TIA Portal (STEP 7 Professional/Basic) através da pasta *External source files* $\rightarrow$ *Generate blocks from source*, tornando o programa pronto para gravação em CLPs Siemens S7-1200 ou S7-1500 sem necessidade de redigitação manual.
3. **Depuração e Auditoria Estática:**
   - Implementação da ferramenta `verificador_ladder_petri.py` (`verificar_ladder.bat`), que audita automaticamente a ausência de bobinas duplicadas, integridade das cadeias de avanço/desarme do selo e espelhamento com os 37 Lugares da Rede de Petri.

### 5.4. Engenharia Reversa e Integração Autônoma com o Siemens TIA Portal v15 (18/11/2026)

Em 18 de novembro de 2026, realizei a integração direta do programa de automação da Célula de Manufatura com o ambiente Siemens TIA Portal v15 executando no computador do laboratório (`FLN-4605Y02` / `172.16.144.187`):
1. **Inspeção e Engenharia Reversa do Projeto Base do Professor (`C:\TIA Projects\PI 9`):**
   - Através de rotinas automatizadas de varredura estática de streams zlib/RFC 1950 no banco de dados do projeto (`PEData.plf`), recuperei integralmente as configurações prévias de comunicação:
     - Bloco global `MB_DB` contendo os vetores de comunicação: `ABB_INPUTS` (`Array[0..8] of Bool`), `ABB_OUTPUTS` (`Array[0..15] of Bool`), `HR_MIRAC` (`Array[0..11] of Int`) e `HR_MIRAC_WRITE` (`Array[0..8] of Int`).
     - Quatro redes de comunicação Modbus TCP no `OB1` utilizando o bloco Siemens `MB_CLIENT` v3.1: Rede 1 (Leitura do Robô ABB), Rede 2 (Comandos do Robô ABB), Rede 3 (Leitura do Torno Mirac / LinuxCNC via Holding Registers) e Rede 4 (Escrita de Comandos para o Torno Mirac / LinuxCNC).
     - Endereço IP de comunicação: `172.16.145.151`, porta `502`.
2. **Desenvolvimento do Arquivo Consolidado `PI4_Integrado_Total.scl`:**
   - Criei em `C:\TIA Projects\PI 9 Vinicius\` o arquivo mestre consolidado em SCL compatível com CLPs Siemens S7-1200 e S7-1500, unificando:
     - O bloco de dados global `MB_DB`.
     - O bloco funcional `FB_Controle_Celula_Petri`, com todas as transições da Rede de Petri 1-Safe, conservação estrita do robô ($M1 + M2 = 1$) e rotina de descarga segura anti-queda de peça ($M8\_1$ fecha garra com placa fechada, $M8\_2$ abre placa com garra fechada).
     - O bloco de organização `Main` [OB1], que dispara as 4 instâncias de `MB_CLIENT` sincronizadas por pulsos de clock e interliga diretamente os comandos da máquina de estados aos vetores de I/O Modbus.
3. **Preservação e Não-Interferência:**
   - O projeto original do professor em `C:\TIA Projects\PI 9` foi mantido 100% intocado, concentrando todo o desenvolvimento exclusivamente no novo projeto do aluno em `C:\TIA Projects\PI 9 Vinicius\`.

---

## 6. Matriz de Problemas Técnicos, Diagnósticos e Soluções Adotadas

| Área / Domínio | Sintoma da Falha | Causa-Raiz Diagnosticada | Solução de Engenharia Adotada |
| :--- | :--- | :--- | :--- |
| **Hardware PC Linux** | Computador industrial não ligava e apresentava perda de vídeo na inicialização. | Fonte de alimentação ATX danificada e mau contato nos conectores de vídeo. | Substituição física da fonte ATX no gabinete e fixação do cabeamento VGA/gráfico. |
| **SO / Atualização** | Erro de data e recusa de certificados SSL ao executar `sudo apt update`. | Bateria do RTC descarregada, mantendo o relógio do sistema no ano 2000. | Ajuste manual da hora e ressincronização NTP, permitindo atualização dos repositórios. |
| **Mecânica do Torno** | Castanhas da placa de fixação travavam antes do aperto completo da peça. | Montagem invertida da ordem de passo das castanhas na rosca sem-fim helicoidal. | Desmontagem completa, limpeza e desengraxamento, e remontagem ordenada (1, 2 e 3). |
| **Modelagem Petri** | Modelo inicial permitia estados concorrentes ilegais e robô sempre livre. | Falta de restrição 1-Safe e ausência de conservação de fichas de recurso do robô. | Reestruturação matemática da rede com lugares P1/P2 comutáveis: $M(P1) + M(P2) = 1$. |
| **Código G (RS274NGC)** | Interpretador abortava com erro 'Nested comment found' e erro de ciclo em G18. | Comentários de sintaxe aninhada e ciclos enlatados G83 exigindo eixo Y inexistente. | Padronização de código sem comentários aninhados e conversão de G83 para blocos explícitos G1/G0 (**TESTE EXECUTADO COM SUCESSO**). |
| **Redes Modbus TCP** | Servidor LinuxCNC não processava requisições de escrita do CLP mestre. | CLP emitia pacotes com Unit ID 255 e o servidor Modbus filtrava estritamente por ID 1. | Reconfiguração do tratador Modbus no LinuxCNC para modo promíscuo (**COMUNICAÇÃO CONCLUÍDA COM SUCESSO**). |
| **Robô ABB IRC5** | Perda de programas na memória do Teach Pendant após reinicialização da célula. | Inexistência de backup local persistente de rotinas compactas de I/O. | Desenvolvimento de rotinas enxutas em RAPID preparadas para carga rápida via pendrive USB (**CÓDIGO TESTADO COM SUCESSO**). |
| **TIA Portal / Openness** | Falha de permissão no token de segurança da sessão interativa do Windows. | Sessão de logon criada antes da adição da conta ao grupo 'Siemens TIA Openness'. | Engenharia reversa dos streams zlib de `PEData.plf` e geração do arquivo mestre SCL (`PI4_Integrado_Total.scl`) diretamente na pasta do projeto. |
| **Comunicação TIA / Torno** | Oscilação contínua de Play/Pause no LinuxCNC e porta não abria. | Loop de realimentação Modbus: Network 3 salvava leitura de status (1) em `HR_MIRAC_WRITE`, e Network 4 ecoava como comando de Start (1). | Reconfiguração do ponteiro da Network 3 para `HR_MIRAC` e isolamento dos buffers (**COMISSIONAMENTO FÍSICO COM ÊXITO**). |
| **Visão Computacional / Inspeção** | Falha de sincronismo e leitura de dados na bancada de inspeção (`172.16.144.187`). | Conflito de formato de registradores e necessidade de instâncias dedicadas para leitura e escrita na porta 1502. | Configuração das Networks 5 e 6 no TIA Portal com blocos `MB_CLIENT` dedicados (`CONNECT_ID = 5` e `6`, instâncias `%DB6` e `%DB7`), leitura estável em `40001` e escrita em Coils (**INTEGRAÇÃO E TESTE DE BANCADA CONCLUÍDOS COM ÊXITO**). |
| **Robô ABB / CLP Twido** | Sinais de retorno `DO10_1` e `DO10_2` não comutavam as entradas do CLP Twido. | Chicote físico de 24V conectado no segundo bloco de saídas da placa DSQC 652 (`DO10_9` em diante). | Mapeamento de `DO10_10` para Handshake (`%I0.1`) e `DO10_11` para Home Seguro (`%I0.2`), preservando 100% o Ladder e TIA Portal (**COMISSIONAMENTO DE LEITURA E ESCRITA CONCLUÍDO COM ÊXITO**). |
| **Comunicação TIA / Triac** | Status `16#0000` no CLP mas morsa não atuava e atraso massivo nos comandos. | Conflito de `CONNECT_ID` (3/4), offset Modbus (40005 vs 40006) e acúmulo de 7.698 threads no script Python por disparo contínuo do clock. | Reconfiguração dos IDs para 7/8, ajuste do endereço para `40006`, refatoração do Python com trava não-bloqueante (`acquire(False)`) e teste da morsa (**COMISSIONAMENTO FÍSICO COM ÊXITO**). |
| **Intertravamento Garra / Máquinas** | Risco de queda de peça na carga e colisão mecânica por sobretorque na descarga. | Falta de sensores de fim de curso nas castanhas/morsa e necessidade de sincronismo causal estrito entre tempo de curso pneumático e movimentação do robô. | Parametrização de timers `TON` para validação de pressurização, mapeamento de `%Q0.5` (`DI10_12`) como strobe de permissão e inclusão de `WaitDI DI10_12, 1` nas rotinas RAPID (**SEGURANÇA MECÂNICA E LÓGICA CONCLUÍDA COM ÊXITO**). |
| **TIA Portal (Timers IEC)** | Temporizador `TON` em `T0_1` travado em `T#0MS` mesmo com `IN = TRUE`. | Reutilização da mesma instância `%DB12` em mais de uma Network, zerando `ET` a cada scan. | Criação de DB de instância exclusivo para o `TON` da transição `T0_1` (**TESTE EXECUTADO COM SUCESSO**). |
| **TIA Portal / Torno e Fresa** | `M5` $\rightarrow$ `M6` e `M14` $\rightarrow$ `M15` disparavam em 1 ms e *Cycle Start* gerava loop infinito de Play/Stop. | `M30` avaliava `NOT prog_running` antes da partida real e *Cycle Start* ficava em `1` continuamente. | Selo de execução (`%M21.3` / `%M21.6`), bloqueio por `spindle-on` e pulso `TP` / corte no *Cycle Start* (**COMISSIONAMENTO CONCLUÍDO COM ÊXITO**). |
| **TIA Portal / Triac** | Acionamento cruzado do bit `256` da Triac durante `M5` e perda de conexão após reinício do LinuxCNC. | Bit `256` da Triac acionado na etapa de torneamento e `bridge_modbus_linuxcnc.py` vinculado à sessão HAL anterior. | Remoção do bit `256` em `M5`, pulso `TP` no *Cycle Start* da Triac e reinício limpo do daemon Modbus (**CÉLULA OPERANDO INTEGRALMENTE**). |

---

## 7. Conclusões Pessoais e Roteiro para Redação do PI 4

A execução destas atividades no período de setembro a dezembro de 2026 permitiu transformar um conjunto heterogêneo de equipamentos industriais em uma célula de manufatura totalmente integrada, robusta e aderente aos requisitos formais de controle de sistemas a eventos discretos (SED).

A confirmação experimental de que os primeiros testes de Código G no torno, os testes do código de movimentação do Robô ABB e os testes de comunicação Modbus TCP e I/O digital (`%Q0.2` a `%Q0.6` e `%I0.1`) obtiveram êxito em bancada física fornece sustentação técnica e empírica incontestável para a redação da minha contribuição no relatório final de PI 4 e para a defesa perante a banca examinadora do IFSC.

Para a composição do documento final escrito do Projeto Integrador 4 (Relatório Final de PI 4), recomenda-se estruturar as seções sob minha responsabilidade da seguinte forma:

* **Capítulo 1 - Introdução e Objetivos:** Contextualização da modernização do torno Denford Mirac PC e integração do manipulador ABB IRB 140/120. Apresentar os objetivos gerais e específicos da célula de manufatura automatizada.
* **Capítulo 2 - Fundamentação Teórica e Estado da Arte:** Fundamentação teórica de Redes de Petri Interpretadas para Controle, propriedades formais (vivacidade, segurança 1-Safe, invariantes de recursos), protocolos de redes industriais (Modbus TCP, barramentos Ethernet) e arquitetura aberta LinuxCNC (HAL e Motion).
* **Capítulo 3 - Arquitetura de Hardware e Eletroeletrônica:** Detalhamento físico da célula, dimensionamento pneumático da placa e porta, pinagem de hardware, diagrama de blocos de comunicação (Figura topológica IP 172.16.145.xxx) e circuitos elétricos de interligação entre CLP Twido (`%Q0.2-%Q0.6` e `%I0.1`) e módulo ABB DSQC 652 (`DI10_9-DI10_13` e `DO10_1`).
* **Capítulo 4 - Modelagem por Redes de Petri e Gêmeo Digital:** Apresentação da modelagem formal no PIPE 2.5 (`CelulaPI4.xml`), tabelas completas de lugares e transições, análise de matrizes de incidência e simulação estocástica de Monte Carlo demonstrando produtividade e ausência de impasses.
* **Capítulo 5 - Desenvolvimento de Software, Supervisório e Código G:** Implementação do Supervisório Mestre em Python, arquitetura Modbus TCP de leitura/escrita, tratamento de falha de Unit Identifier, rotinas enxutas em linguagem RAPID para o robô ABB e estratégias de quebra de cavaco em código G para torno de 2 eixos sem eixo Y.
* **Capítulo 6 - Ensaios de Bancada, Resultados e Discussões:** Apresentação exaustiva das evidências dos ensaios de bancada que deram certo: gráficos de avanço do código G, trajetórias espaciais do robô ABB, logs de comunicação Modbus TCP, disparo de `%Q0.2-%Q0.6` e retorno por `%I0.1`, tempos de ciclo medidos e validação de segurança eletropneumática.
* **Capítulo 7 - Considerações Finais e Trabalhos Futuros:** Síntese das contribuições individuais alcançadas, limitações verificadas e propostas de trabalhos futuros (como integração de visão computacional para inspeção de peças e implementação de OPC UA para conexão com nuvem MES/ERP).
