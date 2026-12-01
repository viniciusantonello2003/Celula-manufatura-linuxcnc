# Manual de Integração Modbus TCP: Torno CNC Denford Mirac & CLP Siemens S7-1200
**Célula de Manufatura Integrada — IFSC Câmpus Florianópolis**  
**Autor:** Vinicius (Engenharia Mecatrônica — 10º Semestre)  
**Data da Última Atualização:** 24 de Novembro de 2026  
**Documento Técnico de Referência para TCC / Projeto Integrador 4**

---

## 1. Visão Geral da Arquitetura de Comunicação

O controle e supervisão do **Torno CNC Denford Mirac PC** pelo **CLP Siemens SIMATIC S7-1200 (CPU 1214C DC/DC/DC)** é realizado integralmente por barramento Ethernet industrial utilizando o protocolo **Modbus TCP**.

```text
+------------------------------------+                         +------------------------------------+
|         CLP SIEMENS S7-1200        |                         |         LINUXCNC TORNO MIRAC       |
|          IP: 172.16.145.151        |                         |          IP: 172.16.145.141        |
|                                    |                         |                                    |
| [Network 3 - MB_CLIENT_DB_2]       |      Modbus TCP         | [Servidor Python: Porta 1502]      |
|  - Modo 0 (Read Holding Regs)      | ----------------------> |  - Lê sinais HAL e sensores físicos |
|  - Endereço 40001 (12 regs)        |   (Status e Sensores)   |  - Atualiza HR0..HR8 continuamente |
|  - Grava em: "MB_DB".HR_MIRAC      |                         |                                    |
|                                    |                         |                                    |
| [Network 4 - MB_CLIENT_DB_3]       |      Modbus TCP         | [Tratador de Comandos HAL / wsum]  |
|  - Modo 1 (Write Holding Regs)     | ----------------------> |  - Lê HR10 (40011) a cada 100 ms   |
|  - Endereço 40011 (1 reg)          |   (Porta, Placa, Play)  |  - Dispara comandos pneumáticos    |
|  - Lê de: "MB_DB".HR_MIRAC_WRITE[0]|                         |  - Reseta HR10 para 0 (Handshake)  |
+------------------------------------+                         +------------------------------------+
```

### Parâmetros de Conexão:
* **Protocolo:** Modbus TCP (Camada de Aplicação sobre TCP/IP).
* **IP do Servidor (LinuxCNC / Torno Mirac):** `172.16.145.141`.
* **Porta de Comunicação:** `1502` *(padronizada para evitar conflitos de porta root no Linux)*.
* **IP do Cliente Mestre (Siemens S7-1200):** `172.16.145.151`.
* **Bloco de Dados Global no TIA Portal:** `MB_DB` (`DB2`).

---

## 2. Buffer de Leitura: Registradores do Torno (`"MB_DB".HR_MIRAC`)

A **Network 3** do `Main [OB1]` no TIA Portal executa o bloco `MB_CLIENT` parametrizado com:
* `MB_MODE = 0` (Leitura de Holding Registers — Função 03 Modbus).
* `MB_DATA_ADDR = 40001` (Início no registrador offset 0 da PDU).
* `MB_DATA_LEN = 12` (Leitura de 12 registradores consecutivos de 16 bits).
* `MB_DATA_PTR = "MB_DB".HR_MIRAC` (Armazenado a partir do Offset 4.0 do DB2).

### Tabela Mestra dos 12 Registradores de Leitura:

