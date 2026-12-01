# 📖 Dicionário e Legenda Técnica da Rede de Petri — Célula de Manufatura IFSC
## Modelo Espelho Direto 1:1 para Programação Ladder (Sem Sub-rotinas)

**Projeto:** Célula de Manufatura Flexível Integrada — IFSC  
**Equipamentos:** Torno CNC Denford Mirac PC (LinuxCNC), Fresadora CNC Denford Triac (LinuxCNC), Robô Manipulador Industrial ABB IRB 120, Duas Estações de Visão Computacional OpenCV, Bancada de Entrada e Paletes de Saída/Refugo.  
**Arquitetura:** Rede de Petri Lugar/Transição P/T Net 1-Safe ($M(P) \le 1$), composta por **31 Lugares** e **25 Transições**, mapeada termo a termo para degraus de auto-retenção (Selo) no Ladder.

---

### 1. Filosofia de Mapeamento 1:1 (Rede de Petri <-> Ladder)
* **Cada Lugar ($P_n$):** Representa exatamente uma **Memória de Estado ($M_n$)** com retenção em Ladder e aciona diretamente uma **Ação/Saída Física** (`OTE(P_n)`).
* **Cada Transição ($T_n$):** Representa o intertravamento booleano instantâneo de sensores externos e confirmações físicas (`XIC` dos sensores) que transfere a marcação do estado anterior para o posterior.
* **Arquitetura Híbrida de Estados:**
  - **Máquinas CNC:** Mantêm os 3 sub-estados operacionais ($P_{4\_1 \dots 3}$, $P_{8\_1 \dots 3}$, $P_{13\_1 \dots 3}$ e $P_{17\_1 \dots 3}$) para acomodação dos temporizadores pneumáticos `TON` de $2{,}0\text{ s}$ e portas de proteção.
  - **Descartes e Paletização:** Consolidados em estados atômicos únicos ($P_{10}$, $P_{19}$, $P_{21}$), refletindo a rotina contínua indivisível do robô ABB e eliminando qualquer risco de cascata (*scan-cycle ripple effect*).

---

### 2. Tabela Completa de Lugares (31 Lugares)

