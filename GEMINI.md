# Diretrizes do Projeto: Célula de Manufatura IFSC & LinuxCNC

## Regra de Ouro da Rede de Petri:
Sempre que a Rede de Petri for criada, alterada ou editada:
1. Atualizar e sincronizar automaticamente o **Visualizador e Simulador Interativo em Tempo Real**:
   - `Visualizador_Simulador_Celula.html` em `Denford_Mirac_PC\PetriNet\`.
   - Artefato `petri_net_simulator.html` na pasta de artefatos.
2. Fornecer obrigatoriamente na resposta:
   - O **link HTTP direto para o navegador externo fora do Antigravity** (servido localmente em `http://localhost:8085` pelo servidor daemon `server_petri.py`), garantindo abertura no Chrome/Edge padrão fora da IDE.
   - O link direto local do arquivo HTML (`file:///...`).
   - O componente interativo incorporado (`<agent-embed>`), permitindo simulação dentro ou fora da IDE.
3. Manter propriedades formais da rede:
   - 1-Safe ($M(P) \le 1$ para todos os lugares).
   - Comutação explícita do Robô ABB entre Livre (`P1`) e Operando (`P2`): $M(P1) + M(P2) = 1$.
   - Roteamento ortogonal limpo nos barramentos de máquina e robô.

## Regra Permanente: Atualização Contínua do Relatório Técnico Individual (PI 4 / TCC)
Sempre que novas atividades, ensaios de bancada, diagnósticos de hardware, programas de Código G, rotinas do robô ABB, configurações de rede/Modbus ou códigos forem desenvolvidos, testados ou modificados pelo usuário Vinicius:
1. **Atualizar automaticamente o Relatório Técnico Individual de Atividades**:
   - `documentacao\Relatorio_Consolidado_Atividades_PI4.docx` (gerado/atualizado via `gerar_relatorio_pi4.py`).
   - `documentacao\Relatorio_Consolidado_Atividades_PI4.md`.
