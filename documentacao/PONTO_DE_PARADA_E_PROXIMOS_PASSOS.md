# Ponto de Parada e Roteiro de Continuação — PI 4 / Célula IFSC

**Data e Hora do Registro:** 23 de Novembro de 2026 — 21:10  
**Autor:** Vinicius (Estudante de Engenharia Mecatrônica - IFSC)  
**Objetivo da Próxima Sessão:** Conectar todas as saídas lógicas do Ladder (`PI4_teste.rungs` / TIA Portal) com as saídas reais (Modbus Visão, CLP Twido/Robô ABB, LinuxCNC Torno e Fresadora).

---

## 1. O que foi Concluído e Validado Hoje com Sucesso (23/11/2026)

1. **Leitura Modbus TCP S7-1200 $\leftrightarrow$ Sistema de Visão (Network 5):**
   - Bloco `MB_CLIENT` v3.1 configurado com instância dedicada `%DB6 "MB_CLIENT_DB_4"`.
   - Conexão estabelecida com o servidor Python (`172.16.144.187:1502`) apresentando **`STATUS = 16#0000`** (sucesso absoluto).
   - O array `"MB_DB".HR_INSP` (`Array[0..11] of Int`) está lendo ao vivo em tempo real:
     - `HR_INSP[0] = 1` (Estado da máquina de estados: `AGUARDANDO_TORNO`).
     - `HR_INSP[1] = 0` (Resultado da inspeção: em espera).
     - `HR_INSP[2] = 1` (Etapa atual: `torno`).

2. **Configuração do Servidor Python de Visão (`main.py`):**
   - Porta TCP padronizada em `1502` no `config/config.json`.
   - Mapa de Coils de entrada padronizado:
     - **Coil 0:** `inspecao_torno` (Início da Inspeção 1 - Torno).
     - **Coil 1:** `peca_removida` (Aviso de retirada da peça da bancada).
     - **Coil 2:** `inspecao_fresa` (Início da Inspeção 2 - Fresa).
     - **Coil 3:** `reset_falha` (Reset do sistema).
   - Atalho `INICIAR_SISTEMA_DE_VISAO.bat` funcional na Área de Trabalho do PC mestre.

3. **Criação do Rung 63 no Ladder (`PI4_teste.rungs`):**
   - Criada a saída `Out_OpenCV_Peca_Removida` (tag `%M21.1`).
   - Disparada pelas 4 condições atômicas em que o robô retira a peça do ninho de inspeção:
     - `M10` (Peça rejeitada no torno indo para Sucata 1).
     - `M13_1` (Peça aprovada no torno sendo levada para a Fresa).
     - `M19` (Peça rejeitada na fresa indo para Sucata 2).
     - `M21` (Peça aprovada final sendo levada para o Palete OK).

4. **Diagnóstico Completo do Network 6 (Escrita Modbus para a Visão):**
   - Identificadas as 4 pendências exatas no bloco `MB_CLIENT` do Network 6 para começar a transmitir:
     - Contato normalmente aberto `%M200.0 "enable_write"` bloqueando a entrada `EN`.
     - `MB_DATA_ADDR` configurado como `40001` (deve ser `1` para Coils).
     - `MB_DATA_LEN` configurado como `12` (deve ser `4` para as 4 coils).
     - `MB_DATA_PTR` apontando para `HR_INSP` (deve apontar para `"MB_DB".COILS_INSP_WRITE`).

---

## 2. Roteiro Passo a Passo para Iniciar Amanhã

### Etapa 1: Finalizar o Bloco de Escrita da Visão (Network 6 em `Main [OB1]`)
No TIA Portal, abrir `Main [OB1]` no Network 6 e realizar:
1. Pressionar `Ctrl + T` para desativar o monitoramento online.
2. Deletar o contato `%M200.0` antes do pino `EN` e conectar a linha direta na entrada `EN`.
3. Alterar `MB_DATA_ADDR` de `40001` para **`1`**.
4. Alterar `MB_DATA_LEN` de `12` para **`4`**.
5. Alterar `MB_DATA_PTR` para **`"MB_DB".COILS_INSP_WRITE`**.
6. Compilar e descarregar no S7-1200.
7. Com os bits forçados na Watch Table, verificar os LEDs virtuais acendendo na aba **"Sinais Modbus"** do Sistema de Visão.

---

### Etapa 2: Conectar as Saídas Lógicas do Ladder às Saídas Reais

Amanhã vamos amarrar todas as variáveis geradas pelo Ladder aos atuadores físicos e buffers de rede:

