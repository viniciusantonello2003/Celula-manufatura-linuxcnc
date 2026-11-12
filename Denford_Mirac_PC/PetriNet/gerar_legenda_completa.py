# 📖 Dicionário e Legenda Técnica da Rede de Petri — Célula de Manufatura IFSC
## Modelo Espelho Direto 1:1 para Programação Ladder (Sem Sub-rotinas)

**Projeto:** Célula de Manufatura Flexível Integrada — IFSC  
**Equipamentos:** Torno CNC Denford Mirac PC (LinuxCNC), Fresadora CNC Denford Triac (LinuxCNC), Robô Manipulador Industrial ABB IRB 120, Duas Estações de Visão Computacional OpenCV, Bancada de Entrada e Paletes de Saída/Refugo.  
**Arquitetura:** Rede de Petri Lugar/Transição P/T Net 1-Safe ($M(P) \le 1$), composta por **37 Lugares** e **31 Transições**, mapeada termo a termo para degraus de auto-retenção (Selo) no Ladder.

---

### 1. Filosofia de Mapeamento 1:1 (Rede de Petri $\leftrightarrow$ Ladder)
* **Cada Lugar ($P_n$):** Representa exatamente uma **Memória de Estado ($M_n$)** com retenção em Ladder e aciona diretamente uma **Ação/Saída Física** (`OTE(P_n)`).
* **Cada Transição ($T_n$):** Representa o intertravamento booleano instantâneo de sensores externos e confirmações físicas (`XIC` dos sensores) que transfere a marcação do estado anterior para o posterior.
* **Sem Sub-rotinas:** Todas as micro-operações mecânicas (abertura de portas, acionamento de placas/morsas pneumáticas, translado do robô e retorno para Home) são modeladas explicitamente na Rede de Petri e no Ladder.

---

### 2. Tabela Completa de Lugares (37 Lugares)

| ID | Nome do Lugar | Tipo | Ação / Saída Física no Ladder |
| :---: | :--- | :---: | :--- |
| **$P_0$** | **Peça Detectada na Entrada** | Buffer | Sinal de tarugo bruto aguardando alimentação. |
| **$P_1$** | **Robô ABB Livre** | Recurso | Robô em Home / Repouso ($M(P_1) + M(P_2) = 1$). |
| **$P_2$** | **Robô ABB Operando** | Estado Recurso | Robô em movimento / garra atuando. |
| **$P_3$** | **Torno Mirac Livre** | Recurso Máquina | Torno pronto para receber carga. |
| **$P_{4\_1}$** | **Torno: Abre Porta e Castanha** | Operação | `Out_Torno_AbrirPorta` + `Out_Torno_AbrirCastanha` |
| **$P_{4\_2}$** | **Robô: Alimenta Torno** | Operação | `Out_Robo_Rot1_AlimentaTorno` |
| **$P_{4\_3}$** | **Torno: Fecha Castanha e Porta** | Operação | `Out_Torno_FecharCastanha` + `Out_Robo_Home` + `Out_Torno_FecharPorta` |
| **$P_5$** | **Torneamento em Andamento** | Processamento | `Out_Torno_CycleStart` (G-Code LinuxCNC) |
| **$P_6$** | **Torno Concluído** | Estado | Aguarda descarregamento pelo robô. |
| **$P_7$** | **Estação Inspeção 1 Livre** | Recurso Buffer | Berço da Câmera 1 desocupado. |
| **$P_{8\_1}$** | **Robô Pega Peça no Torno** | Operação | `Out_Robo_PegarTorno` + `Out_Torno_AbrirCastanha` |
| **$P_{8\_2}$** | **Robô Translada Torno $\rightarrow$ Insp 1** | Operação | `Out_Robo_Rot2_TornoInsp1` *(Libera Torno $P_3$)* |
| **$P_{8\_3}$** | **Robô Solta na Insp 1 e Recua** | Operação | `Out_Robo_SoltarInsp1` + `Out_Robo_Home` |
| **$P_9$** | **Inspeção 1 em Andamento (OpenCV)** | Sensorial | `Out_Cam1_Inspecionar` (Afere diâmetros) |
| **$P_{10\_1}$** | **Robô Pega Refugo 1 na Insp 1** | Operação | `Out_Robo_PegarRefugo1` |
| **$P_{10\_2}$** | **Robô Translada p/ Caixa Sucata 1** | Operação | `Out_Robo_Rot3_Sucata1` *(Libera Insp 1 $P_7$)* |
| **$P_{10\_3}$** | **Robô Solta Refugo 1 e Recua** | Operação | `Out_Robo_SoltarSucata1` + `Out_Robo_Home` |
| **$P_{11}$** | **Caixa de Sucata do Torno** | Depósito | Depósito de refugo 1 (Contador NOK 1). |
| **$P_{12}$** | **Fresadora Triac Livre** | Recurso Máquina | Fresadora pronta para receber carga. |
| **$P_{13\_1}$** | **Fresa: Abre Porta e Morsa** | Operação | `Out_Fresa_AbrirPorta` + `Out_Fresa_AbrirMorsa` |
| **$P_{13\_2}$** | **Robô: Alimenta Fresadora** | Operação | `Out_Robo_Rot4_AlimentaFresa` *(Libera Insp 1 $P_7$)* |
| **$P_{13\_3}$** | **Fresa: Fecha Morsa e Porta** | Operação | `Out_Fresa_FecharMorsa` + `Out_Robo_Home` + `Out_Fresa_FecharPorta` |
| **$P_{14}$** | **Fresamento em Andamento** | Processamento | `Out_Fresa_CycleStart` (G-Code 4 Furos) |
| **$P_{15}$** | **Fresamento Concluído** | Estado | Aguarda descarregamento pelo robô. |
| **$P_{16}$** | **Estação Inspeção 2 Livre** | Recurso Buffer | Mesa da Câmera 2 desocupada. |
| **$P_{17\_1}$** | **Robô Pega Peça na Fresa** | Operação | `Out_Robo_PegarFresa` + `Out_Fresa_AbrirMorsa` |
| **$P_{17\_2}$** | **Robô Translada Fresa $\rightarrow$ Insp 2** | Operação | `Out_Robo_Rot5_FresaInsp2` *(Libera Fresa $P_{12}$)* |
| **$P_{17\_3}$** | **Robô Solta na Insp 2 e Recua** | Operação | `Out_Robo_SoltarInsp2` + `Out_Robo_Home` |
| **$P_{18}$** | **Inspeção 2 em Andamento (OpenCV)** | Sensorial | `Out_Cam2_Inspecionar` (Afere furos) |
| **$P_{19\_1}$** | **Robô Pega Peça Boa na Insp 2** | Operação | `Out_Robo_PegarInsp2` |
| **$P_{19\_2}$** | **Robô Translada p/ Palete OK** | Operação | `Out_Robo_Rot6_PaleteOK` *(Libera Insp 2 $P_{16}$)* |
| **$P_{19\_3}$** | **Robô Solta no Palete e Recua** | Operação | `Out_Robo_SoltarPalete` + `Out_Robo_Home` |
| **$P_{20}$** | **Palete de Peças Aprovadas** | Depósito | Depósito de produto final (Contador OK 2). |
| **$P_{21\_1}$** | **Robô Pega Refugo 2 na Insp 2** | Operação | `Out_Robo_PegarRefugo2` |
| **$P_{21\_2}$** | **Robô Translada p/ Caixa Sucata 2** | Operação | `Out_Robo_Rot7_Sucata2` *(Libera Insp 2 $P_{16}$)* |
| **$P_{21\_3}$** | **Robô Solta Refugo 2 e Recua** | Operação | `Out_Robo_SoltarSucata2` + `Out_Robo_Home` |
| **$P_{22}$** | **Caixa de Sucata da Fresadora** | Depósito | Depósito de refugo 2 (Contador NOK 2). |

