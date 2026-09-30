# Regras Obrigatórias para a Rede de Petri da Célula IFSC

Sempre que a Rede de Petri for criada, modificada ou editada neste projeto:

1. **Geração Automática do Visualizador/Simulador Interativo**:
   - É **OBRIGATÓRIO** atualizar o arquivo `Visualizador_Simulador_Celula.html` na pasta `Denford_Mirac_PC\PetriNet\` e o artefato `petri_net_simulator.html`.
   - É **OBRIGATÓRIO** fornecer ao usuário o **link HTTP para abrir no navegador padrão externo fora do Antigravity**: `http://localhost:8085` (gerenciado pelo daemon `server_petri.py`), o link do arquivo local `file:///...`, além de incorporar o componente interativo `<agent-embed>` na resposta.

2. **Propriedades da Rede**:
   - **1-Safe**: Toda a rede deve ter no máximo 1 ficha por lugar ($M(P_i) \le 1$).
   - **Comutação Estrita do Robô**: O Robô ABB IRB 120 deve alternar entre `P1: Robô Livre` e `P2: Robô Operando` ($M(P1) + M(P2) = 1$).
   - **Roteamento Limpo**: Os arcos devem utilizar caminhos ortogonais (`<arcpath curvePoint="false">`) em barramentos superiores (máquinas) e inferiores (robô).
   - **Nomenclatura Descritiva**: Manter códigos concisos acompanhados da descrição da função (ex: `P0: Tarugo Entrada`, `T0: Inic. Carga Torno`).
