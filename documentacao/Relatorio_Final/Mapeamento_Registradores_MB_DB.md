# Mapeamento Completo dos Registradores e Bits Modbus TCP — Bloco Global `MB_DB [DB2]`

**Projeto TIA Portal:** `PI 9 Vinicius` — `MESTRE [CPU 1214C DC/DC/DC]`  
**Bloco:** `MB_DB [DB2]` (Comunicação Modbus TCP da Célula de Manufatura Integrada — IFSC)

---

## 1. Visão Geral do Bloco `MB_DB [DB2]`

| Variável no `MB_DB` | Tipo de Dados | Offset (DB2) | Direção | IP : Porta Remota | End. Modbus / Len | `CONNECT_ID` | Subsistema |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| `ABB_INPUTS` | `Array[0..12] of Bool` | `0.0` | Leitura (Robô/Twido $\rightarrow$ CLP) | `172.16.145.150 : 502` | Addr `1` / Len `9..13` | `1` | CLP Twido / Robô ABB (`%I0.0..%I0.12`) |
| `ABB_OUTPUTS` | `Array[0..15] of Bool` | `2.0` | Escrita (CLP $\rightarrow$ Robô/Twido) | `172.16.145.150 : 502` | Addr `1` / Len `16` | `1` / `2` | CLP Twido / Robô ABB (`%Q0.0..%Q0.15`) |
| `HR_MIRAC` | `Array[0..11] of Int` | `4.0` | Leitura (Mirac $\rightarrow$ CLP) | `172.16.145.141 : 1502` | `40001` / Len `12` | `2` / `3` | Torno CNC Denford Mirac (`linuxcnc_modbus_slave.py`) |
| `HR_MIRAC_WRITE` | `Array[0..11] of Int` | `28.0` | Escrita (CLP $\rightarrow$ Mirac) | `172.16.145.141 : 1502` | `40011` (`HR10`) / Len `1` | `2` / `4` | Torno CNC Denford Mirac (Comandos) |
| `HR_INSP` | `Array[0..1] of Int` | `52.0` | Leitura (Visão $\rightarrow$ CLP) | `172.16.144.187 : 1502` | `40001` / Len `2` | `5` | Sistema de Visão Computacional (OpenCV/Python) |
| `HR_TRIAC` | `Array[0..11] of Int` | `56.0` | Leitura (Triac $\rightarrow$ CLP) | `172.16.145.201 : 5020` | `40001` / Len `8` | `7` | Fresadora CNC Denford Triac (`bridge_modbus_linuxcnc.py`) |
| `HR_TRIAC_WRITE` | `Array[0..11] of Int` | `80.0` | Escrita (CLP $\rightarrow$ Triac) | `172.16.145.201 : 5020` | `40006` (`HR5`) / Len `1` | `8` | Fresadora CNC Denford Triac (Comandos) |

---

## 2. Robô ABB IRB 140 / CLP Twido (`ABB_INPUTS` e `ABB_OUTPUTS`)

### 2.1. `ABB_INPUTS : Array[0..12] of Bool` (Offset `0.0`)

| Índice / Endereço DB2 | Entrada CLP Twido | Saída DSQC 652 (ABB) | Tag no Ladder (TIA Portal) | Estado Ativo (`1`) | Função na Célula |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `ABB_INPUTS[0]` (`DBX0.0`) | `%I0.0` | `DO10_9` | — *(Reserva / Auxiliar)* | Nível 24V em `DO10_9` | Entrada digital 0 do Twido ligada ao pino `DO10_9` da placa DSQC 652 (reserva operacional). |
| `ABB_INPUTS[1]` (`DBX0.1`) | `%I0.1` | `DO10_10` | `Robo_Handshake_DO10_1` (`%M11.5`) | Pulso `0,5 s` ao fim da rotina | **Handshake (Fim de Ciclo):** confirma ao CLP Mestre o término da rotina executada pelo robô. |
| `ABB_INPUTS[2]` (`DBX0.2`) | `%I0.2` | `DO10_11` | `Robo_Em_Home_DO10_2` (`%M11.6`) | `1` = Robô em `pHome` | **Home Seguro:** confirma braço fora das máquinas, liberando fechamento de portas e disparo das câmeras. |
| `ABB_INPUTS[3..12]` (`DBX0.3..1.4`) | `%I0.3 .. %I0.12` | Não conectadas | — *(Reservado)* | — | Bits reservados no array de leitura do CLP Twido para expansões futuras. |

