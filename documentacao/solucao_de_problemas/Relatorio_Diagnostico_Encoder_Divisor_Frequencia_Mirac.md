# Relatório Técnico: Diagnóstico do Encoder e Divisor de Frequência (Denford Mirac P.C.)

**Data:** 07–08/12/2026  
**Equipamento:** Torno CNC Denford Mirac P.C. (`mirac@172.16.145.141`)  
**Subsistemas envolvidos:** LinuxCNC 2.9.8, Porta Paralela (`BASE_PERIOD = 100000` ns), Placas CNC4PC C35/C6, Inversor KEB Combivert F0, Encoder do Eixo-Árvore (2000 PPR) e Placa Divisora `74ALS161BN` ($\div 16$).

---

## 1. Contexto e Sintoma Inicial

Durante a validação da realimentação de velocidade do eixo-árvore para fechamento da malha PID no LinuxCNC (`encoder.0` configurado em `counter-mode = 1`, `ENCODER_SCALE = 125.0`, entrada `parport.0.pin-15-in`), observou-se que:
* A contagem de pulsos não correspondia às **125 contagens/volta** esperadas ($2000 / 16 = 125$).
* Ao tentar fechar a malha PID anteriormente sem realimentação válida, ocorria saturação do integrador (*windup*), levando o eixo-árvore a acelerar continuamente até o limite máximo.

---

## 2. Evidências Coletadas no Diagnóstico (07–08/12/2026)

### 2.1 Medições com Osciloscópio (Tektronix TDS 1002)
* **Entrada do divisor de frequência (Canal A do encoder):**
  * Onda quadrada regular e bem definida na faixa de **~14,3 kHz a 16,2 kHz** (equivalente a ~430–486 RPM em um encoder de 2000 PPR), com amplitude pico a pico de ~6,48–6,56 V e leve ruído/oscilação nas bordas (~0,8–1 V).
  * **Conclusão parcial:** O encoder está funcional e enviando o sinal até a entrada da placa divisora.
* **Saída do divisor de frequência (`74ALS161BN`, pino 11 `QD`):**
  * Mesmo **desconectado da placa C35**, com tensões DC conferidas diretamente nos pinos metálicos (`1`, `7`, `9`, `10`, `16` em +5 V e pino `8` em GND), capacitor de desacoplamento de 220 nF entre VCC e GND, reforço de solda, troca do CI por outro `74ALS161BN` e adição de filtro RC na entrada `CLK`, a saída apresentou **pulsos de larguras totalmente aleatórias** (ex.: 875 µs, 500 µs, 250 µs, 125 µs e pulsos estreitos de ~50 µs observados em base de tempo de 250 µs).
  * O mesmo defeito ocorreu no **pino 14 (`QA`, $\div 2$)** e também **girando a placa manualmente** com o inversor desligado.

### 2.2 Medições na HAL do LinuxCNC via SSH (`encoder.0.rawcounts`)
* **Teste manual (1 volta completa da castanha, motor desligado):**
  * Leitura inicial: `422819` $\rightarrow$ Leitura após 1 volta: `422841` (**+22 contagens**, quando o esperado com $\div 16$ era **125 contagens**).
* **Teste com inversor ligado em malha aberta (`M3 S200`):**
  * Taxa registrada: **~1.100 a 1.158 contagens por amostra (~1 s)** (`243363` $\rightarrow$ `252329` em ~8 s), fazendo o visor do PyVCP oscilar entre **400 e 600 RPM** para um comando de 200 RPM.

### 2.3 Correções Preventivas Aplicadas no Arquivo HAL Ativo
Durante a inspeção de `/home/mirac/Área de trabalho/Denford_Mirac_PC/Denford_Mirac_PC.hal` (backup salvo em `Denford_Mirac_PC.hal.bak_20261207`), foram corrigidos três problemas de software:
1. `pid.spindle.output` estava ligado diretamente em `stepgen.2.velocity-cmd`, pulando `scale.0` (`gain = 0.232`). Foi restaurada a malha aberta calibrada via `scale.0` $\rightarrow$ `stepgen.2.velocity-cmd`.
2. `setp lowpass.0.gain 0.05` estava comentado e foi ativado.
3. `pid.spindle.command` foi alterado de `spindle-cmd-rpm` para `spindle-cmd-rpm-abs`, e a saída do PID foi deixada comentada e pronta para alimentar `scale.0.in` apenas após validação física do encoder.

---

## 3. Causa Raiz do Problema

