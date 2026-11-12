# 📖 Dicionário e Legenda Técnica da Rede de Petri — Célula de Manufatura IFSC

**Projeto:** Célula de Manufatura Flexível Integrada com Dupla Inspeção por Visão Computacional  
**Equipamentos:** Torno CNC Denford Mirac PC (LinuxCNC), Fresadora CNC Denford Triac (LinuxCNC), Robô Manipulador Industrial ABB IRB 120, Duas Estações de Visão Computacional OpenCV, Bancada de Entrada e Paletes de Saída/Refugo.  
**Modelo Formal:** Rede de Petri Lugar/Transição P/T Net 1-Safe ($M(P) \le 1$) compatível com PIPE 2.5 (`CelulaPI4.xml`).  
**Data:** 30 de Setembro de 2026  

---

## 1. Visão Geral da Arquitetura da Rede de Petri

A célula de manufatura possui **25 Lugares** ($P_0$ a $P_3$, sub-estados $P_{4\_1}, P_{4\_2}, P_{4\_3}$ e $P_5$ a $P_{22}$) e **19 Transições** ($T_{In}, T_0, T_{0\_1}, T_{0\_2}$ e $T_1$ a $T_{15}$), estruturada como um **espelho direto 1:1 para o programa Ladder** (sem necessidade de sub-rotinas):
1. **Concorrência Plena:** O Torno CNC pode usinar um novo tarugo ($P_5$) simultaneamente enquanto a Fresadora CNC usina uma peça intermediária ($P_{14}$) e o robô manipula materiais ou aguarda ($P_1$).
2. **Propriedade 1-Safe:** Nenhum lugar da rede ultrapassa 1 token ($M(P_x) \le 1$), garantindo ausência de transbordamento de buffers e integridade física das máquinas.
3. **Exclusão Mútua Estrita do Robô:** O Robô ABB possui apenas dois estados globais que se alternam estritamente: Livre ($P_1$) ou Operando ($P_2$), satisfazendo o invariante $M(P_1) + M(P_2) = 1$.
4. **Desacoplamento e Dupla Inspeção:**
   - **Inspeção 1 (Pós-Torno):** Câmera OpenCV afere os diâmetros usinados. Se conforme ($T_7$), segue para a Fresadora; se não conforme ($T_5$), é descartada na Caixa de Sucata 1 ($P_{11}$). A estação libera o Torno ($P_3$) antes da usinagem na fresa, evitando que o torno (máquina gargalo) fique travado aguardando o estágio posterior.
   - **Inspeção 2 (Pós-Fresadora / Final):** Câmera OpenCV afere o padrão circular dos 4 furos e acabamento. Se conforme ($T_{12}$), segue para o Palete Final ($P_{20}$); se não conforme ($T_{14}$), é descartada na Caixa de Sucata 2 ($P_{22}$).

---

## 2. Tabela de Legenda Resumida dos Lugares ($P_0$ a $P_{22}$)