### 2.2. `ABB_OUTPUTS : Array[0..15] of Bool` (Offset `2.0`)

| Índice / Endereço DB2 | Saída CLP Twido | Entrada DSQC 652 (ABB) | Tag no Ladder (TIA Portal) | Peso / Tipo | Função na Célula |
| :--- | :---: | :---: | :--- | :---: | :--- |
| `ABB_OUTPUTS[0]` (`DBX2.0`) | `%Q0.0` | Não conectada | — *(Reserva)* | — | Bit 0 reservado (não utilizado). |
| `ABB_OUTPUTS[1]` (`DBX2.1`) | `%Q0.1` | Não conectada | — *(Reserva)* | — | Bit 1 reservado (não utilizado após adoção da multiplexação binária). |
| `ABB_OUTPUTS[2]` (`DBX2.2`) | `%Q0.2` | `DI10_9` | `Out_Robo_Bit0_Q0_2` (`%M14.4`) | Bit 0 (Peso $2^0 = 1$) | Bit menos significativo (LSB) da seleção binária de rotina RAPID (`1` a `7`). |
| `ABB_OUTPUTS[3]` (`DBX2.3`) | `%Q0.3` | `DI10_10` | `Out_Robo_Bit1_Q0_3` (`%M14.5`) | Bit 1 (Peso $2^1 = 2$) | Bit intermediário da seleção binária de rotina RAPID (`1` a `7`). |
| `ABB_OUTPUTS[4]` (`DBX2.4`) | `%Q0.4` | `DI10_11` | `Out_Robo_Bit2_Q0_4` (`%M14.6`) | Bit 2 (Peso $2^2 = 4$) | Bit mais significativo (MSB) da seleção binária de rotina RAPID (`1` a `7`). |
| `ABB_OUTPUTS[5]` (`DBX2.5`) | `%Q0.5` | `DI10_12` | `Out_Robo_Bit3_Q0_5` (`%M14.7`) | Strobe de Permissão | **Permissão de Avanço/Soltura (`WaitDI DI10_12, 1`):** liberado somente após conclusão dos timers `TON` de castanha/morsa. |
| `ABB_OUTPUTS[6]` (`DBX2.6`) | `%Q0.6` | `DI10_13` | `Out_Robo_Start_Q0_6` (`%M15.0`) | Start / Strobe | **Habilitação / Start de Rotina:** dispara a rotina selecionada pelos bits `[2..4]` (ativo enquanto `M2 = 1`). |
| `ABB_OUTPUTS[7..15]` (`DBX2.7..3.7`) | `%Q0.7 .. %Q0.15` | Não conectadas | — *(Reservado)* | — | Saídas digitais reservas do CLP Twido para expansões futuras. |

### 2.3. Tabela da Verdade — Seleção Binária de Rotinas (`ABB_OUTPUTS[4..2]`)

