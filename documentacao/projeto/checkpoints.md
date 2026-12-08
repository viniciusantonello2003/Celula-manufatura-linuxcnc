# CHECKPOINTS - Histórico de Evolução, Lições e Backlog

> Registro cronológico de marcos operacionais, descobertas da máquina, lições aprendidas e backlog técnico do projeto.

---

## [2026-09-02] Checkpoint #001: Mapeamento de Ambiente e Inicialização Remota Oficial

### 1. Resumo da Atividade
- Conexão inicial estabelecida com sucesso via SSH na máquina LinuxCNC (`mirac@172.16.145.141`).
- Mapeamento das pastas de configuração (`~/linuxcnc/configs` vs `~/Área de trabalho/Denford_Mirac_PC`).
- Identificação do atalho oficial do operador: `launch Denford_Mirac_PC`.
- Inicialização remota com sucesso do LinuxCNC e da interface AXIS exibida no monitor físico (`DISPLAY=:0`).

---

### 2. Lições Aprendidas (Lessons Learned)

#### ✅ O QUE FAZER
1. **Verificar os atalhos reais na Área de Trabalho:**
   - Nem sempre a pasta `~/linuxcnc/configs/` contém a versão atualizada da máquina.
   - Sempre inspecione o arquivo `.desktop` (ex: `/home/mirac/Área de trabalho/Denford_Mirac_PC.desktop`) para identificar o arquivo `.ini` que o operador realmente utiliza no dia a dia.
2. **Exportar variáveis X11 completas para abrir GUI via SSH:**
   - Não basta definir apenas `export DISPLAY=:0`.
   - É mandatório definir também `export XAUTHORITY=/home/mirac/.Xauthority` para que o servidor Xorg autorize a abertura de janelas a partir da sessão SSH.
3. **Mudar para o diretório de trabalho do `.ini` antes de iniciar:**
   - Muitos arquivos `.hal` (ex: `Denford_Mirac_PC.hal`, `custom.hal`) são referenciados de forma relativa (`HALFILE = ./arquivo.hal`). Se o comando não for executado com `cd` para a pasta do `.ini`, o LinuxCNC falhará com erro de arquivo não encontrado.
4. **Tratar caminhos com caracteres especiais e acentos em scripts:**
   - O caminho `/home/mirac/Área de trabalho/...` possui caractere acentuado (`Á`) e espaços. Em chamadas diretas pelo PowerShell para o Bash remoto, isso pode corromper a codificação (gerando `?rea`). Use Python remoto ou escape seguro de aspas para evitar quebras.
5. **Verificar processos antes de nova inicialização:**
   - Se uma instância anterior falhar ou ficar aberta pela metade (ex: processo `wish8.6 show_errors.tcl`), limpe os processos remanescentes com `pkill` antes de tentar novamente.

#### ❌ O QUE NÃO FAZER
1. **NÃO executar `head -n 1` cegamente em buscas de `.ini`:**
   - `find ~/linuxcnc/configs -name "*.ini" | head -n 1` selecionou `/home/mirac/linuxcnc/configs/Mirac/Mirac.ini`, que estava com configuração incompleta (`CANNOT FIND FILE FOR:Denford_Mirac_PC.hal`) e com pino HAL inexistente (`sim_hardware.hal:54: Pin 'sim-hardware.X2bothsw-out' does not exist`).
2. **NÃO executar comandos que possam mover a máquina física sem checar o estado:**
   - Nunca disparar comandos HAL ou G-code enquanto o operador não tiver confirmado que a área de usinagem está desobstruída e os botões de emergência estão em estado conhecido.
3. **NÃO deletar pastas de backup ou arquivos antigos:**
   - Na Área de Trabalho existem arquivos como `Denford_Mirac_PC_backup.tar.gz` e `bkp/`. Nunca remova arquivos existentes sem autorização explícita do usuário.
4. **NÃO tentar injetar comandos na janela interativa do Windows Terminal:**
   - O PowerShell/Windows Terminal local não permite injeção de texto por processos em background devido a isolamento de console do Windows. A abordagem correta é abrir uma sessão SSH própria em segundo plano com as credenciais ou chave SSH.

---

### 3. Backlog de Tarefas e Melhorias Identificadas

- [x] **[Alta Prioridade] Configurar Autenticação por Chave SSH (Sem Senha):**
  - Concluído com sucesso (chave pública autorizada no host).
- [ ] **[Alta Prioridade] Backup Completo da Configuração Ativa:**
  - Baixar uma cópia completa de `/home/mirac/Área de trabalho/Denford_Mirac_PC/` para o repositório local Windows para versionamento no Git.
- [ ] **[Média Prioridade] Criar Scripts de Controle Local (PowerShell):**
  - `start-cnc.ps1`: Inicializa o LinuxCNC na máquina com 1 clique.
  - `stop-cnc.ps1`: Finaliza o LinuxCNC com segurança.
  - `status-cnc.ps1`: Exibe os processos ativos e últimas linhas de log.
- [ ] **[Média Prioridade] Limpeza da Configuração Corrompida em `~/linuxcnc/configs`:**
  - Comparar `~/linuxcnc/configs/Denford_Mirac_PC` com a versão da Área de Trabalho para corrigir a referência do `sim_hardware.hal:54`.
