---
name: petrinet-modeling
description: >-
  Model, validate, analyze, and generate Petri Nets compatible with PIPE 2.5 (PNML XML).
  Use this skill when designing manufacturing cells, automated systems, state machines,
  analyzing deadlocks, calculating P/T invariants, or generating/reading PIPE Petri Net files.
---

# Petri Net Modeling & Analysis for Manufacturing Cells

Esta skill orienta a criação, validação formal e geração de Redes de Petri (P/T Nets) em conformidade com o formato **PNML / PIPE 2.5**.

## Regras Obrigatórias de Modelagem e Nomenclatura

> [!IMPORTANT]
> 1. **Marcação Máxima de 1 Ficha por Lugar ($M_0(P_i) \le 1$)**:
>    - A marcação inicial em **qualquer lugar da rede deve ser sempre no máximo 1 ficha** (Redes 1-seguras / *1-bounded*).
>    - Nunca configure lugares com 2, 3 ou mais fichas na inicialização. Se um estoque tem múltiplas peças, modele a entrada peça a peça ou use lugares com $M_0 \le 1$.
>
> 2. **Nomenclatura Compacta Obrigatória (Apenas 1 Letra + Número)**:
>    - **Lugares**: Devem ser nomeados estritamente como **`P0`**, **`P1`**, **`P2`**, ...
>    - **Transições**: Devem ser nomeadas estritamente como **`T0`**, **`T1`**, **`T2`**, ...
>    - **PROIBIDO** usar nomes extensos nos nós (como `P_TornoUsinando_MiracPC`), pois poluem visualmente o grafo e sobrepõem arcos no PIPE.
>
> 3. **Legenda Obrigatória de Mapeamento**:
>    - Toda rede de Petri DEVE incluir uma legenda detalhada mapeando cada identificador compacto (`P0`, `T0`, etc.) ao seu significado físico real no processo.
>    - No arquivo XML do PIPE, incluir a legenda dentro de uma caixa de anotação `<labels>`.
>    - Na documentação e relatórios, apresentar a tabela completa Lugar $\to$ Significado e Transição $\to$ Operação.

---

## Procedimento de Modelagem

1. **Identificação e Mapeamento dos Elementos**:
   - Defina os lugares de recurso (`P_recurso`) e de fluxo (`P_processo`), atribuindo-lhes códigos sequenciais `P0, P1, P2...`.
   - Defina as transições de carregamento, usinagem e descarga com códigos sequenciais `T0, T1, T2...`.
   - Garanta que todo recurso retorne à sua condição inicial após uso, assegurando a invariância $P$-Invariants.

2. **Geração de Arquivo XML para o PIPE 2.5**:
   - Estrutura raiz: `<pnml><net id="Net-One" type="P/T net">`.
   - Cada lugar: `<place id="P0"><name><value>P0</value></name><initialMarking><value>0 ou 1</value></initialMarking></place>`.
   - Cada transição: `<transition id="T0"><name><value>T0</value></name></transition>`.
   - Cada arco: `<arc id="..." source="P0" target="T0"><inscription><value>1</value></inscription></arc>`.
   - Bloco de legenda: `<labels x="..." y="..." width="..." height="..." border="true"><text>LEGENDA...</text></labels>`.

3. **Validação Formal Automática**:
   Execute o script validador fornecido na skill:
   ```bash
   python .agents/skills/petrinet-modeling/scripts/petri_validator.py "caminho/para/arquivo.xml"
   ```
   - Confirmação de que nenhum lugar excede 1 ficha inicial.
   - Verificação de que não há nós órfãos ou arcos desconectados.
   - Ausência de deadlocks imediatos.

4. **Sincronização Obrigatória do Visualizador & Simulador Interativo**:
   - Toda vez que a rede for criada, alterada ou editada, **atualizar obrigatoriamente** o simulador interativo em tempo real:
     - `Visualizador_Simulador_Celula.html` no diretório do projeto.
     - `petri_net_simulator.html` na pasta de artefatos.
   - **Fornecer sempre o link direto clicável** para o visualizador e renderizar o componente `<agent-embed>` na resposta para que o usuário possa testar e simular a rede imediatamente.

