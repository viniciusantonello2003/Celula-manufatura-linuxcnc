# 📐 Guia de Engenharia: Programação Ladder do CLP Mestre no TIA Portal
## Implementação da Rede de Petri e Integração Modbus TCP (LinuxCNC & Robô ABB)

**Projeto:** Célula de Manufatura Flexível Integrada — IFSC  
**Autor:** Vinicius (Projeto Integrador 4 / TCC)  
**Ambiente:** Siemens TIA Portal (S7-1200 / S7-1500)  
**Base Formal:** Rede de Petri 1-Safe (`CelulaPI4.xml` / `Visualizador_Simulador_Celula.html`)  

---

## 1. Arquitetura Geral do Software no TIA Portal

A programação do CLP Mestre é dividida em blocos funcionais modulares para garantir confiabilidade, facilidade de depuração e execução determinística:

```text
[ OB100 (Startup) ] ------------------> Inicializa Marcação Inicial M0 da Rede de Petri
        |
[ OB1 (Main Cycle) ]
   ├── Network 1: FC_Seguranca_Intertravamento (E-Stop, Invariante M(P1)+M(P2)=1)
   ├── Network 2: FC_Modbus_Manager (Coordenação dos blocos MB_CLIENT: Leitura/Escrita)
   ├── Network 3: FC_Transicoes_Petri (Cálculo lógico de habilitação e disparo T0 a T15)
   ├── Network 4: FC_Evolucao_Lugares (Equação Fundamental de Estado: Set/Reset P0 a P22)
   └── Network 5: FC_Mapeamento_Acoes (Disparo de rotinas do Robô, Comandos G-code e Válvulas)
```

---

## 2. Estrutura dos Blocos de Dados (DBs Globais)

### 2.1. `DB_Petri_Net` (DB1) — Estado da Célula
Estrutura de dados que armazena as marcas e transições:

* **Places (Struct):**
  * `P0_BancadaEntrada` : `Bool` (Marca inicial = 1)
  * `P1_Robo_Livre` : `Bool` (Marca inicial = 1)
  * `P2_Robo_Operando` : `Bool` (Marca inicial = 0)
  * `P3_Torno_Livre` : `Bool` (Marca inicial = 1)
  * `P4_Carga_Torno` : `Bool`
  * `P5_Torneamento_Andamento` : `Bool`
  * `P6_Torneamento_Concluido` : `Bool`
  * `P7_Inspecao1_Livre` : `Bool` (Marca inicial = 1)
  * `P8_Transp_Torno_Insp1` : `Bool`
  * `P9_Inspecao1_Andamento` : `Bool`
  * `P10_Transp_Sucata_Torno` : `Bool`
  * `P11_Caixa_Sucata1` : `Bool`
  * `P12_Fresadora_Livre` : `Bool` (Marca inicial = 1)
  * `P13_Carga_Fresadora` : `Bool`
  * `P14_Fresamento_Andamento` : `Bool`
  * `P15_Fresamento_Concluido` : `Bool`
  * `P16_Inspecao2_Livre` : `Bool` (Marca inicial = 1)
  * `P17_Transp_Fresa_Insp2` : `Bool`
  * `P18_Inspecao2_Andamento` : `Bool`
  * `P19_Transp_Palete_Saida` : `Bool`
  * `P20_Palete_Aprovadas` : `Bool`
  * `P21_Transp_Sucata_Fresa` : `Bool`
  * `P22_Caixa_Sucata2` : `Bool`

* **Transitions (Struct):**
  * `T0` a `T15` : `Bool`

* **Control (Struct):**
  * `Init_Done` : `Bool`
  * `Emergency_Active` : `Bool`
  * `Cycle_Start_PB` : `Bool`
  * `Reset_Net` : `Bool`

---

### 2.2. `DB_Modbus_LinuxCNC` (DB2) — Dados do Torno
* **Read_Buffer (Array[0..8] of Word / Struct):**
  * `Status_Word` (`40001`): Bit 0 = On, Bit 1 = Executando, Bit 2 = Spindle, Bit 3 = Pausado, Bit 4 = Auto
  * `RPM_Comandado` (`40002`): `UInt`
  * `RPM_Real` (`40003`): `UInt`
  * `Ferramenta_Atual` (`40004`): `UInt`
  * `Linha_Gcode` (`40005`): `UInt`
  * `Pos_X_x100` (`40006`): `Int`
  * `Pos_Z_x100` (`40007`): `Int`
  * `Sensores_Word` (`40008`): Bit 0 = Porta Aberta, Bit 1 = Porta Fechada, Bit 2 = Castanha Aberta, Bit 3 = Castanha Fechada
  * `Eco_Comando` (`40009`): `UInt`