| ID | Nome do Lugar | Tipo de Lugar | $M_0$ | Entradas ($T_{in}$) | Saídas ($T_{out}$) | Função Principal no Sistema |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **$P_0$** | **Peça Detectada na Entrada** | Estado / Buffer | `0` | $T_{In}$ | $T_0$ | Presença de tarugo cilíndrico bruto ($\varnothing 50 \times 70\text{ mm}$) detectado pelo sensor de entrada aguardando carga. |
| **$P_1$** | **Robô ABB Livre** | Recurso Compartilhado | `1` | $T_1, T_4, T_6, T_8, T_{11}, T_{13}, T_{15}$ | $T_0, T_3, T_5, T_7, T_{10}, T_{12}, T_{14}$ | Robô em posição de repouso (Home) ou disponível para novas tarefas de transporte. |
| **$P_2$** | **Robô ABB Operando** | Estado de Recurso | `0` | $T_0, T_3, T_5, T_7, T_{10}, T_{12}, T_{14}$ | $T_1, T_4, T_6, T_8, T_{11}, T_{13}, T_{15}$ | Robô executando trajetória com atuador ou manipulando peça no espaço de trabalho. |
| **$P_3$** | **Torno Mirac Livre** | Recurso / Máquina | `1` | $T_3$ | $T_0$ | Torno CNC desocupado e pronto para iniciar sequência de carga. |
| **$P_{4\_1}$** | **Abrir Porta e Castanha Torno** | Preparação Máquina | `0` | $T_0$ | $T_{0\_1}$ | Comanda abertura da porta de proteção e abertura da placa de 3 castanhas do Torno Mirac. |
| **$P_{4\_2}$** | **Robô Alimenta Torno** | Operação em Andamento | `0` | $T_{0\_1}$ | $T_{0\_2}$ | Comanda rotina do Robô ABB para pegar o tarugo na bancada e posicionar na placa do torno. |
| **$P_{4\_3}$** | **Fechar Castanha e Porta Torno** | Fixação e Recuo | `0` | $T_{0\_2}$ | $T_1$ | Comanda fechamento da castanha, recuo do robô para Home e fechamento da porta do torno. |
| **$P_5$** | **Torneamento em Andamento** | Processamento Máquina | `0` | $T_1$ | $T_2$ | Execução autônoma do programa G-code no LinuxCNC (faceamento, desbaste e perfilamento). |
| **$P_6$** | **Torneamento Concluído** | Estado / Fim de Ciclo | `0` | $T_2$ | $T_3$ | Torno parado com porta aberta, flange usinada aguardando descarregamento pelo robô. |
| **$P_7$** | **Estação Inspeção 1 Livre** | Recurso / Buffer | `1` | $T_6, T_7$ | $T_3$ | Berço da Câmera 1 (OpenCV) desocupado e calibrado para receber nova peça. |
| **$P_8$** | **Transporte Torno $\rightarrow$ Insp. 1** | Movimento de Carga | `0` | $T_3$ | $T_4$ | Robô retirando a peça usinada do torno e trasladando até a mesa de visão 1. |
| **$P_9$** | **Inspeção 1 em Andamento** | Análise Sensorial | `0` | $T_4$ | $T_5, T_7$ | Câmera 1 capturando imagem e algoritmo OpenCV aferindo diâmetros e tolerâncias dimensionais. |
| **$P_{10}$** | **Transporte Sucata Torno** | Movimento de Descarte | `0` | $T_5$ | $T_6$ | Robô recolhendo peça reprovada no torno e levando em direção à Caixa de Refugo 1. |
| **$P_{11}$** | **Caixa de Sucata do Torno** | Depósito / Refugo | `0` | $T_6$ | — | Armazenamento de peças rejeitadas na 1ª inspeção dimensional. |
| **$P_{12}$** | **Fresadora Triac Livre** | Recurso / Máquina | `1` | $T_{10}$ | $T_7$ | Fresadora CNC Triac desocupada, morsa aberta e porta aberta aguardando nova peça. |
| **$P_{13}$** | **Carga da Fresadora Triac** | Operação em Andamento | `0` | $T_7$ | $T_8$ | Robô inserindo peça aprovada na morsa pneumática da Fresadora Triac. |
| **$P_{14}$** | **Fresamento em Andamento** | Processamento Máquina | `0` | $T_8$ | $T_9$ | Execução autônoma do programa G-code na fresadora (ciclo pica-pau dos 4 furos da flange). |
| **$P_{15}$** | **Fresamento Concluído** | Estado / Fim de Ciclo | `0` | $T_9$ | $T_{10}$ | Fresadora parada, porta aberta e furos prontos aguardando descarregamento. |
| **$P_{16}$** | **Estação Inspeção 2 Livre** | Recurso / Buffer | `1` | $T_{13}, T_{15}$ | $T_{10}$ | Cabine de Inspeção Final (OpenCV) livre para receber peça furada. |
| **$P_{17}$** | **Transporte Fresa $\rightarrow$ Insp. 2** | Movimento de Carga | `0` | $T_{10}$ | $T_{11}$ | Robô retirando a peça da morsa da fresadora e trasladando até a Cabine de Inspeção 2. |
| **$P_{18}$** | **Inspeção 2 em Andamento** | Análise Sensorial | `0` | $T_{11}$ | $T_{12}, T_{14}$ | Câmera 2 capturando imagem e algoritmo OpenCV (Hough Circles) aferindo furos e rebarbas. |
| **$P_{19}$** | **Transporte Palete Saída** | Movimento de Entrega | `0` | $T_{12}$ | $T_{13}$ | Robô transportando flange totalmente aprovada em direção ao Palete Final. |
| **$P_{20}$** | **Palete de Peças Aprovadas** | Depósito / Produto Final | `0` | $T_{13}$ | — | Matriz de armazenamento de peças acabadas conformes (Yield Positivo da célula). |
| **$P_{21}$** | **Transporte Sucata Fresa** | Movimento de Descarte | `0` | $T_{14}$ | $T_{15}$ | Robô recolhendo peça com defeito de furação e levando até a Caixa de Refugo 2. |
| **$P_{22}$** | **Caixa de Sucata da Fresa** | Depósito / Refugo | `0` | $T_{15}$ | — | Armazenamento de peças rejeitadas na 2ª inspeção (furação/acabamento). |

---

## 3. Detalhamento Operacional de Cada Lugar ($P_0$ a $P_{22}$)

### $P_0$ — Bancada de Entrada / Alimentação de Tarugos
* **Descrição Física:** Sensor indutivo/óptico montado na rampa gravimétrica de entrada que acusa a existência de tarugo cilíndrico de alumínio ($\varnothing 50 \times 70\text{ mm}$) posicionado no batente de pega.
* **Comportamento Lógico:** Contém marcação $M(P_0)=1$ sempre que um tarugo estiver aguardando ser carregado. Dispara $T_0$ assim que o Robô e o Torno estiverem disponíveis.
* **Sinais Associados:** Sensor `sensor_tarugo_in == 1`.