- [ ] **[Baixa Prioridade] Automação de Testes de Componentes HAL (TDD):**
  - Criar suíte de testes em Python/HAL para validar pinos virtuais antes de carregamento na máquina física.

---

## [2026-09-09] Checkpoint #002: Instalação e Configuração de VNC Remoto (x11vnc)

### 1. Resumo da Atividade
- Sincronização de horário da máquina ativada via `timedatectl set-ntp true` para sanar inconsistência de data que bloqueava o gerenciador de pacotes APT.
- Instalação do pacote `x11vnc` e dependências na máquina LinuxCNC (`172.16.145.141`).
- Criação e armazenamento seguro de senha VNC (`miracpc`) em `/home/mirac/.vnc/passwd` e `/etc/x11vnc.pass`.
- Criação e ativação de serviço no systemd (`x11vnc.service`) espelhando diretamente o display físico `:0` (onde roda a interface gráfica do LinuxCNC / LightDM).
- Habilitado para inicialização automática no boot (`systemctl enable x11vnc.service`).
- Teste de conectividade na porta `5900/TCP` realizado a partir do Windows com sucesso (`TcpTestSucceeded: True`).
- Instalação do cliente TightVNC no Windows via winget (`GlavSoft.TightVNC`).
- Criação de atalho direto na Área de Trabalho do Windows (`Conectar CNC (VNC).lnk`) e script de conveniência `conectar-vnc.bat` pré-configurados com IP, porta e senha para conexão com 1 clique.

### 2. Lições Aprendidas (Lessons Learned)

#### ✅ O QUE FAZER
1. **Utilizar `x11vnc` para máquinas CNC em vez de servidores VNC virtuais (TightVNC/TigerVNC Server):**
   - VNCs convencionais criam um display virtual separado (`:1`), não permitindo interagir com a tela física da CNC onde o LinuxCNC está rodando.
   - O `x11vnc` anexa diretamente ao `DISPLAY=:0`, permitindo ver e operar exatamente o que está na tela do monitor da máquina.
2. **Utilizar `-noxdamage` em conjunto com LinuxCNC / AXIS:**
   - Evita problemas de renderização e perda de eventos de atualização de tela em GUIs baseadas em X11/Tkinter/OpenGL.
3. **Checar relógio do sistema caso o `apt-get` acuse "Release file is not valid yet":**
   - Baterias de BIOS antigas podem resetar o RTC, gerando erros de assinatura nos repositórios Debian.

#### ❌ O QUE NÃO FAZER
1. **NÃO redirecionar pipes em comandos sudo complexos sem isolamento:**
   - Evitar `echo $b64 | ... | echo senha | sudo tee` pois o segundo `echo` sobrescreve o stdin do tee, gerando arquivo vazio e mascarando serviços systemd. A criação de arquivo local e posterior `sudo mv` é muito mais confiável.



---

## [2026-11-09] Checkpoint #008: Relatório Técnico Individual Consolidado (PI 4 / TCC) e Regra de Atualização Contínua

### 1. Resumo da Atividade
- Elaboração do Relatório Técnico Individual de Atividades de Vinicius para o Projeto Integrador 4 (PI 4 / TCC - Engenharia Mecatrônica IFSC).
- Cobertura temporal exaustiva de todas as atividades realizadas de 02/09/2026 a 09/11/2026: comissionamento e reparo elétrico do PC do torno LinuxCNC, modelagem formal de Petri (PIPE 2.5), simulador SVG interativo em tempo real, simulação de Monte Carlo, rotinas de Código G com quebra de cavaco, supervisório mestre Twido em Python e emuladores virtuais.
- Registro enfático do êxito experimental nos três pilares sob responsabilidade de Vinicius:
  1. Código G executou no torno físico Denford Mirac com movimentação suave e sem colisões.
  2. Código RAPID executou no controlador IRC5 do Robô ABB com cinemática precisa e sem singularidade.
  3. Comunicação industrial Modbus TCP (portas 502/1502) e acionamento elétrico de I/O funcionaram plenamente na bancada do IFSC após resolução da incompatibilidade de Unit Identifier via Wireshark.
- Mapeamento real definitivo dos condutores de bancada:
  - Saídas do CLP Twido para o Robô ABB: %Q0.2 -> DI10_9, %Q0.3 -> DI10_10, %Q0.4 -> DI10_11, %Q0.5 -> DI10_12 e %Q0.6 -> DI10_13.
  - Retorno do Robô ABB para o CLP Twido: DO10_1 -> %I0.1 (Handshake de ciclo concluído).
- Instituição da **Regra Permanente de Atualização Contínua** no GEMINI.md: toda nova tarefa prática ou teórica realizada por Vinicius deverá ser automaticamente incorporada ao relatório nos formatos .docx e .md, e replicada imediatamente no Google Drive.

### 2. Lições Aprendidas (Lessons Learned)
1. **Delimitação Estrita de Autoria Individual:** Em projetos de graduação integradores, manter um relatório técnico individualizado é essencial para comprovar com exatidão a parcela de desenvolvimento, reparo de hardware e testes experimentais executados pelo aluno perante a banca avaliadora.
2. **Automação de Documentação (.docx/.md):** O script Python parametrizado (gerar_relatorio_pi4.py) permite atualizar o documento institucional com formatação ABNT/profissional completa em segundos, garantindo sincronização sem erros manuais.