2. **Registrar a data/hora do evento**, objetivo técnico, equipamentos envolvidos, desafios superados e resultados experimentais observados.
3. **Preservar o foco estritamente individual**: registrar exclusivamente a parcela de responsabilidade e execução direta de Vinicius, servindo como base formal para a sua monografia de TCC e avaliação perante a banca.
4. **Replicar imediatamente a versão atualizada no Google Drive** (`G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao\`).

## Integração com o Google Drive:
- **Pasta Mapeada Local (PC Atual)**: `D:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity`
  *(Nota: Se montado em outra letra como `G:`, o script `sync_drive.ps1` detecta automaticamente a unidade).*
- **Link na Nuvem**: [Pasta Antigravity no Google Drive](https://drive.google.com/drive/folders/1NUxoGsP72qbQ2rbjTLMyPcj_6pW-0x3Q?usp=sharing)
- Sempre que o usuário solicitar para ler documentos ou escrever documentos no Google Drive / pasta Antigravity, utilizar diretamente o caminho local `D:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\` (ou `G:\...` conforme a unidade detectada).

### Regra Obrigatória: Sincronização Imediata de Novos Arquivos no Google Drive
- **Toda vez que o assistente criar ou modificar um arquivo na pasta local do projeto**:
  - Replicar e atualizar **imediatamente** o arquivo na pasta correspondente dentro do Google Drive (`D:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\` ou `G:\...` conforme a unidade detectada).
  - Manter a mesma estrutura de subpastas (ex: `Denford_Mirac_PC\PetriNet\`, `documentacao\`).
  - Isso assegura que o Drive esteja sempre 100% organizado e atualizado em tempo real.

### Regra Estrita de Permissões no Google Drive (`PI da automação da manufatura`)
- **Acesso de Leitura (Toda a Pasta)**: O assistente tem permissão apenas de **leitura** para consultar qualquer arquivo ou subpasta dentro de `PI da automação da manufatura` (incluindo `Antigravity`, `Compras`, `Inspeção visual`, `MIRAC-PC`, `Miscelânias`, `Peça`, `Artigo_PI_MIRAC` e `Diagrama`), seja pelo Drive montado localmente (`G:\...` / `D:\...`) ou via plugin `gdrive`.
- **Criação e Edição Restritas (`Antigravity` exclusivamente)**: O assistente tem permissão para **criar e editar arquivos/textos exclusivamente dentro da pasta `Antigravity`** (`...\PI da automação da manufatura\Antigravity\`), que é a pasta sincronizada com o projeto local da máquina. É **estritamente proibido** criar, modificar, mover ou excluir qualquer arquivo nas demais subpastas ou documentos fora de `Antigravity`.

### Regra Obrigatória: Organização de Arquivos em Pastas
- **Nunca deixar arquivos soltos na raiz do projeto** (a raiz deve conter apenas `GEMINI.md`, `README.md`, `.gitignore` e os scripts principais de sessão/sincronização: `iniciar.bat`, `encerrar.bat`, `sincronizar_drive.bat`, `sync_drive.ps1`, `atualizar_do_github.bat`, `upload_github.bat`).
- **Todo novo arquivo criado deve ser salvo diretamente na pasta temática correspondente**:
  - `SUPERVISORIOS_E_SERVIDORES/`: Supervisórios Python, simuladores virtuais e atalhos `.bat` de operação.
  - `controlador_mestre/`: Controladores locais da máquina mestre (`main_controller_local.py`, `flow_model_local.py`, `modbus_controller_local.py`, etc.).
  - `Denford_Mirac_PC/`: Códigos do torno Mirac, programas G-code e Rede de Petri (`PetriNet/`).
  - `documentacao/`: Relatórios, manuais, guias, backups do TIA Portal (`Tia portal/`), arquivos Ladder (`Ladder/`) e notas do projeto (`projeto/`).
  - `scripts/`: Scripts auxiliares organizados por tema (`tia_openness/`, `ladder/`, `relatorios/`, `linux_bash/`).
  - `Encoder/`: Capturas e ensaios do encoder/osciloscópio.
  - `backups/`: Backups datados e arquivos temporários (`temp/`).

## Comandos Rápidos de Fluxo de Trabalho (Gatilhos do Chat):
- **Palavra-chave "iniciar"** (ou "iniciar trabalho", "começar"):
  - Sincroniza com a pasta Antigravity do Google Drive (`powershell -ExecutionPolicy Bypass -File .\sync_drive.ps1 -Mode sync`) para puxar novos arquivos e relatórios criados em outros computadores.
  - Executa a atualização do repositório (`git pull origin main`, quando Git estiver disponível).
  - Confirma se há novos arquivos baixados e reporta o status.
  - Verifica e garante que o servidor local do simulador da Rede de Petri (`server_petri.py`) esteja ativo na porta 8085.
  - Deixa o assistente pronto para a sessão de trabalho.

- **Palavra-chave "iniciar celula"** (ou "iniciar célula", "inicar celula"):
  - Conecta via SSH (após confirmação do usuário conforme a diretriz de segurança Linux) às duas máquinas LinuxCNC:
    - **Torno Mirac (`mirac@172.16.145.141`)**: verifica e inicia o servidor Modbus TCP `linuxcnc_modbus_slave.py` (porta `1502`) se não estiver ativo.
    - **Fresadora Triac (`cnc@172.16.145.201`)**: verifica e inicia o servidor Modbus TCP `/home/cnc/bridge_modbus_linuxcnc.py` (porta `5020`) se não estiver ativo.
  - Verifica também a conectividade SSH com a **Máquina Mestre (`ChefeLab@172.16.144.187`)** e reporta o status completo da célula pronto para testes.

- **Palavra-chave "encerrar"** (ou "encerrar trabalho", "encerrando por hoje", "finalizar", "salvar e sair"):
  - **Backup Obrigatório do TIA Portal da Máquina Mestre**: Conecta-se à máquina mestre (`ChefeLab@172.16.144.187`), copia integralmente o código e os arquivos do projeto TIA Portal (`C:\TIA Projects\PI 9 Vinicius`, incluindo o `.ap15` mesmo com o TIA Portal aberto via `FileShare.ReadWrite`) para uma pasta datada com a data do dia (`documentacao\Tia portal\PI 9 Vinicius_AAAA-MM-DD\`).
  - Sincroniza tudo com a pasta Antigravity do Google Drive (`powershell -ExecutionPolicy Bypass -File .\sync_drive.ps1 -Mode sync`), garantindo espelhamento total do backup e do projeto no Drive sem `.git` ou caches.
  - Mapeia todas as modificações realizadas.
  - Confirma que o backup do TIA Portal, o Google Drive e o repositório estão sincronizados, permitindo ao usuário desligar ou mudar de computador em total segurança.

## Diretriz Estrita de Ajustes Finos: Modo de Planejamento (Plan Mode) Obrigatório para Máquina de Estados e Ladder
Como o projeto atingiu a fase de maturação e ajustes finos:
**Toda vez que uma solicitação envolver criar, alterar ou editar a Máquina de Estados (Rede de Petri, scripts geradores, XML, simulador HTML) ou a Lógica Ladder (`PI4_teste.rungs`, mapeamento de variáveis, rotinas de controle):**
1. **Entrar obrigatoriamente em Modo de Planejamento (Plan Mode)** antes de executar qualquer edição em arquivo.
2. **Apresentar uma proposta prévia detalhada** contendo:
   - **Objetivo do Ajuste Fino**: O que será alterado e por qual motivo técnico.
   - **Elementos Impactados**: Quais Lugares ($P_x$), Transições ($T_x$), tags ou Rungs do Ladder serão modificadas.
   - **Diferenças Exatas**: O antes e o depois das linhas ou parâmetros.
   - **Impacto no Sistema**: Garantia de que as propriedades formais (1-Safe, invariantes de recursos do robô e integridade da lógica) serão rigorosamente mantidas.
3. **Solicitar autorização expressa do usuário Vinicius** e aguardar a sua aprovação antes de aplicar qualquer alteração nos arquivos do projeto.

## Diretriz de Segurança: Comandos no Terminal do Computador Linux (SSH / Local)
Toda vez que uma solicitação envolver executar comandos no terminal do computador Linux (seja remotamente via SSH ou no terminal da máquina física):
1. **Entrar obrigatoriamente em Modo de Planejamento (Plan Mode)** antes de qualquer execução.
2. **Gerar um relatório prévio e detalhado** apresentando:
   - **Objetivo**: O que será feito e por quê.
   - **Comandos exatos**: A lista literal de comandos que serão executados no terminal.
   - **Impacto esperado**: Quais arquivos, processos ou pinos de hardware/HAL serão afetados.
   - **Riscos e segurança**: Garantia de que a máquina física, servos e integridade do sistema não correm risco.
3. **Solicitar permissão expressa do usuário** e aguardar a sua aprovação antes de executar qualquer comando.

## Regras Estritas de Código G (LinuxCNC / Denford Mirac):
1. **Sem Comentários / Sintaxe 100% Limpa:**
   - Não incluir comentários com caracteres especiais (`|`, acentuação) e **JAMAIS parênteses aninhados** como `( ... (G83) ... )`, pois o interpretador RS274NGC do LinuxCNC falha imediatamente com erro *"Nested comment found"*.
   - A pedido do operador, gerar programas G-code limpos, diretos e funcionais, sem blocos poluídos de comentários e com valores literais explícitos (`G1 Z-20 F30`, `M3 S300`).

2. **Furação em Torno 2 Eixos (Sem Ciclo Enlatado G83/G81 em G18):**
   - No interpretador RS274NGC do LinuxCNC, quando o plano de torno `G18` (XZ) está ativo, os ciclos enlatados (`G81` a `G89`) consideram o eixo normal de furação como sendo o **eixo Y**. Em tornos de 2 eixos (XZ sem eixo Y), isso gera o erro fatal: *"Ciclo G18 não é possível em máquina sem eixo Y"*.
   - **Solução Padrão:** Sempre programar a furação e o ciclo pica-pau de forma **explícita utilizando blocos `G1` e `G0`** (avanço incremental de corte com recuos rápidos para quebra de cavaco).
