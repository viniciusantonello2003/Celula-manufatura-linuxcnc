---
name: cell-supervisor-bridge
description: >-
  Bridge Petri Net models to real machine execution (LinuxCNC, robots, sensors).
  Use this skill when converting a Petri Net supervisor into an executable control loop,
  mapping places/transitions to HAL pins, or coordinating manufacturing cell sequences.
---

# Cell Supervisor Bridge: Petri Net $\leftrightarrow$ Physical Cell Execution

Esta skill define o protocolo para transformar uma Rede de Petri teórica em um **supervisor de controle em tempo real**, integrando as transições e lugares com pinos da HAL do LinuxCNC, sensores e atuadores da célula.

## Arquitetura de Supervisão

```text
+-------------------------+            +-------------------------+
|     Rede de Petri       |            |   Célula / LinuxCNC     |
| (Controle de Sequência) |            |   (Denford Mirac PC)    |
+-------------------------+            +-------------------------+
       |                                          |
       | Transição Habilitada                     | Leitura de Sensores
       v                                          v
+----------------------------------------------------------------+
|                   MOTOR DO SUPERVISOR                          |
|  1. Avalia se transições respeitam as pré-condições da rede    |
|  2. Dispara ação de hardware (G-Code / Atuador / Placa)        |
|  3. Aguarda confirmação de fim de ciclo (M02 / Sensor)         |
|  4. Atualiza o vetor de marcas M(k+1) = M(k) + D * sigma       |
+----------------------------------------------------------------+
```

## Procedimento de Implementação

1. **Mapeamento de Lugares (*Places*) $\to$ Sensores/Condições**:
   - `P_TornoDisponivel`: Sinal `halui.program.is-idle` e placa desarmada.
   - `P_PecaPresente`: Sensor capacitivo/óptico de entrada.
   - `P_PortaFechada`: Fim de curso da carcaça do torno.

2. **Mapeamento de Transições (*Transitions*) $\to$ Atuadores/Comandos**:
   - `T_IniciarCiclo`: Comando para carregar e iniciar programa G-code via LinuxCNC (`halui.program.run`).
   - `T_FecharPlaca`: Acionamento da válvula pneumática da placa de castanhas (`digital-out`).

3. **Garantia de Não-Interferência**:
   - O supervisor só emite comandos para transições **habilitadas**.
   - Se ocorrer parada de emergência (`E-Stop`), o vetor de marcas é congelado e o supervisor entra em estado de contingência sem perda do estado de produção.
