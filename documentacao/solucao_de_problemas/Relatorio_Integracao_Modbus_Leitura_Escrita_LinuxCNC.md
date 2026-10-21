# Relatório Técnico de Solução de Problemas: Integração Modbus TCP (Leitura e Escrita) entre CLP Siemens Mestre e Torno CNC Denford Mirac (LinuxCNC)

**Projeto**: Célula de Manufatura Integrada (PI 4 — Engenharia Mecatrônica IFSC)  
**Assunto**: Comunicação Bidirecional, Diagnóstico de Bloqueio Pneumático e Arquitetura de Controle Mestre/Escravo  
**Data**: 14 de Outubro de 2026  
**Autor**: Equipe da Célula de Manufatura / Assistente Antigravity  

---

## 1. Contexto e Topologia da Célula

Na célula de manufatura automatizada do IFSC, a coordenação dos equipamentos é distribuída em dois níveis de controle:

```text
               +-------------------------------------+
               |      CLP SIEMENS MESTRE             |
               | (Cérebro da Célula - Antigo WEG)    |
               | Coordenador: Robô ABB, Feeder, CNC  |
               +-------------------------------------+
                                 │
                     Modbus TCP (MB_CLIENT)
                        Porta: 1502
                                 ▼
               +-------------------------------------+
               |         PC DO LINUXCNC              |
               |       (IP: 172.16.145.141)          |
               +-------------------------------------+
                                 │
                     Modbus TCP (mb2hal - Mestre)
                        Porta: 502
                                 ▼
               +-------------------------------------+
               |      CLP SIEMENS ESCRAVO LOCAL      |
               |       (IP: 172.16.145.200)          |
               | Hardware do Torno: Castanha, Porta  |
               +-------------------------------------+
```

* **CLP Mestre da Célula (Siemens S7)**: Responsável pela sequência da célula (supervisão da Rede de Petri). Deve atuar como **Cliente Modbus TCP** (`MB_CLIENT`), enviando ordens ao torno (abrir/fechar porta, castanha, iniciar ciclo de usinagem) e lendo variáveis de processo.
* **LinuxCNC (PC do Torno Mirac - `172.16.145.141`)**: Atua como **Servidor/Escravo Modbus TCP** para a célula na porta `1502`, e simultaneamente como **Mestre Modbus TCP** para seu próprio CLP local na porta `502`.
* **CLP Escravo Local do Torno (`172.16.145.200`)**: Controla fisicamente os relés das eletroválvulas pneumáticas da porta e da castanha.

---

## 2. Descrição dos Problemas Encontrados

Durante os testes de integração do CLP Mestre com o torno Mirac, foram identificados os seguintes obstáculos:

### Problema A: Ausência de Capacidade de Escrita no Script Legado
* **Sintoma**: O código herdado da equipe anterior (`linuxcnc_modbus_slave.py`) realizava apenas a coleta de sinais da HAL e os gravava nos registradores `HR0..HR6`. Não havia rotina de escuta para registradores de comando gravados pelo CLP Mestre.

### Problema B: Incompatibilidade de Dependências Python no SO Industrial
* **Sintoma**: Ao tentar executar o script no terminal do LinuxCNC, ocorria o erro `ModuleNotFoundError: No module named 'pyModbusTCP'`.
* **Causa**: O diretório `venv_modbus` continha bibliotecas preparadas para Python 3.13, enquanto a imagem Debian RT do torno utiliza **Python 3.7.3** e não possuía o binário `pip` configurado no PATH global.

### Problema C: O Comando de Abertura da Porta era Enviado, mas o Atuador Pneumático não Acionava
* **Sintoma**: O CLP Mestre (e posteriormente o Supervisório Mestre Web) enviava com sucesso a escrita de abertura de porta (valor 16 no registrador de comando), o registro era confirmado, mas a porta física permanecia estática.
* **Causa Raiz**: O componente interno de tempo real do LinuxCNC (**`mb2hal`**) roda ciclicamente a 10 Hz (`MAX_UPDATE_RATE=10.0`), escrevendo continuamente nos registradores `MW0` a `MW6` do CLP Escravo local os valores dos pinos `mb2hal.clp_out.00..06`. Qualquer escrita feita por fora via socket TCP concorrente era sobrescrita com zero pelo `mb2hal` em menos de 100 ms, antes que o ladder do CLP local pudesse processar o pulso.
* **Causa Secundária**: A tentativa de forçar diretamente os pinos virtuais do painel (`pyvcp.cmd-porta`) resultava em erro `pin 'pyvcp.cmd-porta' is not writable`, pois são pinos de saída (*OUT*) gerenciados pelo processo da interface gráfica.

