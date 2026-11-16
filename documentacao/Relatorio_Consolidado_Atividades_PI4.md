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
| **%I0.1 (Twido)** | **DO10_1 (Robô ABB)** | Saída de Sinal 1 | Sinal de Handshake: Confirmação de rotina concluída e robô em zona segura. |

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

---

## 7. Conclusões Pessoais e Roteiro para Redação do TCC / PI

A execução destas atividades no período de setembro a novembro de 2026 permitiu transformar um conjunto heterogêneo de equipamentos industriais em uma célula de manufatura totalmente integrada, robusta e aderente aos requisitos formais de controle de sistemas a eventos discretos (SED).

A confirmação experimental de que os primeiros testes de Código G no torno, os testes do código de movimentação do Robô ABB e os testes de comunicação Modbus TCP e I/O digital (`%Q0.2` a `%Q0.6` e `%I0.1`) obtiveram êxito em bancada física fornece sustentação técnica e empírica incontestável para a redação da minha contribuição na monografia final e para a defesa perante a banca examinadora do IFSC.

Para a composição do documento final escrito do Projeto Integrador (TCC / Relatório Final de PI 4), recomenda-se estruturar as seções sob minha responsabilidade da seguinte forma:

* **Capítulo 1 - Introdução e Objetivos:** Contextualização da modernização do torno Denford Mirac PC e integração do manipulador ABB IRB 140/120. Apresentar os objetivos gerais e específicos da célula de manufatura automatizada.
* **Capítulo 2 - Fundamentação Teórica e Estado da Arte:** Fundamentação teórica de Redes de Petri Interpretadas para Controle, propriedades formais (vivacidade, segurança 1-Safe, invariantes de recursos), protocolos de redes industriais (Modbus TCP, barramentos Ethernet) e arquitetura aberta LinuxCNC (HAL e Motion).
* **Capítulo 3 - Arquitetura de Hardware e Eletroeletrônica:** Detalhamento físico da célula, dimensionamento pneumático da placa e porta, pinagem de hardware, diagrama de blocos de comunicação (Figura topológica IP 172.16.145.xxx) e circuitos elétricos de interligação entre CLP Twido (`%Q0.2-%Q0.6` e `%I0.1`) e módulo ABB DSQC 652 (`DI10_9-DI10_13` e `DO10_1`).
* **Capítulo 4 - Modelagem por Redes de Petri e Gêmeo Digital:** Apresentação da modelagem formal no PIPE 2.5 (`CelulaPI4.xml`), tabelas completas de lugares e transições, análise de matrizes de incidência e simulação estocástica de Monte Carlo demonstrando produtividade e ausência de impasses.
* **Capítulo 5 - Desenvolvimento de Software, Supervisório e Código G:** Implementação do Supervisório Mestre em Python, arquitetura Modbus TCP de leitura/escrita, tratamento de falha de Unit Identifier, rotinas enxutas em linguagem RAPID para o robô ABB e estratégias de quebra de cavaco em código G para torno de 2 eixos sem eixo Y.
* **Capítulo 6 - Ensaios de Bancada, Resultados e Discussões:** Apresentação exaustiva das evidências dos ensaios de bancada que deram certo: gráficos de avanço do código G, trajetórias espaciais do robô ABB, logs de comunicação Modbus TCP, disparo de `%Q0.2-%Q0.6` e retorno por `%I0.1`, tempos de ciclo medidos e validação de segurança eletropneumática.
* **Capítulo 7 - Considerações Finais e Trabalhos Futuros:** Síntese das contribuições individuais alcançadas, limitações verificadas e propostas de trabalhos futuros (como integração de visão computacional para inspeção de peças e implementação de OPC UA para conexão com nuvem MES/ERP).