* **Write_Command (`40011`):** `UInt` (1=Cycle Start, 16=Abrir Porta, 32=Fechar Porta, 64=Abrir Castanha, 128=Fechar Castanha)
* **Trigger_Write:** `Bool`
* **Busy:** `Bool`
* **Done:** `Bool`
* **Error:** `Bool`

---

### 2.3. `DB_Modbus_Twido` (DB3) — Robô ABB via CLP Twido
* **Robot_Commands (Struct / Coils %Q0.2 a %Q0.6):**
  * `Routine_1_Load_Lathe` : `Bool` (%Q0.3 / DI10_10)
  * `Routine_2_Lathe_to_Insp` : `Bool` (%Q0.4 / DI10_11)
  * `Routine_3_Scrap_Lathe` : `Bool` (%Q0.5 / DI10_12)
  * `Routine_Strobe` : `Bool` (%Q0.6 / DI10_13)
* **Robot_Status (Inputs %I0.1):**
  * `Robot_Cycle_Done` : `Bool` (%I0.1 / DO10_1)
* **Trigger_Write:** `Bool`

---

## 3. Metodologia de Translação Formal da Rede de Petri em Ladder

Em sistemas com concorrência real (onde o Torno usina ao mesmo tempo em que o robô translada peças), cada lugar $P_i$ é implementado como um biestável **Set/Reset**:

### Regra Universal de Programação Ladder:
1. **Disparo da Transição ($T_j$):**  
   Uma transição dispara se e somente se todos os seus **lugares de entrada** contiverem ficha ($=1$) **E** o evento/sensor físico externo ocorrer.
2. **Evolução do Lugar ($P_i$):**
   * **SET (S):** Acionado por qualquer uma de suas **transições de entrada** ($T_{in}$).
   * **RESET (R):** Acionado por qualquer uma de suas **transições de saída** ($T_{out}$).

---

## 4. Networks em Ladder Detalhadas

### 4.1. Inicialização da Rede (`OB100` ou Network de Reset)
Garante a marcação inicial $M_0 = [P_0, P_1, P_3, P_7, P_{12}, P_{16}] = 1$:
```text
   "FirstScan"      "DB_Petri".Places.P0_BancadaEntrada
---| |---------------------------------------( S )---
   |
   +----------------"DB_Petri".Places.P1_Robo_Livre
   |-----------------------------------------( S )---
   |
   +----------------"DB_Petri".Places.P3_Torno_Livre
   |-----------------------------------------( S )---
   |
   +----------------"DB_Petri".Places.P7_Inspecao1_Livre
   |-----------------------------------------( S )---
   |
   +----------------"DB_Petri".Places.P12_Fresadora_Livre
   |-----------------------------------------( S )---
   |
   +----------------"DB_Petri".Places.P16_Inspecao2_Livre
   |-----------------------------------------( S )---
```

---

### 4.2. Avaliação de Transições (`FC_Transicoes_Petri`)

#### Transição $T_0$ — Início da Carga do Torno:
Condição: Tarugo disponível na bancada ($P_0=1$), Robô Livre ($P_1=1$), Torno Livre ($P_3=1$) e Porta do Torno Aberta.
```text
  "P0_Bancada"   "P1_Robo_Livre" "P3_Torno_Livre" "Porta_Aberta"    "T0"
---| |---------------| |-------------| |---------------| |-----------( )---
```

#### Transição $T_1$ — Fim da Carga do Torno & Início da Usinagem:
Condição: Carga do Torno em andamento ($P_4=1$), Robô terminou posicionamento (`Robot_Cycle_Done` = 1) e Castanha Fechada (`Castanha_Fechada` = 1).
```text
 "P4_Carga_Torno" "Robot_Cycle_Done" "Castanha_Fechada"             "T1"
-------| |----------------| |----------------| |---------------------( )---
```

#### Transição $T_2$ — Conclusão do Torneamento:
Condição: Torno estava usinando ($P_5=1$) e LinuxCNC atingiu fim de programa (Bit 1 de Status transiciona de 1 para 0 / `Program_Idle` = 1) com porta aberta.
```text
 "P5_Torneando"    "CNC_Idle"       "Porta_Aberta"                  "T2"
-------| |------------| |----------------| |------------------------( )---
```

#### Transição $T_3$ — Início da Descarga do Torno $\rightarrow$ Inspeção 1:
Condição: Torno Concluído ($P_6=1$), Robô Livre ($P_1=1$) e Mesa de Inspeção 1 Desocupada ($P_7=1$).
```text
 "P6_Torno_Fim"  "P1_Robo_Livre" "P7_Insp1_Livre"                   "T3"
-------| |-------------| |-------------| |--------------------------( )---
```