| Código (`nRotina`) | `ABB_OUTPUTS[4]` (`DI10_11`) | `ABB_OUTPUTS[3]` (`DI10_10`) | `ABB_OUTPUTS[2]` (`DI10_9`) | Rotina RAPID | Trajetória / Estados na Rede de Petri |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **1** (`001`) | `0` | `0` | `1` | `rRotina1_CargaTorno` | Alimentador de entrada $\rightarrow$ Placa do Torno Mirac (`P0 -> P4`) |
| **2** (`010`) | `0` | `1` | `0` | `rRotina2_TornoParaInsp1` | Placa do Torno Mirac $\rightarrow$ Bancada de Inspeção 1 OpenCV (`P6 -> P8 -> P9`) |
| **3** (`011`) | `0` | `1` | `1` | `rRotina3_DescarteSucata1` | Bancada de Inspeção 1 $\rightarrow$ Caixa de Sucata 1 (`P9 -> P10 -> P11`) |
| **4** (`100`) | `1` | `0` | `0` | `rRotina4_CargaFresa` | Bancada de Inspeção 1 $\rightarrow$ Morsa da Fresadora Triac (`P9 -> P13`) |
| **5** (`101`) | `1` | `0` | `1` | `rRotina5_FresaParaInsp2` | Morsa da Fresadora Triac $\rightarrow$ Bancada de Inspeção 2 OpenCV (`P15 -> P17 -> P18`) |
| **6** (`110`) | `1` | `1` | `0` | `rRotina6_PaletizarFinal` | Bancada de Inspeção 2 $\rightarrow$ Palete de Peças Aprovadas (`P18 -> P19 -> P20`) |
| **7** (`111`) | `1` | `1` | `1` | `rRotina7_DescarteSucata2` | Bancada de Inspeção 2 $\rightarrow$ Caixa de Sucata 2 (`P18 -> P21 -> P22`) |

---

## 3. Torno CNC Denford Mirac PC (`HR_MIRAC` e `HR_MIRAC_WRITE`)

### 3.1. `HR_MIRAC : Array[0..11] of Int` (Offset `4.0` — `40001..40012`)

| Índice no `MB_DB` | End. Modbus | Variável (`linuxcnc_modbus_slave.py`) | Tipo / Escala | Sinal HAL / Origem | Descrição Funcional |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `HR_MIRAC[0]` | `40001` (`HR0`) | `status_word` | Bitmask (16 bits) | HAL + `halui` | Palavra de status operacional do LinuxCNC *(ver Tabela 3.2)*. |
| `HR_MIRAC[1]` | `40002` (`HR1`) | `rpm_cmd` | `Int` (RPM) | `spindle-cmd-rpm-abs` | Rotação comandada no G-code (`S...`). |
| `HR_MIRAC[2]` | `40003` (`HR2`) | `rpm_real` | `Int` (RPM) | `spindle-rpm-real` | Rotação real medida pelo encoder óptico do fuso. |
| `HR_MIRAC[3]` | `40004` (`HR3`) | `ferramenta_atual` | `Int` (`1..8`) | `ferramenta-atual` | Posição atual indexada na torre porta-ferramentas. |
| `HR_MIRAC[4]` | `40005` (`HR4`) | `linha_programa` | `Int` | `motion.program-line` | Linha atual do código G em execução. |
| `HR_MIRAC[5]` | `40006` (`HR5`) | `pos_x * 100` | `Int` ($\div 100$ mm) | `xpos-fb * 100` | Coordenada real do eixo X em centésimos de mm. |
| `HR_MIRAC[6]` | `40007` (`HR6`) | `pos_z * 100` | `Int` ($\div 100$ mm) | `zpos-fb * 100` | Coordenada real do eixo Z em centésimos de mm. |
| `HR_MIRAC[7]` | `40008` (`HR7`) | `sensors_word` | Bitmask (16 bits) | HAL (sensores) | Palavra de sensores físicos da cabine, castanha e torre *(ver Tabela 3.3)*. |
| `HR_MIRAC[8]` | `40009` (`HR8`) | `last_echo` | `Int` | Memória servidor | Eco de confirmação do último comando recebido em `HR10`. |
| `HR_MIRAC[9..11]` | `40010..40012` | — *(Reservado)* | `Int` (`0`) | — | Registradores livres reservados no buffer de leitura. |

