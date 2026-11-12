# MEMORIAS - Base de Conhecimento Técnico da Máquina

> **Repositório de Memória Persistente do Sistema Denford Mirac PC / LinuxCNC**  
> **Última Atualização:** 2026-09-02  

---

## 1. Dados da Máquina e Hardware

* **Fabricante / Modelo:** Denford Mirac PC (Torno CNC Educacional / Industrial)
* **Eixos de Movimentação:**
  * **Eixo X:** Carro transversal (diâmetro / raio)
  * **Eixo Z:** Barramento longitudinal (comprimento)
* **Cinemática:** `trivkins` com coordenadas `XZ`
* **Sistema Operacional do Controlador:** Debian GNU/Linux 10 (Buster)
* **Kernel:** Tempo real (POSIX realtime)
* **Versão do LinuxCNC:** `2.8.2-11-g6a3d0a434`
* **Ambiente Gráfico:** Xorg (`lightdm`) em `tty7` (`DISPLAY=:0`)
* **Interface de Operação (GUI):** `axis` (executado sob Python 2.7 via `/usr/bin/python2 /usr/bin/axis`)

---

## 2. Topologia de Rede e Acesso Remoto

* **Host CNC:** `172.16.145.141`
* **Porta SSH:** `22` (SSH - autenticação por chave configurada)
* **Usuário:** `mirac` (senha: `miracpc`)
* **Host do Operador (Windows):** `172.16.145.140` / `172.16.144.173`
* **Acesso Remoto Gráfico (VNC):**
  * **Serviço:** `x11vnc.service` (systemd, habilitado para inicialização automática)
  * **Porta VNC:** `5900`
  * **Display espelhado:** `:0` (sessão física do Xorg com LinuxCNC / LightDM)
  * **Senha VNC:** `miracpc` (armazenada em `/etc/x11vnc.pass` e `~/.vnc/passwd`)
  * **Comandos de serviço:**
    * Status: `sudo systemctl status x11vnc.service`
    * Reiniciar: `sudo systemctl restart x11vnc.service`
* **Autorização X11:** `/home/mirac/.Xauthority` (Cookie MIT-MAGIC-COOKIE-1) e `/var/run/lightdm/root/:0`


---

## 3. Mapeamento do Sistema de Arquivos da CNC

### 3.1 Configuração Ativa Oficial (Produção)
Esta é a configuração disparada pelo atalho de desktop que os operadores utilizam:
* **Pasta Raiz:** `/home/mirac/Área de trabalho/Denford_Mirac_PC/`
* **Arquivo Principal (.ini):** `Denford_Mirac_PC.ini`
* **Arquivos HAL associados:**
  * `Denford_Mirac_PC.hal` (configuração dos eixos, stepgen, parport/mesa, sinais principais)
  * `custom.hal` (customizações específicas do usuário)
  * `custom_postgui.hal` (ligações pós-inicialização da interface gráfica)
  * `postgui.hal` (chamadas para painéis PyVCP / GladeVCP)
  * `sim_hardware.hal` (simulação de sinais de limites e hardware)
* **Painel Customizado:** `custompanel.xml` (painel PyVCP com mostradores e botões adicionais)
* **Tabela de Ferramentas:** `tool.tbl`
* **Variáveis de Parâmetros:** `linuxcnc.var` (offset de ferramentas, coordenadas G54-G59)

### 3.2 Atalho da Área de Trabalho
* **Arquivo:** `/home/mirac/Área de trabalho/Denford_Mirac_PC.desktop`
* **Conteúdo:**
  ```ini
  [Desktop Entry]
  Version=1.0
  Terminal=false
  Name=launch Denford_Mirac_PC
  Exec=linuxcnc '/home/mirac/Área de trabalho/Denford_Mirac_PC/Denford_Mirac_PC.ini'
  Type=Application
  Comment=Desktop Launcher for LinuxCNC config made by Stepconf
  Icon=/usr/share/linuxcnc/linuxcncicon.png
  Path=
  StartupNotify=false
  ```

### 3.3 Configurações Legadas / Incompletas Identificadas
* `/home/mirac/linuxcnc/configs/Mirac/`: Incompleta (procura `Denford_Mirac_PC.hal` que não está na pasta).
* `/home/mirac/linuxcnc/configs/Denford_Mirac_PC/`: Apresenta falha em `sim_hardware.hal:54` (pino `sim-hardware.X2bothsw-out` ausente).
* `/home/mirac/linuxcnc/configs/MiracPC_2022_1/`: Versão de teste de novembro/dezembro de 2022 (possui `.clp` ClassicLadder).
* `/home/mirac/linuxcnc/configs/teste_pwm/`: Versão para calibração de controle de rotação PWM do spindle.

---

## 4. Técnicas de Inicialização Remota via SSH do Windows

### 4.1 Desafio das Aspas e UTF-8 no PowerShell
Ao enviar comandos via PowerShell com SSH, caracteres como `Á` em `"Área de trabalho"` sofrem encoding mangling se enviados diretamente via string simples no terminal.

### 4.2 Solução Robusta Implementada
Utilizar um runner em Python 3 na máquina remota (ou ler diretamente do `.desktop`), garantindo que o diretório de trabalho seja configurado antes de chamar o executável:
```python
import os, glob, subprocess, shlex

env = os.environ.copy()
env["DISPLAY"] = ":0"
env["XAUTHORITY"] = "/home/mirac/.Xauthority"

# Carrega comando do .desktop oficial
desktop_file = glob.glob("/home/mirac/*rea*trabalho/*Denford*.desktop")[0]
with open(desktop_file, "r", encoding="utf-8") as f:
    for line in f:
        if line.startswith("Exec="):
            cmd = line.strip().split("=", 1)[1]

args = shlex.split(cmd)
working_dir = os.path.dirname(args[1])

# Inicia o LinuxCNC sem travar a sessão SSH
subprocess.Popen(args, cwd=working_dir, env=env, start_new_session=True)
```


### Diretriz Fixa de Atualização Contínua do Relatório Técnico Individual:
- Documentos oficiais: documentacao/Relatorio_Consolidado_Atividades_PI4.docx e .md.
- Toda nova atividade prática, teste no laboratório do IFSC, programa G-code, rotina RAPID ou configuração Modbus feita por Vinicius deve ser **imediatamente incorporada ao relatório** com data, hora, objetivos e resultados.
- Foco estritamente individual (atividades de Vinicius).
- Sincronização automática e instantânea no Google Drive (G:\Meu Drive\Mecatrônica 1.0°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao\).