---

## 3. Solução Arquitetural Desenvolvida

Para resolver os problemas sem comprometer a estabilidade do sistema nem exigir reconfigurações complexas no TIA Portal, foram aplicadas três soluções:

### 3.1. Resolução de Dependência do Python
A biblioteca `pyModbusTCP` (desenvolvida em puro Python) foi copiada diretamente para dentro da pasta do projeto do torno (`/home/mirac/Área de trabalho/Denford_Mirac_PC/`), tornando o script independente de ambientes virtuais e compatível com o interpretador nativo Python 3.7.

### 3.2. Descoberta e Uso do Canal Oficial da HAL (`wsum.0.offset`)
Ao inspecionar os componentes da HAL carregados pelo arquivo `custom_modbus.hal`, analisou-se o bloco `wsum.0` (*weighted_sum*), responsável por somar os bits de comando e entregar a palavra final para `mb2hal.clp_out.00`:

$$\text{Saída } MW0 = \text{offset} + \sum (\text{bit}_i \times \text{weight}_i)$$

Identificou-se que o pino **`wsum.0.offset`** estava completamente livre e aceitava escrita direta via `halcmd setp`. 

Com isso, o script passou a injetar os comandos pneumáticos diretamente pelo canal oficial do LinuxCNC:
* **Abrir Porta**: Pulso de 300 ms em `wsum.0.offset = 2` (peso binário $2^1$).
* **Fechar Porta**: Pulso de 300 ms em `wsum.0.offset = 4` (peso binário $2^2$).
* **Abrir Castanha**: Pulso de 300 ms em `wsum.0.offset = 8` (peso binário $2^3$).
* **Fechar Castanha**: Pulso de 300 ms em `wsum.0.offset = 16` (peso binário $2^4$).

Como o comando é incorporado na própria soma do `wsum.0`, o `mb2hal` transmite o valor com prioridade absoluta para o CLP local, acionando as válvulas físicas sem conflito.

### 3.3. Implementação da Lógica de Escrita e Handshake (`linuxcnc_modbus_slave.py`)
No script de comunicação foram adicionados:
1. **Leitura Contínua dos Sensores (HR7 / 40008)**: Mapeamento em tempo real dos fins de curso de porta aberta/fechada e castanha aberta/fechada.
2. **Recepção de Comandos (HR10 / 40011)**: Monitoramento contínuo da palavra de comando enviada pelo Mestre.
3. **Eco de Confirmação (HR8 / 40009)**: Armazena o código do último comando executado.
4. **Auto-Reset (Handshake)**: O script zera automaticamente `HR10 = 0` após disparar o comando, liberando o CLP Mestre para o próximo envio.

### 3.4. Criação do Supervisório Mestre Web de Bancada (`supervisorio_mestre.py`)
Para permitir testes autônomos na bancada mesmo sem o TIA Portal conectado, foi criado um supervisório web em Python servido na porta `8088`:
* **Interface**: HTML5 responsivo com Tailwind CSS.
* **Leitura em Tempo Real (500 ms)**: Mostrador gigante da ferramenta atual, estado dinâmico da porta e da castanha, e RPM.
* **Botões Interativos de Escrita**: Botões dedicados para abrir e fechar porta e castanha com log em tempo real.

---

## 4. Mapa Definitivo de Registradores Modbus TCP

Para a elaboração do relatório final e programação dos blocos `MB_CLIENT` no TIA Portal da célula:

### Tabela 1: Holding Registers de LEITURA (CLP Mestre $\leftarrow$ LinuxCNC)
*Configuração TIA Portal: `MB_MODE = 0`, Início: `40001`, Tamanho: `9 Words`.*