1. **Ausência de *Schmitt trigger* e sensibilidade a ruído/bordas no `74ALS161BN`:**
   * A família TTL `74ALS` possui comutação muito rápida (nanossegundos) e **não dispõe de histerese (*Schmitt trigger*)** na entrada de clock. Qualquer ruído ou ondulação na região de transição (0,8 V – 2,0 V), ou característica de saída sem *pull-up* adequado, provoca múltiplos disparos falsos e perda/divisão irregular dos pulsos — inclusive gerando pulsos estreitos (< 100 µs) que a `base-thread` de 10 kHz da porta paralela não consegue amostrar com confiabilidade.
2. **Interferência eletromagnética (EMI) do inversor KEB Combivert F0:**
   * Com o inversor desligado, 1 volta manual gerou apenas 22 contagens; ao energizar o inversor em `M3 S200` (~3,33 rev/s), o contador saltou para ~1.100 contagens/s (~15× acima de $22 \times 3{,}33 \approx 73\text{/s}$), comprovando que o ruído do inversor está injetando pulsos espúrios no divisor atual.

---

## 4. Possíveis Soluções

### Solução 1 — Condicionamento com *Schmitt Trigger* + Contador CMOS (Mais recomendada em hardware)
* **Descrição:** Inserir um estágio com *Schmitt trigger* (**`74HC14`** ou **`74LS14`**) na entrada do Canal A do encoder (com resistor de *pull-up* de 1 k$\Omega$ a 2,2 k$\Omega$ para +5 V caso a saída do encoder seja *open collector*) antes de alimentar o divisor, e substituir o `74ALS161BN` por um contador binário CMOS mais simples e tolerante, como **`CD4040`** ou **`74HC4040`** (pino 10 = `CLK`, pino 11 = `RESET` em GND, pino 16 = `+5 V`, pino 8 = `GND`, pino 7 = `Q4` para $\div 16$).
* **Vantagens:** Elimina disparos falsos por ruído de borda, reduz drasticamente a complexidade de pinos de controle e mantém o fator $\div 16$ (125 PPR) compatível com `BASE_PERIOD = 100000`.

### Solução 2 — Divisor por Interrupção em Microcontrolador (Alternativa rápida de bancada)
* **Descrição:** Utilizar um Arduino Uno/Nano (ou ESP) recebendo o Canal A do encoder em pino de interrupção externa e alternando um pino de saída digital a cada 8 bordas de subida (gerando onda quadrada simétrica com divisão exata por 16).
* **Vantagens:** Fácil montagem em bancada para validar rapidamente a malha fechada no LinuxCNC caso não haja `74HC14`/`CD4040` disponíveis de imediato.
* **Cuidados:** Garantir adaptação de nível lógico (5 V) e proteção contra ruído do inversor.

### Solução 3 — Sensor Dedicado de Baixa Resolução no Eixo-Árvore (Sem divisor de frequência)
* **Descrição:** Instalar um sensor indutivo ou óptico lendo de **1 a 16 pulsos por volta** diretamente na polia ou eixo-árvore, ligado diretamente à entrada da placa C35.
* **Vantagens:** Elimina completamente a necessidade de placa divisora de alta frequência; a leitura entra limpa na `base-thread` de 10 kHz.

### Solução 4 — Verificação Direta da Placa C35 e Porta Paralela (Teste diagnóstico complementar)
* **Descrição:** Desconectar temporariamente a placa divisora, ligar o Canal A do encoder **diretamente** na entrada da placa C35 e girar a castanha bem devagar manualmente (com o motor/inversor desligado), monitorando `encoder.0.rawcounts`.
* **Objetivo:** Confirmar de forma isolada que a placa C35 e o pino 15 da porta paralela estão lendo os ~2000 pulsos/volta sem perdas antes de instalar o novo divisor.

---

## 5. Critério Seguro para Fechamento Futuro da Malha PID

A malha fechada (`pid.spindle`) **só deve ser reativada** após cumprir todas as etapas abaixo:
1. Onda quadrada simétrica e estável validada no osciloscópio na saída do novo divisor.
2. Teste manual de 1 volta completa registrando a contagem exata esperada em `encoder.0.rawcounts` (125 contagens para $\div 16$).
3. Leitura de RPM estável e coerente no visor do PyVCP em malha aberta (`M3 S200`, `M3 S500`).
4. Só então comentar `net spindle-cmd-rpm-abs => scale.0.in` e descomentar `net spindle-pid-out pid.spindle.output => scale.0.in` em `Denford_Mirac_PC.hal`, iniciando o ajuste com ganhos baixos e supervisão presencial.
