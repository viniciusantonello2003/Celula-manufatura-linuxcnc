# AGENTES.MD - Protocolo Operacional para Controle Remoto LinuxCNC

> **Arquivo de Configuração e Governança para Agentes de IA e Operadores**  
> **Última Atualização:** 2026-09-02  
> **Status:** Ativo / Mandatório  

---

## 1. Visão Geral do Projeto

Este projeto gerencia remotamente a operação, configuração, automação e monitoramento de um torno/máquina CNC **Denford Mirac PC** executando **LinuxCNC 2.8.2** sobre Debian Linux em tempo real (POSIX realtime).

As interações são realizadas a partir de uma estação de trabalho Windows através de canal SSH seguro para o computador hospedeiro da CNC.

---

## 2. Perfil e Parâmetros de Conexão da Máquina

| Parâmetro | Valor | Observação |
| :--- | :--- | :--- |
| **Endereço IP** | `172.16.145.141` | IP local da CNC na rede interna |
| **Usuário SSH** | `mirac` | Usuário com permissões locais na máquina |
| **Display X11** | `DISPLAY=:0` | Monitor físico conectado à máquina CNC |
| **XAUTHORITY** | `/home/mirac/.Xauthority` | Necessário para exportar telas gráficas via SSH |
| **Configuração Oficial** | `/home/mirac/Área de trabalho/Denford_Mirac_PC/Denford_Mirac_PC.ini` | Configuração vinculada ao launcher da Área de Trabalho |
| **Launcher Desktop** | `/home/mirac/Área de trabalho/Denford_Mirac_PC.desktop` | Atalho oficial que os operadores utilizam |
| **Interface Gráfica** | `AXIS` (Python 2) | Interface padrão do LinuxCNC para coordenadas X Z |
| **Cinemática** | `trivkins (XZ)` | Configuração de torno CNC (Eixos X e Z) |

---

## 3. Diretrizes de Segurança Crítica (Mandatórias)

> ⚠️ **Ações Destrutivas e Movimentação Física:**  
> Máquinas CNC envolvem motores, fusos de esferas, placas de fixação e ferramentas rotativas que representam risco à integridade física de pessoas e equipamentos.

1. **Confirmação Prévia Obrigatória:**
   - **NUNCA** execute comandos de deleção definitiva (`rm -rf`), sobrescrita forçada de arquivos sem backup, ou qualquer comando de movimentação física de eixos (`MDI`, `G-code`, zeramento de eixos, acionamento de spindle) sem pedir autorização prévia e explícita do usuário.
2. **Backups Obrigatórios Antes de Qualquer Edição:**
   - Antes de modificar qualquer arquivo `.ini`, `.hal`, `.var`, `.xml` ou script, crie uma cópia com timestamp:
     `cp arquivo.ini arquivo.ini.bak_YYYYMMDD_HHMMSS`
3. **Isolamento e Testes em Modo Simulação (SDD / TDD):**
   - Sempre que criar novos módulos HAL, regras de ladder (`ClassicLadder`), painéis PyVCP/GladeVCP ou rotinas G-code, teste primeiramente com componentes simulados (`sim_hardware` ou scripts de teste unitário) antes de aplicar aos pinos de hardware físico (parport, Mesa, etc.).

---

## 4. Engenharia de Software: SDD e TDD Aplicados ao LinuxCNC

### Spec-Driven Development (SDD)
- Antes de implementar novas rotinas HAL ou parâmetros de avanço/passo/limites:
  1. Documente a especificação (pinos de entrada/saída, tipos de dados `bit`, `float`, `s32`, frequências de amostragem `servo-thread` vs `base-thread`).
  2. Submeta o design para aprovação antes de carregar no LinuxCNC.

### Test-Driven Development (TDD)
- Valide componentes HAL isoladamente com `halcmd`:
  - Carregue o componente em um ambiente de teste: `halcmd loadrt <component>`
  - Force valores de entrada e valide as saídas: `halcmd setp <pin> <val>` e `halcmd show pin <out_pin>`
  - Só integre ao arquivo principal (`Denford_Mirac_PC.hal`) após validação limpa.

---

## 5. Procedimentos Operacionais Padrão (SOP)

### 5.1 Verificar Status do LinuxCNC
```bash
ps aux | grep -iE "linuxcnc|axis" | grep -v grep
```

### 5.2 Iniciar a Máquina Remotamente (Exibindo na Tela Física)
O comando deve sempre definir o `DISPLAY=:0` e o `XAUTHORITY`:
```bash
export DISPLAY=:0
export XAUTHORITY=/home/mirac/.Xauthority
cd "/home/mirac/Área de trabalho/Denford_Mirac_PC"
nohup linuxcnc ./Denford_Mirac_PC.ini > /tmp/linuxcnc_run.log 2>&1 &
```

### 5.3 Encerrar o LinuxCNC com Segurança
```bash
pkill -f axis
pkill -f linuxcnc
```

---

## 6. Registro Contínuo de Memória e Checkpoints

Todo agente que atuar neste repositório deve obrigatoriamente:
1. Consultar `memorias.md` e `checkpoints.md` antes de tomar decisões estruturais.
2. Registrar ao final de cada sessão um novo checkpoint em `checkpoints.md` com:
   - Data e hora
   - Lições aprendidas (o que fazer e o que não fazer)
   - Backlogs e oportunidades de melhoria identificadas
   - Estado atual da máquina e das configurações