### $P_1$ — Robô Manipulador ABB Livre (Estado de Repouso / Standby)
* **Descrição Física:** O braço robótico ABB IRB 120 está na posição central de repouso ("Home position"), fora dos envelopes de colisão das portas do Torno, Fresadora e Cabines de Visão.
* **Comportamento Lógico:** Recurso de intertravamento binário. Habilita qualquer transição de transporte que exija a intervenção do manipulador ($T_0, T_3, T_5, T_7, T_{10}, T_{12}, T_{14}$).
* **Condição de Segurança:** $M(P_1) + M(P_2) = 1$. Se $M(P_1)=1$, o robô está desengajado de qualquer máquina.

### $P_2$ — Robô Manipulador ABB Operando (Em Execução de Trajetória)
* **Descrição Física:** Motores do robô em movimento com servomotores acionados, efetuando aproximação, pega com ventosa/garra pneumática, transporte interpolado ou depósito de material.
* **Comportamento Lógico:** Impede que o robô seja convocado para outra tarefa simultânea, garantindo a atomicidade cinemática das manipulações na célula.

### $P_3$ — Torno CNC Denford Mirac PC Livre (Aguardando Carga)
* **Descrição Física:** O torno encontra-se limpo, fuso parado ($S=0$), bomba de refrigerante desligada ($M9$), porta de acesso aberta por cilindro pneumático e castanhas recuadas (placa aberta).
* **Comportamento Lógico:** Permite que a transição de carregamento $T_0$ seja sensibilizada. Sinaliza ao supervisor que a máquina gargalo está disponível para iniciar novo ciclo.

### $P_4$ — Carga do Torno Mirac em Andamento
* **Descrição Física:** Garra do robô adentra a cabine do Torno Mirac, assenta o tarugo contra o encosto axial da placa de castanhas e aguarda a confirmação de clampeamento pneumático.
* **Comportamento Lógico:** Estado intermediário de acoplamento entre o Robô ($P_2$) e o Torno. A transição $T_1$ só disparará quando as castanhas reportarem curso fechado e pressão nominal.

### $P_5$ — Torneamento da Flange em Andamento no Torno Mirac
* **Descrição Física:** Porta pneumática do torno fechada e travada por sensor de segurança. Fuso acionado a 2.000 RPM sob comando do LinuxCNC, executando interpolação dos eixos X e Z para faceamento, desbaste externo escalonado e acabamento com raio de concordância ($\approx 180{,}0\text{ s}$).
* **Comportamento Lógico:** Robô fica totalmente desengajado ($P_1=1$). O LinuxCNC controla o avanço do G-code de forma autônoma via HAL/Modbus.

### $P_6$ — Torneamento Concluído no Torno Mirac
* **Descrição Física:** Fim do ciclo de corte (G-code atinge `M30`). O fuso para com freio dinâmico, o fluido de corte é interrompido e o cilindro pneumático abre a porta do torno.
* **Comportamento Lógico:** A peça usinada permanece presa nas castanhas até que o Robô esteja livre ($P_1$) e a Estação de Inspeção 1 esteja desocupada ($P_7$) para disparar $T_3$.

### $P_7$ — Estação de Inspeção 1 (OpenCV Pós-Torno) Livre
* **Descrição Física:** Prisma em "V" de apoio sob a Câmera 1 desocupado, iluminação polarizada em standby, sem presença de componentes no campo de visão.
* **Comportamento Lógico:** Buffer unitário entre o Torno e a Fresadora. Garante que o Torno possa descarregar sua peça ($T_3$) mesmo que a Fresadora Triac ainda esteja ocupada executando sua usinagem.

### $P_8$ — Transporte da Peça Usinada do Torno para Inspeção 1
* **Descrição Física:** Garra do robô segura a flange torneada, a placa abre, o robô retira a peça para fora do torno e translada a trajetória interpolada até a mesa de visão 1.
* **Comportamento Lógico:** Durante esta fase, o Torno já foi desocupado ($P_3=1$), viabilizando o carregamento de uma nova peça na máquina gargalo.

### $P_9$ — Inspeção Dimensional 1 em Andamento (Câmera OpenCV)
* **Descrição Física:** A peça repousa no prisma de medição. A Câmera industrial 1 captura frames de alta resolução sob iluminação uniforme. Algoritmo em Python/OpenCV processa detecção de bordas (Canny) e calibração de escala em milímetros.
* **Comportamento Lógico:** Estado decisório estocástico. A partir deste lugar partem dois arcos alternativos exclusivos: aprovação ($T_7 \rightarrow 94\%$) ou reprovação ($T_5 \rightarrow 6\%$).

### $P_{10}$ — Transporte de Peça Reprovada (NOK 1) para a Caixa de Sucata 1
* **Descrição Física:** Robô recolhe a peça com erro dimensional da mesa de inspeção 1 e orienta sua pinça sobre a calha de descarte de torneamento.
* **Comportamento Lógico:** Assegura que peças fora de especificação sejam descartadas imediatamente, impedindo gasto de tempo e ferramentas na fresadora subsequente.