| Registrador | Endereço TIA Portal | Formato | Descrição Técnica |
| :---: | :---: | :---: | :--- |
| **HR0** | `40001` | Word / Bits | **Status Operacional**:<br>• Bit 0: Máquina Ligada / Fora de Emergência<br>• Bit 1: Programa G-code em Execução<br>• Bit 2: Spindle Ligado<br>• Bit 3: Programa Pausado<br>• Bit 4: Modo Automático Selecionado |
| **HR1** | `40002` | UInt | **RPM Comandado** pelo LinuxCNC |
| **HR2** | `40003` | UInt | **RPM Real** medido pelo encoder do eixo-árvore |
| **HR3** | `40004` | UInt | **Ferramenta Atual** indexada na torre (1 a 8) |
| **HR4** | `40005` | UInt | **Linha Atual** do bloco G-code em execução |
| **HR5** | `40006` | Int16 | **Posição Eixo X** ($\times 100$) em mm (complemento de 2 para cotas negativas) |
| **HR6** | `40007` | Int16 | **Posição Eixo Z** ($\times 100$) em mm (complemento de 2 para cotas negativas) |
| **HR7** | `40008` | Word / Bits | **Sensores Físicos da Máquina**:<br>• Bit 0 (1): Sensor Porta Aberta (`porta-aberta`)<br>• Bit 1 (2): Sensor Porta Fechada (`porta-fechada`)<br>• Bit 2 (4): Sensor Castanha Aberta (`castanha-aberta`)<br>• Bit 3 (8): Sensor Castanha Fechada (`castanha-fechada`)<br>• Bit 4 (16): Link CLP Escravo OK (`clp-ok`)<br>• Bit 5 (32): Ferramenta Encaixada na Torre (`ferramenta-encaixada`) |
| **HR8** | `40009` | UInt | **Eco de Confirmação**: Código do último comando aceito pelo torno |

---

### Tabela 2: Holding Register de ESCRITA (CLP Mestre $\rightarrow$ LinuxCNC)
*Configuração TIA Portal: `MB_MODE = 1`, Endereço: `40011`, Tamanho: `1 Word`.*

Para enviar uma ordem, o CLP Mestre deve escrever no registrador **`40011` (HR10)** o valor decimal abaixo (disparado por pulso no pino `REQ` do `MB_CLIENT`):

| Ação Desejada | Valor Decimal | Bit Binário | Ação Executada na Máquina |
| :--- | :---: | :---: | :--- |
| **Cycle Start (Play)** | **`1`** | Bit 0 | Inicia a execução do programa G-code |
| **Pausar Usinagem** | **`2`** | Bit 1 | Pausa o avanço e o spindle |
| **Retomar Usinagem** | **`4`** | Bit 2 | Retoma a usinagem de onde foi pausada |
| **Abortar Usinagem** | **`8`** | Bit 3 | Cancela o programa imediatamente |
| **Abrir Porta Pneumática** | **`16`** | Bit 4 | Envia pulso no `wsum.0.offset = 2` $\rightarrow$ abre a porta do torno |
| **Fechar Porta Pneumática** | **`32`** | Bit 5 | Envia pulso no `wsum.0.offset = 4` $\rightarrow$ fecha a porta do torno |
| **Abrir Castanha (Placa)** | **`64`** | Bit 6 | Envia pulso no `wsum.0.offset = 8` $\rightarrow$ abre a placa de castanhas |
| **Fechar Castanha (Placa)** | **`128`** | Bit 7 | Envia pulso no `wsum.0.offset = 16` $\rightarrow$ trava a placa de castanhas |
| **Reset de Emergência** | **`256`** | Bit 8 | Desarma o estado de E-Stop no LinuxCNC |
| **Ligar Máquina** | **`512`** | Bit 9 | Habilita acionamentos e servos (`halui.machine.on`) |

---

## 5. Validação Prática em Bancada

1. **Teste de Leitura**: O registrador `HR3` refletiu com fidelidade a ferramenta física da torre (Ferramenta 1 e Ferramenta 4 testadas).
2. **Teste de Escrita e Movimento**:
   * O comando de abertura de porta foi injetado via offset da HAL.
   * O sensor de porta fechada transicionou de `TRUE` para `FALSE`, seguido pela confirmação do sensor de porta aberta em `TRUE`.
   * O Supervisório Web atualizou dinamicamente o status para **ABERTA**, validando todo o ciclo de sensoriamento e controle.

---

## 6. Arquivos Relevantes do Projeto

* **Código do Servidor Modbus**: [`Denford_Mirac_PC/linuxcnc_modbus_slave.py`](file:///c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/Denford_Mirac_PC/linuxcnc_modbus_slave.py)
* **Supervisório Web Mestre**: [`supervisorio_mestre.py`](file:///c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/supervisorio_mestre.py)
* **Configuração HAL da Máquina**: [`Denford_Mirac_PC/custom_modbus.hal`](file:///c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/Denford_Mirac_PC/custom_modbus.hal)
* **Mapeamento do Driver Modbus Cíclico**: [`Denford_Mirac_PC/mb2hal.ini`](file:///c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/Denford_Mirac_PC/mb2hal.ini)