| Registrador no TIA Portal | Endereço Modbus | Nome da Variável no LinuxCNC | Tipo de Dado | Escala / Formato | Descrição Técnica e Aplicação na Célula |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **`HR_MIRAC[0]`** | **40001** | `status_word` | `Int` (Word) | Binário (`BIN`) | **Palavra de Estado Geral do CNC:** Informa se a máquina está energizada, se o programa está rodando ou pausado. |
| **`HR_MIRAC[1]`** | **40002** | `rpm_cmd` | `Int` | Decimal (`DEC`) | **RPM Comandado:** Velocidade de rotação programada no bloco G-code pelo comando `S...` (ex: `1200` RPM). |
| **`HR_MIRAC[2]`** | **40003** | `rpm_real` | `Int` | Decimal (`DEC`) | **RPM Real do Fuso:** Velocidade física medida pelo encoder óptico acoplado ao eixo-árvore da placa. |
| **`HR_MIRAC[3]`** | **40004** | `ferramenta_atual` | `Int` | Decimal (`DEC`) | **Ferramenta Ativa:** Posição indexada da torre automática de 8 posições (retorna valor de `1` a `8`). |
| **`HR_MIRAC[4]`** | **40005** | `linha_programa` | `Int` | Decimal (`DEC`) | **Linha do Programa G-code:** Linha em execução fornecida pelo pino `motion.program-line`. |
| **`HR_MIRAC[5]`** | **40006** | `pos_x * 100` | `Int` | Decimal ($\div 100$) | **Coordenada Real do Eixo X:** Posição com resolução de centésimos de mm (ex: `2540` representa `25.40 mm`). |
| **`HR_MIRAC[6]`** | **40007** | `pos_z * 100` | `Int` | Decimal ($\div 100$) | **Coordenada Real do Eixo Z:** Posição longitudinal com resolução de centésimos de mm (ex: `-1520` = `-15.20 mm`). |
| **`HR_MIRAC[7]`** | **40008** | `sensors_word` | `Int` (Word) | Binário (`BIN`) | **Palavra de Sensores Físicos:** Estados dos fins de curso indutivos e pressostatos da porta e castanha. |
| **`HR_MIRAC[8]`** | **40009** | `last_echo` | `Int` | Decimal (`DEC`) | **Eco de Confirmação (Handshake):** Devolve o último número de comando recebido com sucesso na escrita. |
| **`HR_MIRAC[9]`** | **40010** | *Livre* | `Int` | — | Registrador reservado para expansões futuras (valor fixo em 0). |
| **`HR_MIRAC[10]`**| **40011** | *Livre* | `Int` | — | Registrador reservado para expansões futuras (valor fixo em 0). |
| **`HR_MIRAC[11]`**| **40012** | *Livre* | `Int` | — | Registrador reservado para expansões futuras (valor fixo em 0). |

---

## 3. Detalhamento dos Registradores em Nível de Bits

### 3.1. `HR_MIRAC[0]` — Palavra de Status Operacional do LinuxCNC

Este registrador monitora se a máquina está ligada e se está em processo de corte. É decomposto bit a bit via sintaxe *Slice Access* no TIA Portal (`HR_MIRAC[0].%X...`):

| Bit no CLP | Peso Decimal ($2^n$) | Sinal Interno na HAL do LinuxCNC | Significado quando `1` (TRUE) | Significado quando `0` (FALSE) |
| :---: | :---: | :--- | :--- | :--- |
| **`.%X0`** | **`1`** | `estop-out` (`estop_ok`) | **Emergência OK / Desarmada:** Torno energizado e pronto. | **Emergência Acionada:** Botão cogumelo físico pressionado. |
| **`.%X1`** | **`2`** | `halui.program.is-running` | **Programa G-code em Execução:** Torno está usinando a peça. | **Máquina em Repouso / Fim M30:** Peça terminada ou em espera. |
| **`.%X2`** | **`4`** | `spindle-on` | **Placa Girando:** Inversor acionado, eixo-árvore em rotação. | Fuso parado com freio desarmado ou em repouso. |
| **`.%X3`** | **`8`** | `halui.program.is-paused` | **Programa Pausado:** Operação temporariamente congelada. | Ciclo normal contínuo. |
| **`.%X4`** | **`16`** | `halui.mode.is-auto` | **Modo Automático Ativo:** LinuxCNC pronto para aceitar Start. | Modo Manual (Jog) ou MDI ativo. |

#### Exemplos Práticos de Leitura Decimal em `HR_MIRAC[0]`:
* **Valor `1`:** Torno ligado, emergência ok, mas parado aguardando peça ($1$).
* **Valor `7`:** Torno usinando em ciclo automático pleno: emergência ok ($1$) + programa rodando ($2$) + placa girando ($4$) $= 1 + 2 + 4 = \mathbf{7}$.
* **Valor `0`:** Operador bateu no botão de emergência da máquina física.

---

### 3.2. `HR_MIRAC[7]` — Palavra de Sensores Físicos (Porta e Castanha)

Este é o registrador mais crítico da Célula de Manufatura. Ele fornece ao CLP a confirmação física dos sensores de hardware para liberar com segurança a entrada do braço robótico ABB IRB 140 dentro da cabine do torno:

| Bit no CLP | Peso Decimal ($2^n$) | Sinal Interno na HAL do LinuxCNC | Sensor Físico na Máquina | Condição Ativa (`1` / TRUE) |
| :---: | :---: | :--- | :--- | :--- |
| **`.%X0`** | **`1`** | `porta-aberta` | Fim de curso indutivo de porta recuada | Porta da cabine **100% aberta** |
| **`.%X1`** | **`2`** | `porta-fechada` | Fim de curso indutivo de porta avançada | Porta da cabine **100% fechada** |
| **`.%X2`** | **`4`** | `castanha-aberta` | Pressostato / Fim de curso de placa solta | Cilindro recuado, **castanhas abertas** |
| **`.%X3`** | **`8`** | `castanha-fechada` | Pressostato / Fim de curso de placa travada | Cilindro avançado, **peça presa com pressão** |
| **`.%X4`** | **`16`** | `clp-ok` | Watchdog de comunicação do CLP interno | Comunicação serial do CLP do torno ativa |
| **`.%X5`** | **`32`** | `ferramenta-encaixada` | Sensor indutivo de trava da torre | Torre indexada e **travada com segurança** |