### $P_{11}$ — Caixa de Sucata do Torno (Depósito de Refugo 1)
* **Descrição Física:** Recipiente de coleta para material refugado na etapa de torneamento (inserto quebrado, folga mecânica ou diâmetro abaixo do limite mínimo).
* **Comportamento Lógico:** Lugar terminal (sumidouro de refugo do estágio 1).

### $P_{12}$ — Fresadora CNC Denford Triac Livre (Aguardando Carga)
* **Descrição Física:** Morsa pneumática aberta e limpa com bico de ar, mesa nas coordenadas de carregamento, porta pneumática aberta e fuso parado ($S=0$).
* **Comportamento Lógico:** Permite que a transição $T_7$ ocorra, autorizando a transferência da peça aprovada na Inspeção 1 para a morsa da fresadora.

### $P_{13}$ — Carga da Fresadora Triac em Andamento
* **Descrição Física:** Garra do robô posiciona a base usinada da flange no fundo da morsa pneumática e aguarda confirmação dos sensores magnéticos de fechamento das pinças.
* **Comportamento Lógico:** Intertravamento entre o Robô ($P_2$) e a Fresadora. Garante alinhamento perpendicular antes do disparo da usinagem.

### $P_{14}$ — Fresamento dos 4 Furos em Andamento na Fresadora Triac
* **Descrição Física:** Porta da fresadora fechada e travada. Fuso acionado a 3.500 RPM. Cabeçote desce executando ciclo fixo de furação pica-pau (`G83`) para 4 furos equidistantes no círculo de furação da flange ($\approx 55{,}0\text{ s}$).
* **Comportamento Lógico:** Robô fica liberado ($P_1=1$). Permite concorrência ativa plena: enquanto a fresa fura, o torno pode estar torneando o próximo tarugo.

### $P_{15}$ — Fresamento Concluído na Fresadora Triac
* **Descrição Física:** Fim do ciclo de furação (`M30`). Eixo Z sobe para troca de ferramenta/home, fluido de corte desliga e porta da máquina abre pneumaticamente.
* **Comportamento Lógico:** Peça finalizada aguarda que o Robô esteja livre ($P_1$) e a Cabine de Inspeção 2 esteja desocupada ($P_{16}$) para disparar $T_{10}$.

### $P_{16}$ — Estação de Inspeção 2 Final (OpenCV Pós-Fresa) Livre
* **Descrição Física:** Mesa com iluminação retroiluminada (backlight) na Cabine de Inspeção Final desocupada e pronta para focalização ótica superior.
* **Comportamento Lógico:** Buffer unitário entre a Fresadora e o Palete Final.

### $P_{17}$ — Transporte da Peça da Fresadora para a Inspeção 2 Final
* **Descrição Física:** Morsa abre, garra do robô retira a peça com 4 furos e movimenta em trajetória tridimensional segura até a mesa retroiluminada da cabine de visão 2.
* **Comportamento Lógico:** Desacopla a fresadora imediatamente: no momento em que $T_{10}$ dispara, a Fresadora Triac volta ao estado Livre ($P_{12}=1$).

### $P_{18}$ — Inspeção 2 Final em Andamento (OpenCV Hough Circles)
* **Descrição Física:** Câmera 2 captura a silhueta da flange com iluminação traseira para contraste absoluto. Algoritmo computacional verifica: diâmetro dos 4 furos, passo angular ($90^\circ \pm 0{,}5^\circ$), concentricidade e ausência de rebarbas.
* **Comportamento Lógico:** Ponto de ramificação final da célula. Encaminha a peça para o Palete de Saída ($T_{12} \rightarrow 97\%$) ou para a Caixa de Sucata 2 ($T_{14} \rightarrow 3\%$).

### $P_{19}$ — Transporte da Peça Aprovada para o Palete Final
* **Descrição Física:** Robô recolhe a flange com qualidade 100% atestada e interpola movimento até a coordenada da matriz do palete de peças conformes.
* **Comportamento Lógico:** Movimento produtivo final que culmina na entrega de produto expedível.

### $P_{20}$ — Palete de Peças Aprovadas (Produto Final Conforme)
* **Descrição Física:** Matriz de armazenamento com berços calibrados onde as flanges usinadas, furadas e inspecionadas são empilhadas para expedição.
* **Comportamento Lógico:** Lugar terminal de produto bom. O número de marcas neste lugar reflete diretamente o throughput produtivo útil da célula ($N_{\text{OK}}$).

### $P_{21}$ — Transporte de Peça Reprovada (NOK 2) para a Caixa de Sucata 2
* **Descrição Física:** Robô retira peça com furo obstruído, desalinhado ou diâmetro irregular da cabine 2 e direciona ao cesto de sucata de furação.
* **Comportamento Lógico:** Descarte seletivo que impede que peças com defeito de usinagem se misturem ao lote aprovado.