### 3.2. Bits de `HR_MIRAC[0]` (`status_word` / `40001`)

| Bit (Slice TIA) | Peso | Sinal HAL / LinuxCNC | Significado quando `1` (TRUE) | Significado quando `0` (FALSE) | Uso no Ladder |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `HR_MIRAC[0].%X0` | `1` | `estop-out` | Emergência OK / Desarmada | Emergência acionada | Intertravamento de segurança do torno |
| `HR_MIRAC[0].%X1` | `2` | `halui.program.is-running` | Programa G-code em execução | Repouso / Fim `M30` | Combinado com selo `Torno_em_execucao` (`%M21.3`) |
| `HR_MIRAC[0].%X2` | `4` | `spindle-on` | Fuso girando | Fuso parado | Confirmação de parada antes do `M30` |
| `HR_MIRAC[0].%X3` | `8` | `halui.program.is-paused` | Programa pausado | Execução normal | Diagnóstico de pausa |
| `HR_MIRAC[0].%X4` | `16` | `halui.mode.is-auto` | Modo Automático (`AUTO`) ativo | Modo Manual (`JOG`) ou `MDI` | Prontidão para `Cycle Start` |
| `HR_MIRAC[0].%X5..%X15` | `32..32768` | — *(Reservado)* | — | Sempre `0` | Não utilizados |

### 3.3. Bits de `HR_MIRAC[7]` (`sensors_word` / `40008`)

| Bit (Slice TIA) | Peso | Sinal HAL / LinuxCNC | Sensor Físico | Condição quando `1` (TRUE) | Uso na Célula |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `HR_MIRAC[7].%X0` | `1` | `porta-aberta` | Fim de curso porta recuada | Porta 100% aberta | Libera entrada do robô ABB |
| `HR_MIRAC[7].%X1` | `2` | `porta-fechada` | Fim de curso porta avançada | Porta 100% fechada | Libera início do torneamento |
| `HR_MIRAC[7].%X2` | `4` | `castanha-aberta` | Pressostato / FC placa solta | Castanhas abertas | Feedback de abertura da placa |
| `HR_MIRAC[7].%X3` | `8` | `castanha-fechada` | Pressostato / FC placa travada | Castanhas fechadas (peça presa) | Feedback de fixação da placa |
| `HR_MIRAC[7].%X4` | `16` | `clp-ok` | Watchdog CLP interno | Comunicação CLP interno ativa | Saúde do hardware |
| `HR_MIRAC[7].%X5` | `32` | `ferramenta-encaixada` | Sensor indutivo trava torre | Torre indexada e travada | Segurança mecânica |
| `HR_MIRAC[7].%X6..%X15` | `64..32768` | — *(Reservado)* | — | Sempre `0` | Não utilizados |

### 3.4. `HR_MIRAC_WRITE : Array[0..11] of Int` (Offset `28.0` — `HR10` / `40011`)

