# Diretrizes do Projeto: Célula de Manufatura IFSC & LinuxCNC

## Regra de Ouro da Rede de Petri:
Sempre que a Rede de Petri for criada, alterada ou editada:
1. Atualizar e sincronizar automaticamente o **Visualizador e Simulador Interativo em Tempo Real**:
   - `Visualizador_Simulador_Celula.html` em `Denford_Mirac_PC\PetriNet\`.
   - Artefato `petri_net_simulator.html` na pasta de artefatos.
2. Fornecer obrigatoriamente na resposta o **link direto clicável** para o visualizador/simulador no navegador e o componente interativo incorporado (`<agent-embed>`), permitindo que o usuário simule a rede a qualquer momento.
3. Manter propriedades formais da rede:
   - 1-Safe ($M(P) \le 1$ para todos os lugares).
   - Comutação explícita do Robô ABB entre Livre (`P1`) e Operando (`P2`): $M(P1) + M(P2) = 1$.
   - Roteamento ortogonal limpo nos barramentos de máquina e robô.

## Integração com o Google Drive:
- **Pasta Mapeada Local**: `G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity`
- **Link na Nuvem**: [Pasta Antigravity no Google Drive](https://drive.google.com/drive/folders/1NUxoGsP72qbQ2rbjTLMyPcj_6pW-0x3Q?usp=sharing)
- Sempre que o usuário solicitar para ler documentos ou escrever documentos no Google Drive / pasta Antigravity, utilizar diretamente o caminho local `G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\`.