### $P_{22}$ — Caixa de Sucata da Fresadora (Depósito de Refugo 2)
* **Descrição Física:** Recipiente de coleta para material refugado no segundo estágio produtivo (quebra de broca, desvio dimensional nos furos).
* **Comportamento Lógico:** Lugar terminal de descarte do segundo estágio.

---

## 4. Tabela de Legenda Resumida das Transições ($T_{In}$ e $T_0$ a $T_{15}$)

| ID | Nome do Evento | Lugares Pré-condição (Entrada) | Lugares Pós-condição (Saída) | Gatilho Operacional (Trigger) |
| :---: | :--- | :--- | :--- | :--- |
| **$T_{In}$** | **Sensor Detecta Peça** | $M(P_0) == 0$ (Bancada Vazia) | $P_0$ | Sensor óptico/indutivo de entrada detecta presença de peça (`In_Sensor_Peca == 1`) |
| **$T_0$** | **Início Carga do Torno** | $P_0, P_1, P_3$ | $P_{4\_1}, P_2$ | Peça em $P_0$ + Robô livre ($P_1$) + Torno livre ($P_3$) |
| **$T_{0\_1}$** | **Porta e Castanha Abertas** | $P_{4\_1}, P_2$ | $P_{4\_2}, P_2$ | Sensores confirmam Porta do Torno Aberta + Castanha Aberta |
| **$T_{0\_2}$** | **Robô Posicionou Peça** | $P_{4\_2}, P_2$ | $P_{4\_3}, P_2$ | Sensor/Handshake confirma que Robô posicionou o tarugo na placa |
| **$T_1$** | **Castanha/Porta Fechada $\rightarrow$ Usinar** | $P_{4\_3}, P_2$ | $P_1, P_5$ | Castanhas travadas + Robô recuado para Home + Porta fechada |
| **$T_2$** | **Fim do Torneamento** | $P_5$ | $P_6$ | Fim de G-code no LinuxCNC (`M30`) + Fuso parado + Porta aberta |
| **$T_3$** | **Descarga Torno $\rightarrow$ Insp. 1** | $P_6, P_1, P_7$ | $P_3, P_2, P_8$ | Torno pronto + Robô livre + Insp. 1 vazia *(Libera Torno $P_3$!)* |
| **$T_4$** | **Posicionamento na Insp. 1** | $P_8, P_2$ | $P_1, P_9$ | Peça assentada no berço da Câmera 1 + Robô recuado para Home |
| **$T_5$** | **Decisão NOK 1 $\rightarrow$ Sucata 1** | $P_9, P_1$ | $P_{10}, P_2$ | Câmera 1 reporta cota fora da tolerância (Probabilidade $\approx 6\%$) |
| **$T_6$** | **Depósito na Sucata 1** | $P_{10}, P_2$ | $P_{11}, P_1, P_7$ | Peça solta no cesto 1 + Robô retorna a Home *(Libera Insp. 1 $P_7$)* |
| **$T_7$** | **Decisão OK 1 $\rightarrow$ Carga Fresa** | $P_9, P_1, P_{12}$ | $P_7, P_{13}, P_2$ | Câmera 1 aprova ($94\%$) + Robô livre + Fresa Triac livre |
| **$T_8$** | **Travamento Morsa / Início Fresa** | $P_{13}, P_2$ | $P_1, P_{14}$ | Morsa travada + Robô recuado para Home + Porta furação fechada |
| **$T_9$** | **Fim do Fresamento** | $P_{14}$ | $P_{15}$ | Fim de G-code furação (`M30`) + Fuso parado + Porta da fresa aberta |
| **$T_{10}$** | **Descarga Fresa $\rightarrow$ Insp. 2** | $P_{15}, P_1, P_{16}$ | $P_{12}, P_2, P_{17}$ | Fresa pronta + Robô livre + Insp. 2 vazia *(Libera Fresa $P_{12}$!)* |
| **$T_{11}$** | **Posicionamento na Insp. 2** | $P_{17}, P_2$ | $P_1, P_{18}$ | Peça assentada na mesa de visão 2 + Robô recuado para Home |
| **$T_{12}$** | **Decisão OK 2 $\rightarrow$ Palete Final** | $P_{18}, P_1$ | $P_{19}, P_2$ | Câmera 2 aprova 4 furos (Probabilidade $\approx 97\%$) + Robô livre |
| **$T_{13}$** | **Depósito no Palete OK** | $P_{19}, P_2$ | $P_{20}, P_1, P_{16}$ | Peça empilhada no palete + Robô volta a Home *(Libera Insp. 2 $P_{16}$)* |
| **$T_{14}$** | **Decisão NOK 2 $\rightarrow$ Sucata 2** | $P_{18}, P_1$ | $P_{21}, P_2$ | Câmera 2 reprova furação (Probabilidade $\approx 3\%$) + Robô livre |
| **$T_{15}$** | **Depósito na Sucata 2** | $P_{21}, P_2$ | $P_{22}, P_1, P_{16}$ | Peça solta no cesto 2 + Robô retorna a Home *(Libera Insp. 2 $P_{16}$)* |