| Bit (Slice TIA) | Peso | Ação no Servidor Python | Mapeamento HAL / LinuxCNC | Descrição da Ação no Torno |
| :--- | :---: | :--- | :--- | :--- |
| `HR_MIRAC_WRITE[0].%X0` | `1` | `exec_linuxcnc_cmd('run')` | `MODE_AUTO` + `AUTO_RUN` | **Cycle Start:** inicia execução do G-code (`Out_LinuxCNC_Torneamento_Start` via pulso `TP`). |
| `HR_MIRAC_WRITE[0].%X1` | `2` | `exec_linuxcnc_cmd('pause')` | `AUTO_PAUSE` | **Pausar:** congela avanço dos eixos X e Z. |
| `HR_MIRAC_WRITE[0].%X2` | `4` | `exec_linuxcnc_cmd('resume')` | `AUTO_RESUME` | **Retomar:** continua ciclo após pausa. |
| `HR_MIRAC_WRITE[0].%X3` | `8` | `exec_linuxcnc_cmd('abort')` | `abort()` | **Abortar:** interrompe G-code e desliga o fuso. |
| `HR_MIRAC_WRITE[0].%X4` | `16` | `send_plc_hardware_cmd(2)` | `wsum.0.offset = 2` (`0,3 s`) | **Abrir Porta Pneumática** (`Out_Torno_AbrePorta`). |
| `HR_MIRAC_WRITE[0].%X5` | `32` | `send_plc_hardware_cmd(4)` | `wsum.0.offset = 4` (`0,3 s`) | **Fechar Porta Pneumática** (`Out_Torno_FechaPorta`). |
| `HR_MIRAC_WRITE[0].%X6` | `64` | `send_plc_hardware_cmd(8)` | `wsum.0.offset = 8` (`0,3 s`) | **Abrir Castanhas** (`Out_Torno_AbreCastanha`). |
| `HR_MIRAC_WRITE[0].%X7` | `128` | `send_plc_hardware_cmd(16)` | `wsum.0.offset = 16` (`0,3 s`) | **Fechar Castanhas** (`Out_Torno_FechaCastanha`). |
| `HR_MIRAC_WRITE[0].%X8` | `256` | `exec_linuxcnc_cmd('estop_reset')` | `STATE_ESTOP_RESET` | **Reset E-Stop:** rearma circuito de emergência do CNC. |
| `HR_MIRAC_WRITE[0].%X9` | `512` | `exec_linuxcnc_cmd('machine_on')` | `STATE_ON` | **Ligar Máquina:** habilita acionamentos/servos (F2). |
| `HR_MIRAC_WRITE[0].%X10..%X15` | `1024..32768` | — *(Reservado)* | — | Bits reservados (não utilizados). |
| `HR_MIRAC_WRITE[1..11]` | — | — *(Buffer reservado)* | — | Demais posições do array no DB2 (não transmitidas quando `MB_DATA_LEN = 1`). |

---

## 4. Fresadora CNC Denford Triac (`HR_TRIAC` e `HR_TRIAC_WRITE`)

### 4.1. `HR_TRIAC : Array[0..11] of Int` (Offset `56.0` — `40001..40012`)

| Índice no `MB_DB` | End. Modbus | Variável (`bridge_modbus_linuxcnc.py`) | Tipo / Escala | Descrição Funcional |
| :--- | :---: | :--- | :---: | :--- |
| `HR_TRIAC[0]` | `40001` (`HR 1`) | Status Geral `W1` | Bitmask (16 bits) | Palavra de 16 bits dos sensores físicos e `prog_running` *(ver Tabela 4.2)*. |
| `HR_TRIAC[1]` | `40002` (`HR 2`) | RPM Real Medido | `Int` (RPM) | Rotação real do fuso medida pelo tacômetro/sensor. |
| `HR_TRIAC[2]` | `40003` (`HR 3`) | Estado do Spindle | `Int` (`0` ou `1`) | `1` = Spindle ligado / `0` = Spindle desligado. |
| `HR_TRIAC[3]` | `40004` (`HR 4`) | Ferramenta no Carrossel (`W4`) | `Int` (`1..8`) | Ferramenta atualmente apontada no carrossel. |
| `HR_TRIAC[4]` | `40005` (`HR 5`) | Eco de Comando (`W5`) | `Int` | Valor atual do comando executado no somador pneumático. |
| `HR_TRIAC[5]` | `40006` (`HR 6`) | Ferramenta Alvo (`W6`) | `Int` (`1..8`) | Ferramenta solicitada para a próxima troca automática. |
| `HR_TRIAC[6]` | `40007` (`HR 7`) | Setpoint de Rotação | `Int` (RPM) | Velocidade alvo configurada para o fuso. |
| `HR_TRIAC[7]` | `40008` (`HR 8`) | Segurança / E-Stop (`W8`) | `Int` (`0` ou `1`) | `0` = Circuito de Emergência OK / `1` = Emergência atuada. |
| `HR_TRIAC[8..11]` | `40009..40012` | — *(Reservado)* | `Int` (`0`) | Posições livres no DB2 (não lidas quando `MB_DATA_LEN = 8`). |