| ID | Nome do Lugar | Tipo | Ação / Saída Física no Ladder |
| :---: | :--- | :---: | :--- |
| **$P_0$** | **Peça Detectada na Entrada** | Buffer | Sinal de tarugo bruto aguardando alimentação (`M0`). |
| **$P_1$** | **Robô ABB Livre** | Recurso | Robô em Home / Repouso ($M(P_1) + M(P_2) = 1$). |
| **$P_2$** | **Robô ABB Operando** | Estado Recurso | Robô em movimento / garra atuando. |
| **$P_3$** | **Torno Mirac Livre** | Recurso Máquina | Torno pronto para receber carga (`M3`). |
| **$P_{4\_1}$** | **Torno: Abre Porta e Castanha** | Operação | `Out_Torno_AbrePorta` + `Out_Torno_AbreCastanha` (`M4_1`). |
| **$P_{4\_2}$** | **Robô: Alimenta Torno** | Operação | `Rotina1_Carga_Torno` (`M4_2`). |
| **$P_{4\_3}$** | **Torno: Fecha Castanha e Porta** | Operação | `Out_Torno_FechaCastanha` + `Out_Torno_FechaPorta` (`M4_3`). |
| **$P_5$** | **Torneamento em Andamento** | Processamento | `Out_LinuxCNC_Torneamento_Start` (`M5`). |
| **$P_6$** | **Torno Concluído** | Estado | Aguarda descarregamento pelo robô (`M6`). |
| **$P_7$** | **Estação Inspeção 1 Livre** | Recurso Buffer | Berço da Câmera 1 desocupado (`M7`). |
| **$P_{8\_1}$** | **Robô Engata Garra no Torno** | Operação | Engate da garra no fuso (`M8_1`). |
| **$P_{8\_2}$** | **Robô Translada Torno -> Insp 1** | Operação | `Rotina2_Descarga_Torno` *(Libera Torno $P_3$)* (`M8_2`). |
| **$P_{8\_3}$** | **Robô Solta na Insp 1 e Recua** | Operação | Assentamento no berço e recuo (`M8_3`). |
| **$P_9$** | **Inspeção 1 em Andamento (OpenCV)** | Sensorial | `Out_OpenCV_Trigger_Insp1` (`M9`). |
| **$P_{10}$** | **Robô Descarta Sucata 1** | Operação | `Rotina3_Descarte_Sucata1` *(Libera Insp 1 $P_7$ ao fim)* (`M10`). |
| **$P_{11}$** | **Caixa de Sucata do Torno** | Depósito | Depósito de refugo 1 (Contador NOK 1) (`M11`). |
| **$P_{12}$** | **Fresadora Triac Livre** | Recurso Máquina | Fresadora pronta para receber carga (`M12`). |
| **$P_{13\_1}$** | **Fresa: Abre Porta e Morsa** | Operação | `Out_Fresa_AbrePorta` + `Out_Fresa_AbreMorsa` (`M13_1`). |
| **$P_{13\_2}$** | **Robô: Alimenta Fresadora** | Operação | `Rotina4_Carga_Fresa` *(Libera Insp 1 $P_7$)* (`M13_2`). |
| **$P_{13\_3}$** | **Fresa: Fecha Morsa e Porta** | Operação | `Out_Fresa_FechaMorsa` + `Out_Fresa_FechaPorta` (`M13_3`). |
| **$P_{14}$** | **Fresamento em Andamento** | Processamento | `Out_LinuxCNC_Fresamento_Start` (`M14`). |
| **$P_{15}$** | **Fresamento Concluído** | Estado | Aguarda descarregamento pelo robô (`M15`). |
| **$P_{16}$** | **Estação Inspeção 2 Livre** | Recurso Buffer | Mesa da Câmera 2 desocupada (`M16`). |
| **$P_{17\_1}$** | **Robô Engata Garra na Fresa** | Operação | Engate da garra na morsa (`M17_1`). |
| **$P_{17\_2}$** | **Robô Translada Fresa -> Insp 2** | Operação | `Rotina5_Descarga_Fresa` *(Libera Fresa $P_{12}$)* (`M17_2`). |
| **$P_{17\_3}$** | **Robô Solta na Insp 2 e Recua** | Operação | Assentamento na mesa e recuo (`M17_3`). |
| **$P_{18}$** | **Inspeção 2 em Andamento (OpenCV)** | Sensorial | `Out_OpenCV_Trigger_Insp2` (`M18`). |
| **$P_{19}$** | **Robô Paletiza Peça Aprovada** | Operação | `Rotina6_Entrega_Palete_OK` *(Libera Insp 2 $P_{16}$ ao fim)* (`M19`). |
| **$P_{20}$** | **Palete de Peças Aprovadas** | Depósito | Depósito de produto final (Contador OK 2) (`M20`). |
| **$P_{21}$** | **Robô Descarta Sucata 2** | Operação | `Rotina7_Descarte_Sucata2` *(Libera Insp 2 $P_{16}$ ao fim)* (`M21`). |
| **$P_{22}$** | **Caixa de Sucata da Fresadora** | Depósito | Depósito de refugo 2 (Contador NOK 2) (`M22`). |

---

### 3. Tabela Completa de Transições e Sensores de Intertravamento (25 Transições)