---

## 5. Detalhamento Operacional de Cada Transição ($T_0$ a $T_{15}$)

### $T_0$ — Carregamento do Torno CNC Mirac PC
* **Condição de Habilitação:** $M(P_0) \ge 1 \land M(P_3) \ge 1 \land M(P_1) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_0, P_3, P_1$; Deposita marcas em $P_4, P_2$.
* **Comportamento Detalhado:**
  1. Sensor óptico confirma que o tarugo está na rampa de entrada.
  2. Robô comuta de Livre para Operando ($P_1 \rightarrow P_2$).
  3. Torno aciona eletroválvula de abertura da porta.
  4. Garra do robô fecha sobre o tarugo bruto, translada até a placa do torno e posiciona entre as 3 castanhas.

### $T_1$ — Clampeamento das Castanhas e Disparo da Usinagem no Torno
* **Condição de Habilitação:** $M(P_4) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_4, P_2$; Deposita marcas em $P_1, P_5$.
* **Comportamento Detalhado:**
  1. Cilindro de fechamento da placa é pressurizado; sensor pressostato e fim de curso confirmam fixação.
  2. Garra do robô abre soltando o tarugo.
  3. Robô retira o braço para fora da cabine e retorna para sua posição segura (Home), voltando a ficar Livre ($P_2 \rightarrow P_1$).
  4. Porta pneumática do torno fecha; contato de segurança do intertravamento fecha.
  5. LinuxCNC inicia a execução da rotina G-code de desbaste e acabamento da flange ($P_5=1$).

### $T_2$ — Conclusão do Programa de Torneamento
* **Condição de Habilitação:** $M(P_5) \ge 1$.
* **Efeito do Disparo:** Consome marca de $P_5$; Deposita marca em $P_6$.
* **Comportamento Detalhado:**
  1. Fim do ciclo de corte indicado pelo comando `M30` do LinuxCNC.
  2. Inversor de frequência desacelera o fuso do Torno até parada completa ($S=0$).
  3. Fluido solúvel é desligado (`M9`).
  4. Válvula direcional aciona abertura automática da porta do torno.
  5. Peça permanece nas castanhas aguardando extração ($P_6=1$).

### $T_3$ — Descarregamento do Torno e Liberação Imediata da Máquina
* **Condição de Habilitação:** $M(P_6) \ge 1 \land M(P_7) \ge 1 \land M(P_1) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_6, P_7, P_1$; Deposita marcas em $P_3, P_8, P_2$.
* **Comportamento Detalhado:**
  1. Como a Estação de Inspeção 1 está desocupada ($P_7=1$) e o Robô está disponível ($P_1=1$), o robô engaja ($P_1 \rightarrow P_2$).
  2. Garra do robô segura a flange torneada; castanhas abrem liberando o blank.
  3. **Ponto Fundamental de Desacoplamento:** O Torno Mirac volta imediatamente ao estado Livre ($P_3=1$). Isso permite que um novo tarugo seja carregado no torno via $T_0$, sem precisar esperar a inspeção ou a furação subsequente!

### $T_4$ — Posicionamento no Prisma da Inspeção 1 e Disparo da Câmera
* **Condição de Habilitação:** $M(P_8) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_8, P_2$; Deposita marcas em $P_1, P_9$.
* **Comportamento Detalhado:**
  1. Robô desce a peça no berço em "V" calibrado da estação de visão 1.
  2. Garra despressuriza e solta a flange.
  3. Robô recua para a coordenada Home, tornando-se novamente Livre ($P_2 \rightarrow P_1$).
  4. Iluminação polarizada acende e script OpenCV é acionado para calcular o perfil dimensional ($P_9=1$).

### $T_5$ — Decisão de Qualidade: Reprovado no Torneamento (NOK 1)
* **Condição de Habilitação:** $M(P_9) \ge 1 \land M(P_1) \ge 1$ (Ramo Estocástico: Falha Dimensional, $P \approx 6\%$).
* **Efeito do Disparo:** Consome marcas de $P_9, P_1$; Deposita marcas em $P_{10}, P_2$.
* **Comportamento Detalhado:**
  1. OpenCV calcula que algum diâmetro externo ou conicidade excedeu a tolerância admissível ($\pm 0{,}05\text{ mm}$).
  2. Robô é convocado para recolher a peça rejeitada ($P_1 \rightarrow P_2$).
  3. Flag de refugo é incrementada nos registros da célula.

