# 📊 Parâmetros Consolidados para Simulação de Monte Carlo — Célula IFSC
**Projeto:** Célula de Manufatura Integrada com Dupla Inspeção (Torno Mirac, Fresadora Triac, Robô ABB e OpenCV)  
**Status do Documento:** Parâmetros Preenchidos e Validados com Relação Técnica $T_{\text{torno}} \ge 3 \times T_{\text{fresa}}$.  
**Data:** 30 de Setembro de 2026

---

## 1. Configuração Estatística da Simulação de Monte Carlo

| Parâmetro | Descrição | Valor Definido | Justificativa / Observação |
| :--- | :--- | :--- | :--- |
| **Número de Replicações ($N$)** | Quantidade de rodadas estocásticas completas | **`1.000 iterações`** | Suficiente para convergência pelo Teorema Central do Limite e IC confiável. |
| **Nível de Confiança** | Grau de certeza estatística para os intervalos | **`95%` ($\alpha = 0{,}05$)** | Padrão acadêmico para validação estatística de manufatura. |
| **Semente Aleatória (Seed)** | Número gerador pseudo-aleatório | **`42`** | Assegura que simulações repetidas gerem os mesmos dados de validação. |
| **Critério de Parada** | Meta de encerramento de cada iteração | **`Lote de Peças`** | Simula a produção completa de um lote programado. |
| **Tamanho do Lote Alvo** | Quantidade de peças aprovadas no Palete Final (`P20`) | **`100 peças OK`** | Permite analisar a dispersão do tempo de entrega (Makespan) e refugo total. |
| **Período de Warm-up** | Aquecimento do pipeline | **`5 peças`** | Garante que a linha atinja o estado estacionário antes da amostragem. |

---

## 2. Regime de Alimentação e Entrada de Tarugos (`P0`)

| Parâmetro | Descrição | Valor Definido | Comportamento na Simulação |
| :--- | :--- | :--- | :--- |
| **Modo de Abastecimento** | Disponibilidade no magazine de entrada | **`Contínuo / Demanda Ilimitada`** | Sempre há tarugo $\varnothing 50 \times 70\text{ mm}$ disponível no sensor de entrada. |
| **Tempo de Reposição** | Intervalo para posicionar novo tarugo | **`0.0 s`** | Novo tarugo é detectado instantaneamente assim que o robô coleta o anterior. |

---

## 3. Tempos de Usinagem das Máquinas CNC
> **Regra Técnica Aplicada:** $T_{\text{torno}} \ge 3 \times T_{\text{fresa}}$  
> • Torno Mirac: **$180{,}0\text{ s}$** ($3{,}0\text{ min}$) — Usinagem pesada de desbaste cilíndrico, rebaixos e acabamento da flange.  
> • Fresadora Triac: **$55{,}0\text{ s}$** ($0{,}91\text{ min}$) — Furação circular (4 furos) com ciclo pica-pau na flange.  
> • **Razão:** $\frac{180\text{ s}}{55\text{ s}} \approx \mathbf{3{,}27 \times}$ *(Torno é o gargalo primário da célula de manufatura)*.

| Equipamento / Operação | Lugar / Transições | Distribuição | Média ($\mu$) | Desvio Padrão ($\sigma$) | Faixa Prevista ($\pm 3\sigma$) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Torno CNC Denford Mirac PC**<br>*(Faceamento, desbaste externo e acabamento)* | **`P5`**<br>($T_1 \rightarrow T_2$) | Normal $\mathcal{N}(\mu, \sigma^2)$ | **`180.0 s`** | **`6.0 s`** | $[162.0\text{ s} \text{ a } 198.0\text{ s}]$ |
| **Fresadora CNC Denford Triac**<br>*(Furação de 4 furos na flange circular)* | **`P14`**<br>($T_8 \rightarrow T_9$) | Normal $\mathcal{N}(\mu, \sigma^2)$ | **`55.0 s`** | **`3.0 s`** | $[46.0\text{ s} \text{ a } 64.0\text{ s}]$ |

---

## 4. Tempos de Inspeção por Visão Computacional (OpenCV)

| Estação de Inspeção | Lugar / Transições | Distribuição | Média ($\mu$) | Desvio Padrão ($\sigma$) | Operação Computacional |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Câmera 1 — Pós-Torno**<br>*(Inspeção dimensional de diâmetros torneados)* | **`P9`**<br>($T_4 \rightarrow T_5 / T_7$) | Normal $\mathcal{N}(\mu, \sigma^2)$ | **`2.5 s`** | **`0.3 s`** | Captura de frame, filtragem Gaussiana, Canny e aferição de cotas por píxeis. |
| **Câmera 2 — Pós-Fresa (Final)**<br>*(Inspeção dos 4 furos e acabamento)* | **`P18`**<br>($T_{11} \rightarrow T_{12} / T_{14}$) | Normal $\mathcal{N}(\mu, \sigma^2)$ | **`3.0 s`** | **`0.4 s`** | Hough Circles para detecção de raios, circularidade e rebarbas. |

---

## 5. Tempos de Movimentação do Robô Manipulador ABB
*(Transições em que o Robô engaja: $P_1(0) \rightarrow P_2(1)$ e libera após o posicionamento)*