| ID | Nome da Transição | Entradas ($T_{in}$) | Saídas ($T_{out}$) | Sensores Físicos / Condição de Disparo |
| :---: | :--- | :--- | :--- | :--- |
| **$T_{In}$** | **Sensor Peça Entrada** | $P_0 == 0$ | $P_0$ | `Sensor_Tarugo_Entrada == 1` E `T_Start == 1` |
| **$T_0$** | **Inicia Carga Torno** | $P_0, P_1, P_3$ | $P_{4\_1}, P_2$ | `T0` (Tarugo presente + Robô Livre + Torno Livre) |
| **$T_{0\_1}$** | **Porta/Castanha Torno Abertas** | $P_{4\_1}, P_2$ | $P_{4\_2}, P_2$ | `T0_1` (`Timer_Castanha_Abre` 2s + `Sensor_PortaTorno_Aberta`) |
| **$T_{0\_2}$** | **Tarugo Posicionado na Placa** | $P_{4\_2}, P_2$ | $P_{4\_3}, P_2$ | `Robo_Handshake_DO10_1` |
| **$T_1$** | **Torno Travado + Home** | $P_{4\_3}, P_2$ | $P_1, P_5$ | `T1` (`Timer_Castanha_Fecha` 2s + `Sensor_PortaTorno_Fechada` + `Robo_Em_Home_DO10_2`) |
| **$T_2$** | **Fim Torneamento** | $P_5$ | $P_6$ | `LinuxCNC_FimTorneamento_M30` E `Sensor_PortaTorno_Aberta` |
| **$T_3$** | **Inicia Descarga Torno** | $P_6, P_1, P_7$ | $P_{8\_1}, P_2$ | Torno Concluído + Robô Livre + Insp 1 Livre |
| **$T_{3\_1}$** | **Robô Engatou Peça** | $P_{8\_1}, P_2$ | $P_{8\_2}, P_2, P_3$ | `Robo_Handshake_DO10_1` *(Libera Torno $P_3$!)* |
| **$T_{3\_2}$** | **Peça no Berço Insp 1** | $P_{8\_2}, P_2$ | $P_{8\_3}, P_2$ | `T3_2` (`Timer_Castanha_Descarga` 2s + `Robo_Handshake_DO10_1`) |
| **$T_4$** | **Robô em Home -> Medir 1** | $P_{8\_3}, P_2$ | $P_1, P_9$ | `Robo_Em_Home_DO10_2` |
| **$T_5$** | **Decisão NOK 1** | $P_9, P_1$ | $P_{10}, P_2$ | `OpenCV_Torno_Reprovado_NOK1` E Robô Livre |
| **$T_6$** | **Robô em Home -> Fim Refugo 1**| $P_{10}, P_2$ | $P_1, P_{11}, P_7$ | `Robo_Handshake_DO10_1` *(Libera Insp 1 $P_7$ e Robô $P_1$!)* |
| **$T_7$** | **Decisão OK 1 -> Carga Fresa** | $P_9, P_1, P_{12}$ | $P_{13\_1}, P_2$ | `OpenCV_Torno_Aprovado_OK1` E Robô Livre E Fresa Livre |
| **$T_{7\_1}$** | **Porta/Morsa Fresa Abertas** | $P_{13\_1}, P_2$ | $P_{13\_2}, P_2, P_7$ | `T7_1` (`Timer_Morsa_Abre` 2s + `Sensor_PortaFresa_Aberta`) *(Libera Insp 1 $P_7$!)* |
| **$T_{7\_2}$** | **Peça na Morsa da Fresa** | $P_{13\_2}, P_2$ | $P_{13\_3}, P_2$ | `Robo_Handshake_DO10_1` |
| **$T_8$** | **Fresa Travada + Home** | $P_{13\_3}, P_2$ | $P_1, P_{14}$ | `T8` (`Timer_Morsa_Fecha` 2s + `Sensor_PortaFresa_Fechada` + `Robo_Em_Home_DO10_2`) |
| **$T_9$** | **Fim Fresamento** | $P_{14}$ | $P_{15}$ | `LinuxCNC_FimFresamento_M30` E `Sensor_PortaFresa_Aberta` |
| **$T_{10}$** | **Inicia Descarga Fresa** | $P_{15}, P_1, P_{16}$ | $P_{17\_1}, P_2$ | Fresa Concluída + Robô Livre + Insp 2 Livre |
| **$T_{10\_1}$** | **Robô Engatou Peça na Morsa** | $P_{17\_1}, P_2$ | $P_{17\_2}, P_2, P_{12}$ | `Robo_Handshake_DO10_1` *(Libera Fresa $P_{12}$!)* |
| **$T_{10\_2}$** | **Peça na Mesa Insp 2** | $P_{17\_2}, P_2$ | $P_{17\_3}, P_2$ | `T10_2` (`Timer_Morsa_Descarga` 2s + `Robo_Handshake_DO10_1`) |
| **$T_{11}$** | **Robô em Home -> Medir 2** | $P_{17\_3}, P_2$ | $P_1, P_{18}$ | `Robo_Em_Home_DO10_2` |
| **$T_{12}$** | **Decisão OK 2 -> Palete** | $P_{18}, P_1$ | $P_{19}, P_2$ | `OpenCV_Final_Aprovado_OK2` E Robô Livre |
| **$T_{13}$** | **Robô em Home -> Peça Entregue**| $P_{19}, P_2$ | $P_1, P_{20}, P_{16}$ | `Robo_Handshake_DO10_1` *(Libera Insp 2 $P_{16}$ e Robô $P_1$!)* |
| **$T_{14}$** | **Decisão NOK 2 -> Sucata 2** | $P_{18}, P_1$ | $P_{21}, P_2$ | `OpenCV_Final_Reprovado_NOK2` E Robô Livre |
| **$T_{15}$** | **Robô em Home -> Fim Refugo 2**| $P_{21}, P_2$ | $P_1, P_{22}, P_{16}$ | `Robo_Handshake_DO10_1` *(Libera Insp 2 $P_{16}$ e Robô $P_1$!)* |