### $T_6$ — Depósito na Caixa de Sucata 1 e Liberação do Berço de Inspeção
* **Condição de Habilitação:** $M(P_{10}) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{10}, P_2$; Deposita marcas em $P_{11}, P_1, P_7$.
* **Comportamento Detalhado:**
  1. Robô posiciona a garra sobre a calha de refugo 1 e abre as castanhas.
  2. Peça cai por gravidade na Caixa de Sucata do Torno ($P_{11}=1$).
  3. Estação de Inspeção 1 é sinalizada como desocupada ($P_7=1$), pronta para o próximo ciclo.
  4. Robô retorna a Home e fica Livre ($P_2 \rightarrow P_1$).

### $T_7$ — Decisão de Qualidade: Aprovado no Torneamento (OK 1) e Carga da Fresadora
* **Condição de Habilitação:** $M(P_9) \ge 1 \land M(P_1) \ge 1 \land M(P_{12}) \ge 1$ (Ramo Estocástico: Conforme, $P \approx 94\%$).
* **Efeito do Disparo:** Consome marcas de $P_9, P_1, P_{12}$; Deposita marcas em $P_7, P_{13}, P_2$.
* **Comportamento Detalhado:**
  1. OpenCV confirma diâmetros e acabamento aprovados.
  2. Verificando que a Fresadora Triac está livre ($P_{12}=1$) e o Robô está disponível ($P_1=1$), o robô engaja ($P_1 \rightarrow P_2$).
  3. Robô recolhe a peça aprovada da estação de visão, liberando imediatamente o berço de inspeção ($P_7=1$).
  4. Porta da fresadora abre e o robô insere a flange nos mordentes da morsa pneumática.

### $T_8$ — Clampeamento da Morsa e Início do Fresamento dos Furos
* **Condição de Habilitação:** $M(P_{13}) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{13}, P_2$; Deposita marcas em $P_1, P_{14}$.
* **Comportamento Detalhado:**
  1. Válvula de dupla ação fecha a morsa pneumática da fresadora; sensores indutivos confirmam fixação rígida.
  2. Garra do robô abre e o braço se retira da área de trabalho da fresadora.
  3. Robô recua para Home, tornando-se Livre ($P_2 \rightarrow P_1$).
  4. Porta da Fresadora Triac fecha e sistema de controle inicia o ciclo de furação dos 4 furos circulares (`G83`) ($P_{14}=1$).
  5. **Concorrência Plena:** Neste momento, Torno e Fresadora podem operar juntos de forma 100% paralela.

### $T_9$ — Conclusão do Programa de Furação
* **Condição de Habilitação:** $M(P_{14}) \ge 1$.
* **Efeito do Disparo:** Consome marca de $P_{14}$; Deposita marca em $P_{15}$.
* **Comportamento Detalhado:**
  1. Furação concluída com sucesso (comando `M30`).
  2. Spindle desliga, refrigerante cessa e coordenadas retornam a $Z_{\text{seguro}}$.
  3. Cilindro abre a porta da fresadora para acesso de descarregamento ($P_{15}=1$).

### $T_{10}$ — Descarregamento da Fresa e Liberação da Máquina Triac
* **Condição de Habilitação:** $M(P_{15}) \ge 1 \land M(P_1) \ge 1 \land M(P_{16}) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{15}, P_1, P_{16}$; Deposita marcas em $P_{12}, P_2, P_{17}$.
* **Comportamento Detalhado:**
  1. Com a Cabine de Inspeção 2 vazia ($P_{16}=1$) e o Robô livre ($P_1=1$), o robô engaja ($P_1 \rightarrow P_2$).
  2. Morsa pneumática despressuriza e abre; robô segura a flange e extrai da máquina.
  3. **Liberação da Fresadora:** No instante do disparo, a Fresadora Triac volta a ficar Livre ($P_{12}=1$), apta a receber a próxima peça aprovada da Inspeção 1.

### $T_{11}$ — Posicionamento na Cabine 2 e Disparo da Inspeção Final
* **Condição de Habilitação:** $M(P_{17}) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{17}, P_2$; Deposita marcas em $P_1, P_{18}$.
* **Comportamento Detalhado:**
  1. Robô deposita a peça na mesa retroiluminada da Cabine de Inspeção 2.
  2. Garra abre e robô retorna para Home ($P_2 \rightarrow P_1$).
  3. Câmera superior aciona iluminação difusa e rotina OpenCV executa a transformada circular de Hough para validar os 4 furos ($P_{18}=1$).

### $T_{12}$ — Decisão de Qualidade Final: Aprovado (OK 2)
* **Condição de Habilitação:** $M(P_{18}) \ge 1 \land M(P_1) \ge 1$ (Ramo Estocástico: Conforme, $P \approx 97\%$).
* **Efeito do Disparo:** Consome marcas de $P_{18}, P_1$; Deposita marcas em $P_{19}, P_2$.
* **Comportamento Detalhado:**
  1. Câmera 2 confirma 4 furos perfeitamente concêntricos, diâmetros conformes (H7) e ausência de rebarbas.
  2. Robô engaja ($P_1 \rightarrow P_2$) para transportar a peça aprovada ao palete de expedição.

