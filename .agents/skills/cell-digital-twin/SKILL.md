---
name: cell-digital-twin
description: >-
  Create interactive dashboards and visual representations for manufacturing cells and Petri Nets.
  Use this skill when generating SVG layouts, HTML/Tailwind interactive live widgets,
  visualizing cell flow (lathe, feeder, buffers), or presenting real-time simulation states to the user.
---

# Cell Digital Twin: Dashboards & Interactive Visualizations

Esta skill orienta a criação de **Gêmeos Digitais e Visualizadores Interativos** para o monitoramento de células de manufatura e simulação de Redes de Petri diretamente no chat ou como artefatos autônomos.

## Padrões de Visualização

1. **Estrutura Visual da Célula**:
   - Desenhar representações SVG intuitivas do Torno CNC Denford Mirac (eixos X/Z, castanha, cabeçote móvel) ao lado do grafo da Rede de Petri.
   - Usar as variáveis semânticas do tema (`var(--foreground)`, `var(--card)`, `var(--border)`, `var(--background)`).

2. **Destaques de Estado em Tempo Real**:
   - **Lugar com Ficha**: Contorno azul vivo (`#3b82f6`) com círculo de ficha preenchido no centro.
   - **Transição Habilitada**: Verde esmeralda com pulso (`#10b981`), pronta para clique ou disparo.
   - **Transição Desabilitada/Bloqueada**: Vermelho suave (`#ef4444`) ou semitransparente.
   - **Alarme/Emergência**: Piscar em vermelho no status da máquina.

3. **Interatividade e Simulação**:
   - Permitir que o usuário clique nas transições para dispará-las manualmente.
   - Incluir botões de "Reiniciar $M_0$" e "Disparo Automático / Passo a Passo".
   - Exibir o vetor de marcas dinâmico atualizado em tempo real.
