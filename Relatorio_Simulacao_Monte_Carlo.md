# 📈 Relatório Executivo: Simulação de Monte Carlo & Análise de Riscos
**Célula de Manufatura Integrada IFSC (Torno Mirac, Fresadora Triac, Robô ABB e Dupla Inspeção)**  
**Simulação:** 1.000 Replicações Estocásticas independentes para Lote de 100 peças Aprovadas  
**Data:** 30 de Setembro de 2026 | **Semente (Seed):** 42 | **Nível de Confiança:** 95%

---

## 1. Quadro de Resultados e Indicadores Globais (Cenário Nominal)

| Indicador de Desempenho (KPI) | Média ($\mu$) | Desvio Padrão ($\sigma$) | Intervalo de Confiança (95%) | Unidade |
| :--- | :--- | :--- | :--- | :--- |
| **Tempo Total do Lote (Makespan)** | **21.138,89** | 625,84 | [21.100,10 ; 21.177,68] | segundos (≈ 5h 52min) |
| **Throughput / Vazão da Célula** | **17,04** | 0,50 | [17,01 ; 17,08] | peças boas / hora |
| **Taxa de Ocupação do Torno Mirac (`P5`)** | **93,74%** | 0,38% | [93,72% ; 93,77%] | % tempo usinando (GARGALO) |
| **Taxa de Ocupação da Fresa Triac (`P14`)** | **26,81%** | 0,85% | [26,76% ; 26,86%] | % tempo usinando |
| **Taxa de Utilização do Robô ABB (`P2`)** | **14,41%** | 0,18% | [14,40% ; 14,42%] | % tempo movimentando |
| **Consumo Total de Tarugos Brutos** | **110,67** | 3,74 | [110,44 ; 110,91] | tarugos para 100 peças OK |
| **Refugo no Torno (Sucata 1 - `P11`)** | **6,64** | 2,52 | [6,48 ; 6,79] | peças descartadas |
| **Refugo na Fresa (Sucata 2 - `P22`)** | **3,04** | 1,73 | [2,93 ; 3,14] | peças descartadas |
| **Yield Global Efetivo (FPY)** | **90,36%** | 3,05% | [90,17% ; 90,55%] | % aproveitamento global |
| **Violação de 1-Safe ($M(P) > 1$)** | **0** | 0 | 100% Conforme | ocorrências |
| **Deadlocks / Travamentos Detectados** | **0** | 0 | 100% Conforme | ocorrências |

---

## 2. Alertas Críticos e Casos que Merecem Atenção (Risk Assessment)

Durante a simulação e os testes de estresse com combinações assíncronas, identificamos **3 pontos que merecem atenção redobrada no projeto**:

### ⚠️ Alerta 1: Risco de Falso Descarte na Decisão da Inspeção 1 (Transições T5 vs T7)
* **Diagnóstico:** Na topologia da Rede de Petri, o lugar de inspeção `P9` tem duas saídas: `T5` (Sucata Torno) e `T7` (Avançar para Fresadora).
  * `T5` requer apenas: $\{P_9, P_1\}$ (Peça na inspeção + Robô livre).
  * `T7` requer: $\{P_9, P_1, P_{12}\}$ (Peça na inspeção + Robô livre + **Fresadora Triac Livre**).
* **O Perigo Encontrado:** Se a peça for inspecionada pela Câmera 1 e for **APROVADA (OK 1)**, mas a Fresadora ainda estiver usinando a peça anterior ($P_{12} = 0$), a transição $T_7$ estará momentaneamente desabilitada. Se o algoritmo do supervisório ou CLP consultar apenas a prontidão dos lugares da rede sem consultar a variável de estado de visão computacional, ele encontrará $T_5$ "habilitada" e poderá **descartar uma peça perfeita na caixa de sucata**!
* **Ação Corretiva Recomendada:** No software supervisório (Ponte Python / LinuxCNC / CLP), garanta que $T_5$ só seja disparada mediante confirmação explícita de `FLAG_INSPECAO_1 == NOK`. Quando for `OK`, force o supervisor a reter a peça em `P9` até que $P_{12} == 1$.

---

### ⚠️ Alerta 2: Bloqueio Acumulado na Estação de Inspeção 1 (412 segundos/lote)
* **Diagnóstico:** A simulação mediu que, ao longo de 100 peças, a peça aprovada na Inspeção 1 fica retida esperando a liberação da fresadora por um tempo acumulado de **412,19 segundos**.
* **Comportamento em Linha Balanceada:** No teste de estresse onde o tempo de torno foi reduzido (Torno 60s vs Fresa 55s), a Inspeção 1 gerou **Bloqueio por Efeito Chicote (Backpressure)** no Torno Mirac por **82,30 segundos** (o Torno concluiu a usinagem, mas não pôde descarregar porque a Inspeção 1 ainda estava ocupada).
* **Conclusão:** Como o Torno nominal ($180s$) é muito mais lento que a Fresa ($55s$), a célula opera de forma suave. Mas se no futuro a usinagem no torno for acelerada ou a fresa demorar mais, a Estação de Inspeção 1 se tornará o gargalo de transferência.

---

### ⚠️ Alerta 3: Política de Prioridade de Atendimento do Robô ABB
* **Diagnóstico:** Há até 7 transições disputando o Robô Livre ($P_1$) simultaneamente.
* **Comparação de Políticas Simuladas:**
  * **Downstream-First (Priorizar saída / descarte):** Makespan de 21.196 s. Garante que peças prontas desocupem as máquinas rapidamente.
  * **Upstream-First (Priorizar entrada / Torno):** Makespan de 21.204 s. Sem ganhos significativos, mas com maior chance de acúmulo interno.
  * **Random / FIFO Arbitrário:** Makespan de 21.172 s.
* **Recomendação:** Adote a política **Downstream-First** no supervisor: `T12/T14` (Palete/Sucata 2) > `T10` (Fresa para Insp 2) > `T7/T5` (Insp 1 para Fresa/Sucata 1) > `T3` (Torno para Insp 1) > `T0` (Carregar Torno). Isso zera qualquer risco de intertravamento.

---

## 3. Síntese do Estresse com Refugo Elevado (25% Torno / 15% Fresa)

Caso ocorram falhas severas de ferramenta ou fornecimento de tarugos fora de especificação:
* O tempo para entregar 100 peças boas sobe de **5h 52min para 8h 24min (+43%)**.
* O consumo de matéria-prima dispara de **110 para 158 tarugos**.
* O robô dobra suas viagens para as caixas de sucata (`T5` e `T14`), mas a rede permanece 1-Safe e livre de deadlocks.