#### Tabela de Estados Típicos da Célula (Soma Decimal de `HR_MIRAC[7]`):

Como a torre de ferramentas permanece indexada e travada na grande maioria do tempo, o bit 5 (**peso 32**) é mantido em nível lógico alto. O número decimal resultante na Watch Table é a soma dos sensores:

| Valor Decimal | Valor Binário (`BIN`) | Sensores Físicos Ativos na Máquina | Estado Operacional na Célula |
| :---: | :---: | :--- | :--- |
| **`42`** | `2#0010_1010` | Porta Fechada ($2$) + Castanha Fechada ($8$) + Torre Travada ($32$) | **Pronto para Usinar:** Peça travada e cabine protegida. |
| **`41`** | `2#0010_1001` | Porta Aberta ($1$) + Castanha Fechada ($8$) + Torre Travada ($32$) | **Carga Realizada / Pré-Descarga:** Peça ainda presa, porta aberta. |
| **`37`** | `2#0010_0101` | Porta Aberta ($1$) + Castanha Aberta ($4$) + Torre Travada ($32$) | **Área Livre para o Robô ABB:** Garra pode inserir ou retirar peça. |
| **`38`** | `2#0010_0110` | Porta Fechada ($2$) + Castanha Aberta ($4$) + Torre Travada ($32$) | **Torno em Espera (Vazio):** Placa vazia aguardando carga. |

> [!TIP]
> Caso a flag de comunicação interna `clp_ok` (peso 16) esteja ativa conjuntamente pelo driver, adicione $+16$ aos valores acima: `42 + 16 = 58`, `41 + 16 = 57`, `37 + 16 = 53`, `38 + 16 = 54`.

---

## 4. Buffer de Escrita: Comandos para o Torno (`"MB_DB".HR_MIRAC_WRITE[0]`)

A **Network 4** do `Main [OB1]` executa o envio de comandos do CLP para o LinuxCNC:
* `MB_MODE = 1` (Escrita de Holding Registers — Função 06/16 Modbus).
* `MB_DATA_ADDR = 40011` (Aponta diretamente para o registrador `HR10` do LinuxCNC).
* `MB_DATA_LEN = 1` (Transmissão de exatamente 1 registrador de 16 bits).
* `MB_DATA_PTR = "MB_DB".HR_MIRAC_WRITE[0]` (Offset 28.0 no DB2).

### Tabela Mestra dos Comandos de Escrita (`HR10` / `40011`):

O servidor Modbus do LinuxCNC processa o valor gravado em `HR10` através de uma máscara de bits (*bitwise AND*), acionando imediatamente os pinos da HAL e o canal de comando pneumático `wsum.0.offset`:

| Bit no CLP (TIA Portal) | Peso Decimal ($2^n$) | Ação no LinuxCNC | Subprocesso Físico Disparado no Torno |
| :---: | :---: | :--- | :--- |
| **`HR_MIRAC_WRITE[0].%X0`** | **`1`** | `exec_linuxcnc_cmd("run")` | **Start de Usinagem (Cycle Start):** Inicia a execução do programa G-code carregado no LinuxCNC. |
| **`HR_MIRAC_WRITE[0].%X1`** | **`2`** | `exec_linuxcnc_cmd("pause")` | **Pausar Usinagem:** Congela o avanço dos eixos X e Z imediatamente. |
| **`HR_MIRAC_WRITE[0].%X2`** | **`4`** | `exec_linuxcnc_cmd("resume")` | **Retomar Usinagem:** Descongela o ciclo após uma pausa. |
| **`HR_MIRAC_WRITE[0].%X3`** | **`8`** | `exec_linuxcnc_cmd("abort")` | **Abortar Programa:** Interrompe a execução e desliga o fuso. |
| **`HR_MIRAC_WRITE[0].%X4`** | **`16`** | `send_plc_hardware_cmd(2)` | **Abrir Porta Pneumática:** Envia pulso de abertura para a eletroválvula da cabine. |
| **`HR_MIRAC_WRITE[0].%X5`** | **`32`** | `send_plc_hardware_cmd(4)` | **Fechar Porta Pneumática:** Envia pulso de fechamento para a eletroválvula da cabine. |
| **`HR_MIRAC_WRITE[0].%X6`** | **`64`** | `send_plc_hardware_cmd(8)` | **Abrir Castanhas:** Atua o cilindro pneumático traseiro para soltar a peça. |
| **`HR_MIRAC_WRITE[0].%X7`** | **`128`** | `send_plc_hardware_cmd(16)` | **Fechar Castanhas:** Atua o cilindro pneumático traseiro para travar a peça com pressão. |
| **`HR_MIRAC_WRITE[0].%X8`** | **`256`** | `exec_linuxcnc_cmd("estop_reset")` | **Reset de E-Stop:** Rearma o circuito de emergência do CNC. |
| **`HR_MIRAC_WRITE[0].%X9`** | **`512`** | `exec_linuxcnc_cmd("machine_on")` | **Ligar Máquina:** Habilita os acionadores e servos da máquina. |