#### 2.1. Saídas do Sistema de Visão (Modbus TCP PC `172.16.144.187:1502`)
Criar uma Network de Mapeamento no TIA Portal (ou ligar em paralelo nos rungs correspondentes):
- `%M15.1 "Out_OpenCV_Trigger_Insp1"` $\longrightarrow$ `-( )-"MB_DB".COILS_INSP_WRITE[0]` *(Dispara Inspeção Torno)*
- `%M21.1 "Out_OpenCV_Peca_Removida"` $\longrightarrow$ `-( )-"MB_DB".COILS_INSP_WRITE[1]` *(Avisa Peça Removida)*
- `%M15.2 "Out_OpenCV_Trigger_Insp2"` $\longrightarrow$ `-( )-"MB_DB".COILS_INSP_WRITE[2]` *(Dispara Inspeção Fresa)*

#### 2.2. Saídas do Robô ABB (CLP Twido $\rightarrow$ Módulo DSQC 652)
Mapear as variáveis das rotinas para as saídas físicas do S7-1200 conectadas ao Twido:
- `%Q0.2` (Bit 0): Acionado por `Rotina1_Carga_Torno`, `Rotina3_Descarte_Sucata1`, `Rotina5_Descarga_Fresa`, `Rotina7_Descarte_Sucata2`.
- `%Q0.3` (Bit 1): Acionado por `Rotina2_Descarga_Torno`, `Rotina3_Descarte_Sucata1`, `Rotina6_Entrega_Palete_OK`, `Rotina7_Descarte_Sucata2`.
- `%Q0.4` (Bit 2): Acionado por `Rotina4_Carga_Fresa`, `Rotina5_Descarga_Fresa`, `Rotina6_Entrega_Palete_OK`, `Rotina7_Descarte_Sucata2`.
- `%Q0.5` (Bit 3): Acionado para seleção estendida / rotinas auxiliares.
- `%Q0.6` (Strobe / Start): Acionado por `Out_Robo_Start_Q0_6` (em série com `Circuito_Seguranca_OK`).

#### 2.3. Saídas do Torno CNC Denford Mirac (LinuxCNC via Modbus `172.16.145.141:1502`)
Mapear os comandos do Ladder para o buffer `HR_MIRAC_WRITE` (Network 4):
- `Out_Torno_FechaCastanha` / `Out_Torno_AbreCastanha` $\longrightarrow$ `HR_MIRAC_WRITE[0]` (1 = Fechar / 0 = Abrir).
- `Out_Torno_FechaPorta` / `Out_Torno_AbrePorta` $\longrightarrow$ `HR_MIRAC_WRITE[1]` (1 = Fechar / 0 = Abrir).
- `Out_LinuxCNC_Torneamento_Start` $\longrightarrow$ `HR_MIRAC_WRITE[2]` (1 = Iniciar Programa G-code).

#### 2.4. Saídas da Fresadora CNC Triac
Mapear os comandos da Fresa para as saídas físicas / relés da máquina:
- `Out_Fresa_FechaMorsa` / `Out_Fresa_AbreMorsa`
- `Out_Fresa_FechaPorta` / `Out_Fresa_AbrePorta`
- `Out_LinuxCNC_Fresamento_Start`

#### 2.5. Retorno de Decisão da Visão para o Ladder (Entradas Lógicas)
Mapear o registrador `HR_INSP[1]` para os avanços de estado no Ladder:
- Quando em `M9` (Inspeção Torno):
  - Se `HR_INSP[1] == 1` $\longrightarrow$ liga contato `OpenCV_Torno_Aprovado_OK1` (`%M11.7`) $\rightarrow$ avança para `M13_1`.
  - Se `HR_INSP[1] == 2` $\longrightarrow$ liga contato `OpenCV_Torno_Reprovado_NOK1` (`%M12.0`) $\rightarrow$ avança para `M10`.
- Quando em `M18` (Inspeção Fresa):
  - Se `HR_INSP[1] == 1` $\longrightarrow$ liga contato `OpenCV_Final_Aprovado_OK2` (`%M12.1`) $\rightarrow$ avança para `M21`.
  - Se `HR_INSP[1] == 2` $\longrightarrow$ liga contato `OpenCV_Final_Reprovado_NOK2` (`%M12.2`) $\rightarrow$ avança para `M19`.

---

## 3. Estado dos Equipamentos ao Final da Sessão

- **CLP Siemens S7-1200 (`172.16.145.151`):** Em modo **RUN** (LED verde fixo), programa compilado com 0 erros e 0 avisos.
- **PC Mestre da Visão (`172.16.144.187`):** Aplicação de visão ativa, ouvindo em `0.0.0.0:1502`, socket TCP com o CLP estabelecido e estável.
- **Torno Denford Mirac PC (`172.16.145.141`):** Servidor LinuxCNC Modbus pronto para receber comandos.
- **Ladder Mestre (`PI4_teste.rungs`):** 63 rungs validadas, 24/24 selos intactos, 1-Safe estrito.
- **Google Drive:** Totalmente sincronizado com todos os relatórios, códigos e scripts atualizados.