### $T_{13}$ — Depósito no Palete de Peças Aprovadas e Fim do Ciclo
* **Condição de Habilitação:** $M(P_{19}) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{19}, P_2$; Deposita marcas em $P_{20}, P_1, P_{16}$.
* **Comportamento Detalhado:**
  1. Robô insere a flange acabada no berço programado da matriz do palete de peças conformes ($P_{20}=1$).
  2. Garra abre, liberando o produto final.
  3. Cabine de Inspeção 2 é desocupada ($P_{16}=1$).
  4. Robô retorna à posição Home e fica Livre ($P_2 \rightarrow P_1$).

### $T_{14}$ — Decisão de Qualidade Final: Reprovado na Furação (NOK 2)
* **Condição de Habilitação:** $M(P_{18}) \ge 1 \land M(P_1) \ge 1$ (Ramo Estocástico: Falha de Furação, $P \approx 3\%$).
* **Efeito do Disparo:** Consome marcas de $P_{18}, P_1$; Deposita marcas em $P_{21}, P_2$.
* **Comportamento Detalhado:**
  1. Câmera 2 detecta broca quebrada em um dos furos, furo ovalizado ou desvio angular no círculo de centros.
  2. Robô engaja ($P_1 \rightarrow P_2$) para coletar a peça reprovada e direcioná-la para descarte.

### $T_{15}$ — Depósito na Caixa de Sucata 2 e Liberação da Cabine de Inspeção
* **Condição de Habilitação:** $M(P_{21}) \ge 1 \land M(P_2) \ge 1$.
* **Efeito do Disparo:** Consome marcas de $P_{21}, P_2$; Deposita marcas em $P_{22}, P_1, P_{16}$.
* **Comportamento Detalhado:**
  1. Robô posiciona a garra sobre a Caixa de Sucata da Fresadora e solta a peça defeituosa ($P_{22}=1$).
  2. Cabine de Inspeção 2 é liberada ($P_{16}=1$).
  3. Robô retorna a Home e fica Livre ($P_2 \rightarrow P_1$).

---

## 6. Invariantes de Recursos e Propriedades Formais da Rede

Para validação matemática formal e prevenção de Deadlocks e Starvation, o modelo obedece rigorosamente aos seguintes **P-Invariantes**:

### Invariante 1: Conservação do Robô Manipulador ABB
O manipulador é um recurso único e compartilhado indivisível:
$$M(P_1) + M(P_2) = 1 \quad (\forall t)$$
* Se $M(P_1) = 1 \implies M(P_2) = 0$ (Robô em repouso / apto a receber ordens).
* Se $M(P_2) = 1 \implies M(P_1) = 0$ (Robô executando movimento / bloqueado para novas ordens).

### Invariante 2: Ciclo de Operação do Torno CNC Mirac PC
O torno admite exatamente um estado operacional por vez:
$$M(P_3) + M(P_4) + M(P_5) + M(P_6) = 1 \quad (\forall t)$$
* Garante que não ocorra sobrecarga ou colisão nas castanhas do torno ($1\text{-Safe}$).

### Invariante 3: Ciclo de Operação da Fresadora CNC Triac
A fresadora admite exatamente um estado operacional por vez:
$$M(P_{12}) + M(P_{13}) + M(P_{14}) + M(P_{15}) = 1 \quad (\forall t)$$
* Garante que a morsa pneumática receba apenas uma peça por ciclo.

### Invariante 4: Desacoplamento dos Estágios de Inspeção por Visão
* **Estação de Inspeção 1:** $M(P_7) + M(P_8) + M(P_9) + M(P_{10}) = 1$
* **Estação de Inspeção 2:** $M(P_{16}) + M(P_{17}) + M(P_{18}) + M(P_{21}) = 1$
* Essas relações comprovam que cada estação de inspeção funciona como um desacoplador assíncrono (buffer unitário 1-Safe), permitindo que a máquina montante termine e libere sua câmara de trabalho sem esperar pelo ciclo da máquina jusante.

---

## 7. Rendimento Global da Célula (First Pass Yield — FPY)

A qualidade acumulada ao longo da linha de manufatura é regida pelas duas decisões estocásticas independentes:
* Taxa de Aprovação na Inspeção 1: $P_{\text{OK1}} = 94{,}0\%$
* Taxa de Aprovação na Inspeção 2: $P_{\text{OK2}} = 97{,}0\%$

$$\text{Yield Global} = P_{\text{OK1}} \times P_{\text{OK2}} = 0{,}94 \times 0{,}97 = \mathbf{91{,}18\%}$$

* **Consequência Prática para Produção:**  
  Para a obtenção de um lote expedível de **100 peças perfeitas** no Palete Final ($P_{20}$), a célula consumirá em média:
  $$\text{Tarugos Alimentados} \approx \frac{100}{0{,}9118} \approx \mathbf{110\text{ tarugos}}$$
  Destes, em média $\approx 6$ peças serão descartadas na Sucata do Torno ($P_{11}$) e $\approx 4$ peças serão descartadas na Sucata da Fresadora ($P_{22}$).