### Mecanismo de Handshake Automático do LinuxCNC:
Assim que o tratador Python executa o comando correspondente (ex: abre a porta ou inicia o G-code):
1. Ele armazena o valor recebido no registrador `HR_MIRAC[8]` (`last_echo`).
2. Ele automaticamente **zera o registrador `HR10`** (`server.data_bank.set_holding_registers(10, [0])`), impedindo que comandos em pulso fiquem reexecutando indefinidamente.

---

## 5. Implementação no Ladder do TIA Portal (Network 28)

Para vincular as variáveis da Máquina de Estados (Rede de Petri) com o registrador Modbus, a **Network 28: Mapeamento Saidas mirac** foi sintetizada utilizando bobinas de acesso a bits (*Slice Access*):

```text
// Linha 1: Disparo de Usinagem (G-code Play)
--[ Out_LinuxCNC_Torneamento_Start (%M13.6) ]--------( "MB_DB".HR_MIRAC_WRITE[0].%X0 )

// Linha 2: Abrir Porta Pneumática (Com contato paralelo para ensaios de bancada)
--+--[ Out_Torno_AbrePorta (%M13.2) ]---------------+--( "MB_DB".HR_MIRAC_WRITE[0].%X4 )
  +--[ teste_abrir_porta (%M200.2) ]----------------+

// Linha 3: Fechar Porta Pneumática
--[ Out_Torno_FechaPorta (%M13.3) ]-----------------( "MB_DB".HR_MIRAC_WRITE[0].%X5 )

// Linha 4: Abrir Placa de Castanhas
--[ Out_Torno_AbreCastanha ]------------------------( "MB_DB".HR_MIRAC_WRITE[0].%X6 )

// Linha 5: Fechar Placa de Castanhas
--[ Out_Torno_FechaCastanha ]-----------------------( "MB_DB".HR_MIRAC_WRITE[0].%X7 )
```

---

## 6. Diagnóstico Histórico: Resolução do Loop de Realimentação (Feedback Loop)

Durante a sessão experimental de 24 de Novembro de 2026, foi diagnosticada e eliminada uma falha crítica de segurança:

### O Problema Observado:
Ao habilitar a escrita na Network 4 (`enable_write = TRUE`), os botões de **Play e Pause** na interface gráfica AXIS do LinuxCNC começaram a piscar e alternar de forma descontrolada (*chattering* contínuo), e comandos manuais de abertura de porta eram ignorados.

### A Causa-Raiz Técnica Diagnosticada:
1. A **Network 3 (Read MIRAC)** estava configurada por equívoco com `MB_DATA_PTR` apontando para `"MB_DB".HR_MIRAC_WRITE` (Offset 28.0) em vez de `"MB_DB".HR_MIRAC` (Offset 4.0).
2. O primeiro dado lido do LinuxCNC em `40001` continha o status de máquina ligada: `status_word = 1` (`estop_ok = 1`).
3. Portanto, a cada ciclo de leitura (2 Hz), a Network 3 gravava o valor `1` em `HR_MIRAC_WRITE[0]`.
4. A **Network 4 (Write MIRAC)** lia imediatamente esse mesmo registrador contendo `1` e transmitia para o registrador `40011` do torno.
5. No LinuxCNC, o valor `1` em `40011` instrui o comando `AUTO_RUN` (Play). O LinuxCNC acionava o Play, limpava para 0, e no ciclo seguinte o CLP enviava `1` novamente, mantendo a máquina em um ciclo fechado de disparos falsos.

### A Correção Aplicada:
O ponteiro da Network 3 foi corrigido estritamente para o seu buffer isolado de recepção:
$$\text{Network 3 (Leitura)} \longrightarrow \mathbf{\text{"MB\_DB".HR\_MIRAC}} \quad (\text{Offset } 4.0)$$
$$\text{Network 4 (Escrita)} \longleftarrow \mathbf{\text{"MB\_DB".HR\_MIRAC\_WRITE[0]}} \quad (\text{Offset } 28.0)$$

Com a separação física e lógica das duas áreas de memória no bloco de dados `MB_DB [DB2]`, a realimentação espúria cessou instantaneamente, estabilizando o LinuxCNC e permitindo o pleno controle do torno pelo S7-1200.