### 4.2. Bits de `HR_TRIAC[0]` (`Status Geral W1` / `40001`)

| Bit (Slice TIA) | Peso | Tag / Sinal HAL | Significado Físico na Triac (quando `= 1`) | Uso no Ladder |
| :--- | :---: | :--- | :--- | :--- |
| `HR_TRIAC[0].%X0` | `1` | `sts-port-aberta` | Porta da fresadora aberta | Libera entrada do robô ABB |
| `HR_TRIAC[0].%X1` | `2` | `sts-porta-fechada` | Porta da fresadora fechada | Intertravamento de segurança |
| `HR_TRIAC[0].%X2` | `4` | `sts-morca-abert` | Morsa pneumática aberta | Feedback de abertura da morsa |
| `HR_TRIAC[0].%X3` | `8` | `sts-morca-fechada` | Morsa pneumática fechada | Feedback de fixação da peça |
| `HR_TRIAC[0].%X4` | `16` | `sts-carrossel-homed` | Carrossel de ferramentas referenciado | Diagnóstico do trocador |
| `HR_TRIAC[0].%X5` | `32` | `sts-carrossel-pronto` | Carrossel pronto / posicionado | Prontidão do trocador |
| `HR_TRIAC[0].%X6` | `64` | `sts-carrossel-mov` | Carrossel em movimento de giro | Intertravamento de troca |
| `HR_TRIAC[0].%X7` | `128` | `sts-maquina-pronta` | Máquina pronta para operar | Prontidão geral da Triac |
| `HR_TRIAC[0].%X8` | `256` | `sts-sensor-ferramenta` | Sensor de presença de ferramenta acionado | Monitoramento do spindle |
| `HR_TRIAC[0].%X9` | `512` | `sts-trocador-ocupado` | Trocador automático de ferramentas em ciclo | Evita comandos concorrentes |
| `HR_TRIAC[0].%X10` | `1024` | `sts-falha-geral` | Alarme / falha geral ativa | Supervisão de alarmes |
| `HR_TRIAC[0].%X11` | `2048` | `sts-iniciar-processo` | Sinalização de início de ciclo (legado) | Compatibilidade legado |
| `HR_TRIAC[0].%X12` | `4096` | `prog_running` | **Usinagem em andamento** (`1` = G-code rodando; `0` = `M30`/repouso) | Selo `Fresadora_Em_Execucao` (`%M21.6`) na Network 10 |
| `HR_TRIAC[0].%X13..%X15` | `8192..32768` | — *(Reservado)* | — *(sempre `0`)* | Não utilizados |

### 4.3. `HR_TRIAC_WRITE : Array[0..11] of Int` (Offset `80.0` — `HR 5` / `40006`)

