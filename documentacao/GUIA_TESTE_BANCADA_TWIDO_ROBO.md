# Guia Prático de Bancada: Supervisório Mestre, CLP Twido & Robô ABB IRB 140

Este guia foi elaborado para você levar para o laboratório do IFSC e realizar o teste completo de acionamento das rotinas de movimentação do Robô ABB através do CLP Twido, utilizando o seu computador como **Supervisório Mestre Modbus TCP**.

---

## 1. Topologia e Conexão de Rede no IFSC

```text
+-------------------+      Cabo Ethernet       +-------------------+      Bornes 24V       +--------------------+
|   Seu Notebook    | -----------------------> |    CLP Twido      | --------------------> |   Robô ABB IRB 140 |
| (Supervisório Web)|    Modbus TCP (502)      | (Schneider TWDL)  |   %Q -> DI10_x        |   (Módulo DSQC 652)|
+-------------------+                          +-------------------+   DO10_1 -> %I        +--------------------+
```

### Se o Twido estiver na mesma rede do laboratório:
1. Conecte seu notebook ao switch da bancada ou à rede Wi-Fi/Ethernet do laboratório.
2. Descubra o IP do Twido (geralmente fixado na faixa `172.16.145.xxx` ou `192.168.1.xxx`, consulte a etiqueta colada no CLP ou o arquivo do TwidoSuite).
3. No Supervisório Mestre (`http://localhost:8089`), insira o IP e a porta `502` e clique em **Conectar**.

### Se conectar o cabo de rede direto do PC para o Twido:
1. Conecte um cabo Ethernet da porta do seu notebook diretamente na porta RJ45 do Twido.
2. No Windows (Configurações de Rede -> Ethernet -> IPv4):
   - IP estático: ex: `192.168.1.100` (se o Twido for `192.168.1.10`)
   - Máscara: `255.255.255.0`
3. No Supervisório Mestre, digite o IP do Twido e porta `502`.

---

## 2. Como Mapear Quais Saídas (%Q) Acionam as DI10 do Robô (2 Minutos!)

Como você ainda não sabe qual borne `%Q0.x` do Twido está ligado em qual `DI10_x` do Robô, use o **Painel de Descoberta** do novo Supervisório:

1. **No FlexPendant do Robô ABB:**
   - Abra o menu **ABB -> Inputs and Outputs (I/O)**.
   - Filtre pelo módulo **DSQC 652** (ou selecione a lista de `Digital Inputs`).
   - Localize na tela as entradas `DI10_9`, `DI10_10`, `DI10_11`, `DI10_12` (ou olhe os LEDs físicos na placa do controlador).

2. **No Supervisório Mestre no seu Notebook:**
   - Na seção **"🔍 Painel de Descoberta e Teste de Saídas"**:
     - Clique em **"Ligar" (Toggle)** no **Canal 0** (`%M0 / %Q0.0`).
     - Olhe no FlexPendant: qual entrada mudou de `0` para `1`?
     - Digite o nome no campo de texto correspondente (ex: `DI10_9 - Rotina 1`). O sistema salva automaticamente!
     - Clique em **"Desligar"**.
     - Repita para o **Canal 1**, **Canal 2**, **Canal 3**, etc.
3. **Mapeamento das Rotinas:**
   - Na seção **"🚀 Execução das Rotinas de Manufatura"**:
     - No campo **Rotina 1**, selecione o canal que acionou `DI10_9`.
     - No campo **Rotina 2**, selecione o canal que acionou `DI10_10`.
     - No campo **Rotina 3**, selecione o canal que acionou `DI10_11`.
     - No campo **Rotina 4**, selecione o canal que acionou `DI10_12`.

---

## 3. Descobrindo o Canal de Retorno (Fim de Ciclo do Robô)

O código RAPID do robô dispara ao terminar:
```rapid
PulseDO \PLength:=0.5, DO10_1;
```
1. Verifique na seção **"📥 Entradas Digitais do Twido (%I0.0 a %I0.15)"** no supervisório.
2. Ao final de qualquer rotina, uma das lâmpadas de entrada piscará em verde por 0.5s.
3. No campo **"Canal de Retorno (Fim de Ciclo)"**, selecione esse canal correspondente (geralmente Canal 0).

---

## 4. Executando o Teste Real das Rotinas

1. **No FlexPendant:**
   - Carregue o arquivo `Robo_ABB_Teste_Enxuto_4Rotinas.mod`.
   - Ajuste as posições `pHome`, `p1`, `p2`, `p3`, `p4` se necessário (jogging seguro no ar).
   - Inicie a execução (`Play`). O robô ficará aguardando no comando `WaitUntil`.
2. **No Supervisório Mestre:**
   - Clique em **"Disparar Rotina 1"**.
   - O supervisório enviará o comando ao Twido, desligará o sinal após a partida e monitorará o tempo de ciclo até receber a confirmação de fim de ciclo.
   - Repita para as Rotinas 2, 3 e 4.