---

### 4.3. Evolução dos Lugares (`FC_Evolucao_Lugares`)

#### Lugares do Robô ($P_1$ Livre e $P_2$ Operando) — Exclusão Mútua Estrita $M(P_1) + M(P_2) = 1$:
```text
// Reset de P1 quando qualquer transição de início de movimento dispara
      "T0"            "P1_Robo_Livre"
-------| |------------------( R )---
      "T3"
-------| |------------------( R )---
      "T5"
-------| |------------------( R )---
      "T7"
-------| |------------------( R )---

// Set de P1 quando qualquer transição de conclusão de movimento dispara
      "T1"            "P1_Robo_Livre"
-------| |------------------( S )---
      "T4"
-------| |------------------( S )---
      "T6"
-------| |------------------( S )---
      "T8"
-------| |------------------( S )---

// Comportamento complementar de P2 (Robô Operando)
      "P1_Robo_Livre" "P2_Robo_Operando"
-------| / |----------------( = )---
```

#### Lugar $P_3$ (Torno Livre) e $P_4$ (Carga do Torno):
```text
// Lugar P0 (Bancada Entrada)
      "T0"            "P0_BancadaEntrada"
-------| |------------------( R )---

// Lugar P3 (Torno Livre)
      "T0"            "P3_Torno_Livre"
-------| |------------------( R )---
      "T3"            "P3_Torno_Livre"
-------| |------------------( S )---

// Lugar P4 (Carga do Torno)
      "T0"            "P4_Carga_Torno"
-------| |------------------( S )---
      "T1"            "P4_Carga_Torno"
-------| |------------------( R )---

// Lugar P5 (Torneamento em Andamento)
      "T1"            "P5_Torneando"
-------| |------------------( S )---
      "T2"            "P5_Torneando"
-------| |------------------( R )---

// Lugar P6 (Torneamento Concluído)
      "T2"            "P6_Torneamento_Concluido"
-------| |------------------( S )---
      "T3"            "P6_Torneamento_Concluido"
-------| |------------------( R )---
```

---

### 4.4. Mapeamento de Ações para Atuadores / Comandos (`FC_Mapeamento_Acoes`)

Quando a marcação ativa um lugar específico, o CLP despacha o comando físico associado:

```text
// Se P4 (Carga Torno) acabou de ser ativado, dispara Rotina 1 no Robô (via Twido %Q0.3)
   "P4_Carga_Torno"   "P_Trig_P4"    "DB_Modbus_Twido".Routine_1_Load_Lathe
--------| |---------------[ P ]----------------------( S )---

// Se P5 (Torneando) acabou de ser ativado, comanda fechamento da porta e Cycle Start no LinuxCNC
   "P5_Torneando"     "P_Trig_P5"    "DB_Modbus_LinuxCNC".Write_Command := 1 (Cycle Start)
--------| |---------------[ P ]----------------------[ MOVE ]
                                             "DB_Modbus_LinuxCNC".Trigger_Write
                                                     ( S )
```

---

## 5. Coordenação das Comunicações Modbus TCP (`MB_CLIENT`)

Para evitar concorrência de requisições na mesma interface Ethernet do CLP Siemens, implementa-se um **Sequenciador Cíclico de Modbus**:

1. **Estado 0 (Idle / Polling Torno):** Dispara leitura contínua de `40001..40009` do LinuxCNC a cada 100 ms.
2. **Estado 1 (Escrita Torno):** Se `DB_Modbus_LinuxCNC.Trigger_Write = 1`, interrompe a leitura e executa a escrita no registrador `40011`. Aguarda `DONE` e reseta `Trigger_Write`.
3. **Estado 2 (Polling Twido):** Dispara leitura de entradas `%I0.0..%I0.7` do Twido.
4. **Estado 3 (Escrita Twido):** Se houver novo comando para o robô, escreve nas saídas `%Q0.2..%Q0.6`. Aguarda `DONE`.

---

## 6. Próximos Passos Imediatos para Implementação
1. Confirmar o modelo exato da CPU Siemens (ex: CPU 1214C DC/DC/DC).
2. Criar as DBs no projeto do TIA Portal conforme as tabelas deste guia.
3. Inserir os blocos `MB_CLIENT` parametrizados com os IPs já validados em bancada (`172.16.145.141` para LinuxCNC e `172.16.145.150` para Twido).
4. Realizar o primeiro teste de simulação (PLCSIM) com a Rede de Petri antes de carregar no CLP físico.
