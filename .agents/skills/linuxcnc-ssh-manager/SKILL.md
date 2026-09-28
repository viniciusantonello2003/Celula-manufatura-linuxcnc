---
name: linuxcnc-ssh-manager
description: >-
  Manage, monitor, and send G-code / HAL commands to LinuxCNC over SSH.
  Use this skill when connecting to a remote LinuxCNC controller (e.g. Denford Mirac PC lathe),
  querying HAL pins, verifying machine status (e-stop, homing, feed), or executing remote CNC tasks.
---

# LinuxCNC Remote Management via SSH

Esta skill fornece os procedimentos para controlar, verificar o status e enviar comandos com segurança para uma máquina rodando LinuxCNC via SSH (focado no torno CNC **Denford Mirac PC**).

## Procedimento de Operação Remota

1. **Verificação de Conexão e Segurança Pré-Operacional**:
   Antes de qualquer comando de movimento, confirme os seguintes pinos de segurança via `halcmd`:
   - `halui.estop.is-activated` $\to$ deve ser `FALSE` (emergência desarmada).
   - `halui.machine.is-on` $\to$ deve ser `TRUE` (máquina ligada / servos habilitados).
   - `halui.joint.0.is-homed` e `halui.joint.1.is-homed` $\to$ eixos X e Z referenciados.

   Comando rápido:
   ```bash
   ssh <user>@<host> "halcmd show pin halui.estop.is-activated halui.machine.is-on halui.joint.0.is-homed halui.joint.1.is-homed"
   ```

2. **Envio de Comandos MDI / G-code**:
   Para acionar rotinas pelo terminal ou via script:
   - Através de `halcmd setp`:
     ```bash
     ssh <user>@<host> "halcmd setp halui.mdi-command-00 1"
     ```
   - Ou utilizando o serviço `linuxcncrsh` (servidor de comandos remotos do LinuxCNC na porta 5007).

3. **Monitoramento de Posição dos Eixos**:
   Para ler a coordenada atual da ferramenta:
   ```bash
   ssh <user>@<host> "halcmd show pin halui.axis.x.pos-feedback halui.axis.z.pos-feedback"
   ```

4. **Regras de Segurança Estritas**:
   - Nunca disparar rotinas de usinagem se `halui.estop.is-activated` for `TRUE`.
   - Sempre certificar que a placa do torno (`spindle`) está com a rotação estabilizada antes de comandos de avanço linear (`G01`, `G02`, `G03`).