| Bit (Slice TIA) | Peso | Ação Executada na Triac | Duração do Pulso | Observação / Tag no Ladder |
| :--- | :---: | :--- | :---: | :--- |
| `HR_TRIAC_WRITE[0].%X0` | `1` | Abrir Porta | `2,0 s` | `Out_Fresa_AbrePorta` |
| `HR_TRIAC_WRITE[0].%X1` | `2` | Fechar Porta | `2,0 s` | `Out_Fresa_FechaPorta` |
| `HR_TRIAC_WRITE[0].%X2` | `4` | Abrir Morsa Pneumática | `4,5 s` | `Out_Fresa_AbreMorsa` (validado em bancada) |
| `HR_TRIAC_WRITE[0].%X3` | `8` | Fechar Morsa Pneumática | `4,5 s` | `Out_Fresa_FechaMorsa` (validado em bancada) |
| `HR_TRIAC_WRITE[0].%X4` | `16` | Limpeza Pneumática (Ar) | `1,5 s` | Jato de ar comprimido |
| `HR_TRIAC_WRITE[0].%X5` | `32` | Troca de Ferramenta | `1,5 s` | Troca para a ferramenta alvo em `HR 6` |
| `HR_TRIAC_WRITE[0].%X6` | `64` | Referenciar Carrossel (Home) | `1,5 s` | Referenciamento do carrossel |
| `HR_TRIAC_WRITE[0].%X7` | `128` | Reset de Falhas | `1,0 s` | Limpa falhas ativas |
| `HR_TRIAC_WRITE[0].%X8` | `256` | **Start Usinagem G-Code (`AUTO_RUN`)** | Pulso (`TP` no CLP) | `Out_LinuxCNC_Fresamento_Start` via pulso `TP` |
| `HR_TRIAC_WRITE[0].%X9..%X15` | `512..32768` | — *(Reservado)* | — | Bits reservados |
| `HR_TRIAC_WRITE[1..11]` | — | — *(Buffer reservado)* | — | Demais posições do array no DB2 |

---

## 5. Sistema de Visão Computacional / Inspeção (`HR_INSP` e Coils)

### 5.1. `HR_INSP : Array[0..1] of Int` (Offset `52.0` — `40001..40002`)

| Índice no `MB_DB` | End. Modbus | Variável (Python) | Valores Possíveis | Significado | Uso no Ladder (TIA Portal) |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `HR_INSP[0]` | `40001` (`HR0`) | `estado` (`FlowState`) | `1`, `2`, `3`, `4`, `5`, `6`, `99` | `1` = `AGUARDANDO_TORNO`<br>`2` = `INSPECIONANDO_TORNO`<br>`3` = `RESULTADO_TORNO`<br>`4` = `AGUARDANDO_FRESA`<br>`5` = `INSPECIONANDO_FRESA`<br>`6` = `RESULTADO_FRESA`<br>`99` = `FALHA` | Monitoramento do estado atual da estação de visão computacional. |
| `HR_INSP[1]` | `40002` (`HR1`) | `resultado` | `0`, `1`, `2` | `0` = Sem resultado / Em espera<br>`1` = Peça Aprovada (`OK`)<br>`2` = Peça Reprovada (`NOK`) | Em `M9`: `1` $\rightarrow$ `OK1` (`%M11.7`); `2` $\rightarrow$ `NOK1` (`%M12.0`).<br>Em `M18`: `1` $\rightarrow$ `OK2` (`%M12.1`); `2` $\rightarrow$ `NOK2` (`%M12.2`). |

### 5.2. Complemento: Coils de Comando para a Visão (Network 6 / Addr `1` / Len `4`)

| Endereço Coil | Nome no Servidor Python | Direção | Gatilho no Ladder | Condição de Disparo | Função |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `Coil 0` (Addr `1`) | `inspecao_torno` | CLP $\rightarrow$ Python | `Out_OpenCV_Trigger_Insp1` (`%M15.1`) | `M9 AND Robo_Em_Home_DO10_2` | Dispara inspeção dimensional pós-torno |
| `Coil 1` (Addr `2`) | `peca_removida` | CLP $\rightarrow$ Python | `Out_OpenCV_Peca_Removida` (`%M21.1`) | `M10 OR M13_1 OR M19 OR M21` | Avisa que o robô retirou a peça da bancada |
| `Coil 2` (Addr `3`) | `inspecao_fresa` | CLP $\rightarrow$ Python | `Out_OpenCV_Trigger_Insp2` (`%M15.2`) | `M18 AND Robo_Em_Home_DO10_2` | Dispara inspeção superior dos 4 furos pós-fresa |
| `Coil 3` (Addr `4`) | `reset_falha` | CLP $\rightarrow$ Python | `Botao_Reset_Rearme` | Rearme de segurança | Reseta estado `FALHA` (`99`) na visão |