| Movimento do Robô | Trajeto / Transições | Lugar Ativo | Média ($\mu$) | Desvio ($\sigma$) | Descrição Cinemática |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Carga do Torno Mirac** | Entrada $\rightarrow$ Castanhas Torno ($T_0 \rightarrow T_1$) | `P4` | **`6.5 s`** | **`0.5 s`** | Pick na rampa de entrada, aproximação e clampeamento na placa. |
| **2. Descarga Torno $\rightarrow$ Insp. 1** | Torno $\rightarrow$ Estação Inspeção 1 ($T_3 \rightarrow T_4$) | `P8` | **`5.5 s`** | **`0.4 s`** | Desclampeia peça, retira do torno e posiciona no prisma da Câmera 1. |
| **3. Descarte de Sucata Torno** | Insp. 1 $\rightarrow$ Caixa Sucata Torno ($T_5 \rightarrow T_6$) | `P10` | **`4.0 s`** | **`0.3 s`** | Pega peça reprovada e descarta na caixa de sucata 1. |
| **4. Insp. 1 $\rightarrow$ Carga Fresadora** | Insp. 1 $\rightarrow$ Morsa da Fresadora ($T_7 \rightarrow T_8$) | `P13` | **`6.0 s`** | **`0.5 s`** | Pega peça aprovada da Insp. 1, entra na fresa e aperta a morsa pneumática. |
| **5. Descarga Fresa $\rightarrow$ Insp. 2** | Fresa $\rightarrow$ Cabine Inspeção 2 ($T_{10} \rightarrow T_{11}$) | `P17` | **`5.5 s`** | **`0.4 s`** | Solta a morsa, retira peça fresada e deposita na mesa rotativa da Câmera 2. |
| **6. Descarga Final Palete OK** | Insp. 2 $\rightarrow$ Palete Aprovadas ($T_{12} \rightarrow T_{13}$) | `P19` | **`5.0 s`** | **`0.4 s`** | Pega peça aprovada e empilha na matriz do palete final. |
| **7. Descarte de Sucata Fresa** | Insp. 2 $\rightarrow$ Caixa Sucata Fresa ($T_{14} \rightarrow T_{15}$) | `P21` | **`4.0 s`** | **`0.3 s`** | Pega peça reprovada na furação e descarta na caixa de sucata 2. |

---

## 6. Taxas de Qualidade e Probabilidades de Decisão (Ramos Estocásticos)

| Portão de Inspeção | Decisão / Ramo | Transição | Probabilidade ($P$) | Causa Típica do Processo |
| :--- | :--- | :--- | :--- | :--- |
| **Inspeção 1 (Pós-Torno)** | **Aprovada (OK 1)** $\rightarrow$ Fresa Triac | `T7` | **`94.0%` ($0{,}94$)** | Diâmetros e concentricidade dentro da tolerância de $\pm 0{,}05\text{ mm}$. |
| | **Reprovada (NOK 1)** $\rightarrow$ Sucata 1 | `T5` | **`6.0%` ($0{,}06$)** | Desgaste de inserto de torneamento, diâmetro fora de cota ou acabamento ruim. |
| **Inspeção 2 (Pós-Fresa - Final)** | **Aprovada Final (OK 2)** $\rightarrow$ Palete OK | `T12` | **`97.0%` ($0{,}97$)** | 4 furos coaxiais com diâmetro correto (H7) e sem rebarba. |
| | **Reprovada Final (NOK 2)** $\rightarrow$ Sucata 2 | `T14` | **`3.0%` ($0{,}03$)** | Desvio de passo entre furos, quebra de broca ou furo ovalizado. |

* **Yield Global da Célula (Rendimento de Primeira Passagem - FPY):**  
  $$Y_{\text{global}} = P_{\text{OK1}} \times P_{\text{OK2}} = 0{,}94 \times 0{,}97 = \mathbf{91{,}18\%}$$
  *(Em um lote de 100 peças boas finalizadas, a célula consome em média $\approx 110$ tarugos brutos).*

---

## 7. Métricas de Saída Esperadas da Simulação (KPIs de Desempenho)

A simulação de Monte Carlo extrairá estatisticamente:
1. **Makespan Total:** Tempo total de execução do lote de 100 peças (Média, Desvio e Percentil 95%).
2. **Throughput Médio da Célula:** Taxa horária de produção de peças aprovadas [peças/h].
3. **Taxa de Utilização das Máquinas:**
   - Taxa de Ocupação do Torno Mirac (`P5`): esperada em **$\approx 85\% - 92\%$** (Gargalo primário da célula).
   - Taxa de Ocupação da Fresadora Triac (`P14`): esperada em **$\approx 26\% - 32\%$** (Capacidade ociosa significativa).
   - Taxa de Ocupação do Robô Manipulador (`P2`): esperada em **$\approx 15\% - 20\%$**.
4. **Volume de Refugo e Custo de Descarte:** Média de peças perdidas na Sucata 1 (`P11`) e Sucata 2 (`P22`).
5. **Impacto do Desacoplamento pela Estação de Inspeção 1:** O fato da Inspeção 1 liberar o Torno (`P3`) antes de aguardar a Fresadora (`P12`) evita o travamento prematuro da máquina gargalo.
