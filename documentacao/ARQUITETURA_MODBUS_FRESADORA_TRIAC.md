# Arquitetura e Mapeamento Modbus da Fresadora CNC Denford Triac (LinuxCNC)

Este documento descreve detalhadamente como a Fresadora CNC Denford Triac (`172.16.145.201`) está configurada, como o servidor Modbus opera, quais arquivos controlam o sistema e o mapeamento completo de registradores para integração com o CLP Mestre Siemens S7-1200 (`172.16.145.151`).

---

## 1. Informações da Máquina Física
* **Hostname:** `DELL01`
* **Usuário SSH:** `cnc` (Senha: `cncpc`)
* **Endereço IP:** `172.16.145.201`
* **Porta do Servidor Modbus:** **`5020` / TCP** (Porta padrão configurada no script da Triac)
* **Configuração Ativa do LinuxCNC:** `/home/cnc/linuxcnc/configs/TRAIC_SPINDLE/TRAIC_SPINDLE.ini`
* **Script do Servidor Modbus:** `/home/cnc/bridge_modbus_linuxcnc.py`

---

## 2. Como o Servidor Modbus Opera

O script `/home/cnc/bridge_modbus_linuxcnc.py` foi construído em Python 2 integrado nativamente ao ecossistema do LinuxCNC através de duas bibliotecas:
1. **`linuxcnc` (Command e Stat):**
   * Conecta diretamente com o interpretador e máquina de estados (`linuxcnc.command()` e `linuxcnc.stat()`).
   * Controla o fuso (Spindle Ligar/Desligar e rotação RPM).
2. **`hal` (Hardware Abstraction Layer):**
   * Cria um componente dinâmico no HAL (`mb_bridge_<PID>`).
   * Lê os pinos de sensores físicos e status (`mb2hal.clp_in.00.int`, `mb2hal.clp_in.03.float`, `iocontrol.0.user-enable-out`).
   * Comanda a pneumática injetando valores no somador HAL (`wsum.0.offset`) via comandos `halcmd`.

### Inicialização do Servidor:
O script é executado via terminal através do comando:
```bash
python2 /home/cnc/bridge_modbus_linuxcnc.py
# Ou especificando outra porta (ex: 5020 ou 1502):
python2 /home/cnc/bridge_modbus_linuxcnc.py 5020
```

---

## 3. Mapeamento de Registradores (Holding Registers)

O servidor atende requisições Modbus tanto em **Base 1** (padrão Elipse/CLP) quanto em **Base 0** (offset interno):

### 3.1. Registradores de Leitura (Triac $\rightarrow$ CLP S7-1200)

| Registrador (Base 1 / N4) | Offset (Base 0) | Nome da Variável | Descrição / Significado |
| :---: | :---: | :--- | :--- |
| **`HR 1`** | `0` ou `1` | **Status Geral W1** | Palavra de 16 bits contendo os sensores físicos da máquina (*ver detalhamento abaixo*). |
| **`HR 2`** | `2` | **RPM Real Medido** | Rotação real do fuso medida pelo tacômetro/sensor da Triac. |
| **`HR 3`** | `3` | **Estado do Spindle** | `1` = Spindle Ligado / `0` = Spindle Desligado. |
| **`HR 4`** | `4` | **Ferramenta no Carrossel (W4)** | Número da ferramenta atualmente apontada no carrossel (1 a 8). |
| **`HR 5`** | `5` | **Eco de Comando (W5)** | Valor atual do comando executado pelo somador pneumático. |
| **`HR 6`** | `6` | **Ferramenta Alvo (W6)** | Ferramenta solicitada para a próxima troca (1 a 8). |
| **`HR 7`** | `7` | **Setpoint de Rotação (RPM)** | Velocidade alvo configurada para o fuso (ex: 1000, 2000, 3500 RPM). |
| **`HR 8`** | `8` | **Segurança / E-Stop (W8)** | `0` = Circuito de Emergência OK / `1` = Emergência Atuada. |

---

### 3.2. Detalhamento dos Bits de Sensores: Registrador `HR 1` (Status W1)

A palavra `HR 1` decodifica os seguintes bits físicos conectados no `custom_modbus.hal`:

| Bit | Peso Decimal | Tag / Sinal HAL | Significado Físico na Triac |
| :---: | :---: | :--- | :--- |
| **`%X0`** | `1` | `sts-port-aberta` | **Porta da Fresadora Aberta** (1 = Aberta) |
| **`%X1`** | `2` | `sts-porta-fechada` | **Porta da Fresadora Fechada** (1 = Fechada) |
| **`%X2`** | `4` | `sts-morca-abert` | **Morsa Pneumática Aberta** (1 = Aberta) |
| **`%X3`** | `8` | `sts-morca-fechada` | **Morsa Pneumática Fechada** (1 = Fechada) |
| **`%X4`** | `16` | `sts-carrossel-homed` | Carrossel de ferramentas referenciado |
| **`%X5`** | `32` | `sts-carrossel-pronto` | Carrossel pronto / posicionado |
| **`%X6`** | `64` | `sts-carrossel-mov` | Carrossel em movimento de giro |
| **`%X7`** | `128` | `sts-maquina-pronta` | **Máquina Pronta** para operar |
| **`%X8`** | `256` | `sts-sensor-ferramenta` | Sensor de presença de ferramenta acionado |
| **`%X9`** | `512` | `sts-trocador-ocupado` | Trocador automático de ferramentas em ciclo |
| **`%X10`** | `1024` | `sts-falha-geral` | Alarme / Falha geral ativa |
| **`%X11`** | `2048` | `sts-iniciar-processo` | Sinalização de início de ciclo de processo (legado) |
| **`%X12`** | `4096` | `prog_running` | **Usinagem em Andamento** (1 = Código G rodando / 0 = M30 ou repouso) |

---

## 4. Registradores de Escrita (Comandos do CLP S7-1200 $\rightarrow$ Triac)

O CLP Mestre pode enviar comandos por escrita em Holding Register via FC06 (*Write Single Register*) ou FC16 (*Write Multiple Registers*):

### 4.1. Comandos Pneumáticos e de Ciclo: Escrita em `HR 5` (Addr 5)
O script possui um **gerenciador de pulsos temporizados automático**. Quando o CLP escreve o código de comando em `HR 5`, o script aciona a válvula correspondente via HAL (`wsum.0.offset`), aguarda a duração necessária para estabilização mecânica e **reseta automaticamente o registrador para 0**:

| Código Decimal | Bit Correspondente | Ação Executada na Triac | Duração Automática do Pulso |
| :---: | :---: | :--- | :---: |
| **`1`** | `.%X0` | **ABRIR PORTA** | $2{,}0\text{ s}$ |
| **`2`** | `.%X1` | **FECHAR PORTA** | $2{,}0\text{ s}$ |
| **`4`** | `.%X2` | **ABRIR MORSA** | $4{,}5\text{ s}$ |
| **`8`** | `.%X3` | **FECHAR MORSA** | $4{,}5\text{ s}$ |
| **`16`** | `.%X4` | **LIMPEZA PNEUMÁTICA (AR)** | $1{,}5\text{ s}$ |
| **`32`** | `.%X5` | **TROCA DE FERRAMENTA** | $1{,}5\text{ s}$ (Leva para a ferramenta em HR 6) |
| **`64`** | `.%X6` | **REFERENCIAR CARROSSEL (HOME)** | $1{,}5\text{ s}$ |
| **`128`** | `.%X7` | **RESET DE FALHAS** | $1{,}0\text{ s}$ |
| **`256`** | `.%X8` | **START USINAGEM G-CODE (AUTO_RUN)** | Dispara execução autônoma do programa carregado (equivalente ao botão Play) |

### 4.2. Comando do Fuso (Spindle): Escrita em `HR 3` (Addr 3)
* Escrever **`1`**: Liga o fuso na velocidade configurada em `HR 7`.
* Escrever **`0`**: Desliga o fuso imediatamente.

### 4.3. Seleção de Ferramenta Alvo: Escrita em `HR 6` (Addr 6)
* Escrever valor de **`1` a `8`**: Define qual ferramenta será carregada no spindle durante o próximo comando de troca (`32`).

### 4.4. Setpoint de Velocidade: Escrita em `HR 7` (Addr 7)
* Escrever o valor da rotação desejada em RPM (ex: `1000`, `2500`, `3500`). Se o spindle estiver rodando, a rotação é atualizada dinamicamente em tempo real.

---

## 5. Como Parametrizar o Bloco `MB_CLIENT` no TIA Portal para a Triac

Com base nessa estrutura levantada, a parametrização do bloco `MB_CLIENT` no S7-1200 fica direta e compatível:

1. **Parâmetros de Conexão (`TCON_IP_v4`):**
   * `InterfaceId`: `64`
   * `ID`: `3` (para leitura) e `4` (para escrita)
   * `ConnectionType`: `16#11` (TCP)
   * `ActiveEstablished`: `TRUE`
   * `RemoteAddress`: `172.16.145.201`
   * `RemotePort`: `5020` *(Atenção: a porta é 5020!)*

2. **Bloco de Leitura (`MB_CLIENT` - Read TRIAC):**
   * `MB_MODE`: `0` (Leitura)
   * `MB_DATA_ADDR`: `40001` (Holding Register inicial)
   * `MB_DATA_LEN`: `8` (Lê de HR1 a HR8)
   * `MB_DATA_PTR`: `"MB_DB".HR_TRIAC`

3. **Bloco de Escrita (`MB_CLIENT` - Write TRIAC):**
   * `MB_MODE`: `1` (Escrita)
   * `MB_DATA_ADDR`: `40005` (Para enviar o comando W5 diretamente em HR5)
   * `MB_DATA_LEN`: `1`
   * `MB_DATA_PTR`: `"MB_DB".HR_TRIAC_WRITE[0]`