---

### 3. Tabela Completa de Transições e Sensores de Intertravamento (31 Transições)

| ID | Nome da Transição | Entradas ($T_{in}$) | Saídas ($T_{out}$) | Sensores Físicos / Condição de Disparo |
| :---: | :--- | :--- | :--- | :--- |
| **$T_{In}$** | **Sensor Peça Entrada** | $P_0 == 0$ | $P_0$ | `In_Sensor_Peca == 1` E `T_Start == 1` |
| **$T_0$** | **Inicia Carga Torno** | $P_0, P_1, P_3$ | $P_{4\_1}, P_2$ | Peça em $P_0$ + Robô Livre + Torno Livre |
| **$T_{0\_1}$** | **Porta/Castanha Torno Abertas** | $P_{4\_1}, P_2$ | $P_{4\_2}, P_2$ | `In_Torno_PortaAberta` E `In_Torno_CastanhaAberta` |
| **$T_{0\_2}$** | **Tarugo Posicionado na Placa** | $P_{4\_2}, P_2$ | $P_{4\_3}, P_2$ | `In_Robo_PecaNaPlaca` |
| **$T_1$** | **Torno Travado + Home** | $P_{4\_3}, P_2$ | $P_1, P_5$ | `In_Torno_CastanhaFechada` E `In_Torno_PortaFechada` E `In_Robo_Home` |
| **$T_2$** | **Fim Torneamento** | $P_5$ | $P_6$ | `In_Torno_M30` E `In_Torno_PortaAberta` |
| **$T_3$** | **Inicia Descarga Torno** | $P_6, P_1, P_7$ | $P_{8\_1}, P_2$ | Torno Concluído + Robô Livre + Insp 1 Livre |
| **$T_{3\_1}$** | **Castanha Aberta + Peça Pega** | $P_{8\_1}, P_2$ | $P_{8\_2}, P_2, P_3$ | `In_Torno_CastanhaAberta` E `In_Robo_SeguraPeca` *(Libera Torno $P_3$!)* |
| **$T_{3\_2}$** | **Peça no Berço Insp 1** | $P_{8\_2}, P_2$ | $P_{8\_3}, P_2$ | `In_Insp1_PecaPresente` |
| **$T_4$** | **Robô em Home $\rightarrow$ Medir 1** | $P_{8\_3}, P_2$ | $P_1, P_9$ | `In_Robo_Home` |
| **$T_5$** | **Decisão NOK 1** | $P_9, P_1$ | $P_{10\_1}, P_2$ | `In_Cam1_Reprovado_NOK` E Robô Livre |
| **$T_{5\_1}$** | **Refugo 1 Seguro** | $P_{10\_1}, P_2$ | $P_{10\_2}, P_2$ | `In_Robo_SeguraPeca` |
| **$T_{5\_2}$** | **Peça sobre Sucata 1** | $P_{10\_2}, P_2$ | $P_{10\_3}, P_2, P_7$ | `In_Robo_PosicaoSucata1` *(Libera Insp 1 $P_7$!)* |
| **$T_6$** | **Robô em Home $\rightarrow$ Fim Refugo 1**| $P_{10\_3}, P_2$ | $P_1, P_{11}$ | `In_Robo_Home` |
| **$T_7$** | **Decisão OK 1 $\rightarrow$ Carga Fresa** | $P_9, P_1, P_{12}$ | $P_{13\_1}, P_2$ | `In_Cam1_Aprovado_OK` E Robô Livre E Fresa Livre |
| **$T_{7\_1}$** | **Porta/Morsa Fresa Abertas** | $P_{13\_1}, P_2$ | $P_{13\_2}, P_2, P_7$ | `In_Fresa_PortaAberta` E `In_Fresa_MorsaAberta` *(Libera Insp 1 $P_7$!)* |
| **$T_{7\_2}$** | **Peça na Morsa da Fresa** | $P_{13\_2}, P_2$ | $P_{13\_3}, P_2$ | `In_Robo_PecaNaMorsa` |
| **$T_8$** | **Fresa Travada + Home** | $P_{13\_3}, P_2$ | $P_1, P_{14}$ | `In_Fresa_MorsaFechada` E `In_Fresa_PortaFechada` E `In_Robo_Home` |
| **$T_9$** | **Fim Fresamento** | $P_{14}$ | $P_{15}$ | `In_Fresa_M30` E `In_Fresa_PortaAberta` |
| **$T_{10}$** | **Inicia Descarga Fresa** | $P_{15}, P_1, P_{16}$ | $P_{17\_1}, P_2$ | Fresa Concluída + Robô Livre + Insp 2 Livre |
| **$T_{10\_1}$** | **Morsa Aberta + Peça Pega** | $P_{17\_1}, P_2$ | $P_{17\_2}, P_2, P_{12}$ | `In_Fresa_MorsaAberta` E `In_Robo_SeguraPeca` *(Libera Fresa $P_{12}$!)* |
| **$T_{10\_2}$** | **Peça na Mesa Insp 2** | $P_{17\_2}, P_2$ | $P_{17\_3}, P_2$ | `In_Insp2_PecaPresente` |
| **$T_{11}$** | **Robô em Home $\rightarrow$ Medir 2** | $P_{17\_3}, P_2$ | $P_1, P_{18}$ | `In_Robo_Home` |
| **$T_{12}$** | **Decisão OK 2 $\rightarrow$ Palete** | $P_{18}, P_1$ | $P_{19\_1}, P_2$ | `In_Cam2_Aprovado_OK` E Robô Livre |
| **$T_{12\_1}$** | **Peça Conforme Segura** | $P_{19\_1}, P_2$ | $P_{19\_2}, P_2$ | `In_Robo_SeguraPeca` |
| **$T_{12\_2}$** | **Robô sobre Palete OK** | $P_{19\_2}, P_2$ | $P_{19\_3}, P_2, P_{16}$ | `In_Robo_PosicaoPalete` *(Libera Insp 2 $P_{16}$!)* |
| **$T_{13}$** | **Robô em Home $\rightarrow$ Peça Entregue**| $P_{19\_3}, P_2$ | $P_1, P_{20}$ | `In_Robo_Home` |
| **$T_{14}$** | **Decisão NOK 2 $\rightarrow$ Sucata 2** | $P_{18}, P_1$ | $P_{21\_1}, P_2$ | `In_Cam2_Reprovado_NOK` E Robô Livre |
| **$T_{14\_1}$** | **Refugo 2 Seguro** | $P_{21\_1}, P_2$ | $P_{21\_2}, P_2$ | `In_Robo_SeguraPeca` |
| **$T_{14\_2}$** | **Robô sobre Sucata 2** | $P_{21\_2}, P_2$ | $P_{21\_3}, P_2, P_{16}$ | `In_Robo_PosicaoSucata2` *(Libera Insp 2 $P_{16}$!)* |
| **$T_{15}$** | **Robô em Home $\rightarrow$ Fim Refugo 2**| $P_{21\_3}, P_2$ | $P_1, P_{22}$ | `In_Robo_Home` |
"""

with open("c:/Users/compu/Documents/Vinicius/SSH_linuxCNC/Denford_Mirac_PC/PetriNet/Legenda_Lugares_e_Transicoes.md", "w", encoding="utf-8") as f:
    f.write(legenda_md)

print("Legenda_Lugares_e_Transicoes.md gerada com sucesso!")
