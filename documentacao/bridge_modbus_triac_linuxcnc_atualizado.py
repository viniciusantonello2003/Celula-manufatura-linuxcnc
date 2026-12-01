#!/usr/bin/env python2
# -*- coding: utf-8 -*-
"""
================================================================================
 SERVIDOR MODBUS TCP HAL BRIDGE - LINUXCNC (DELL01)
================================================================================
Ponte Modbus TCP bidirecional entre Elipse E3 e LinuxCNC (HAL / Motion).
Suporta endereçamento 0-based (PDU = N4 - 1) e 1-based (PDU = N4) do Elipse.
Interface de Rede: 172.16.145.201:5020
"""

import sys
import os
import socket
import struct
import threading
import time

try:
    import hal
    HAL_AVAILABLE = True
except ImportError:
    HAL_AVAILABLE = False

try:
    import linuxcnc
    LINUXCNC_AVAILABLE = True
except ImportError:
    LINUXCNC_AVAILABLE = False

def log(msg):
    t = time.strftime("%Y-%m-%d %H:%M:%S")
    line = "[%s] %s" % (t, msg)
    print(line)
    sys.stdout.flush()

class LinuxCncModbusBridge(object):
    def __init__(self, host="0.0.0.0", port=5020):
        self.host = host
        self.port = port
        self.running = False
        self.lock = threading.Lock()
        self.pulse_lock = threading.Lock()
        
        self.holding_registers = {i: 0 for i in range(32)}
        self.coils = {i: 0 for i in range(128)}
        self.cmd_w5 = 0
        self.cmd_w6 = 1
        self.last_pyvcp_tool = -1
        self.target_rpm = 1000.0
        self.spindle_running = False

        # Desvincula pyvcp.ferramenta-alvo de ferramenta-alvo-manual caso ainda esteja
        # para permitir que controlemos ferramenta-alvo-manual via sets
        try:
            os.system("halcmd unlinkp pyvcp.ferramenta-alvo 2>/dev/null")
            os.system("halcmd sets ferramenta-alvo-manual 1 2>/dev/null")
            log("[HAL] ferramenta-alvo-manual preparado")
        except Exception as e:
            log("[HAL INIT ERRO] %s" % e)

        # Conecta com LinuxCNC Command e Stat
        self.cnc_cmd = None
        self.cnc_stat = None
        if LINUXCNC_AVAILABLE:
            try:
                self.cnc_cmd = linuxcnc.command()
                self.cnc_stat = linuxcnc.stat()
                log("[LINUXCNC] Conectado ao canal de comandos e status do LinuxCNC!")
            except Exception as e:
                log("[LINUXCNC ERRO] %s" % e)

        # Conecta com HAL Component
        self.hal_comp = None
        if HAL_AVAILABLE:
            try:
                comp_name = "mb_bridge_%d" % (os.getpid() % 10000)
                self.hal_comp = hal.component(comp_name)
                self.hal_comp.ready()
                log("[HAL] Conectado ao HAL do LinuxCNC (%s)" % comp_name)
            except Exception as e:
                log("[HAL ERRO] %s" % e)

    def get_hal_pin(self, pin_name, default=0):
        if self.hal_comp is None:
            return default
        try:
            val = hal.get_value(pin_name)
            if isinstance(val, bool):
                return 1 if val else 0
            return int(round(float(val)))
        except Exception as e:
            return default

    def set_target_tool(self, tool_num):
        tool_num = int(tool_num)
        if tool_num < 1 or tool_num > 8:
            log("[AVISO] Ferramenta %d fora da faixa (1 a 8)" % tool_num)
            return
        self.cmd_w6 = tool_num
        self.last_pyvcp_tool = tool_num
        with self.lock:
            # 0-based: N4=6 -> Addr 5
            self.holding_registers[5] = tool_num
            # 1-based: N4=6 -> Addr 6
            self.holding_registers[6] = tool_num
        os.system("halcmd sets ferramenta-alvo-manual %d" % tool_num)
        log("[COMANDO W6] Ferramenta Alvo definida para: %d (Sincronizado no HAL)" % tool_num)

    def set_spindle_state(self, turn_on):
        """Liga ou desliga o Spindle via linuxcnc.command."""
        if not self.cnc_cmd:
            log("[ERRO SPINDLE] linuxcnc.command nao disponivel")
            return
        try:
            self.cnc_cmd.mode(linuxcnc.MODE_MANUAL)
            if turn_on:
                rpm = self.target_rpm if self.target_rpm > 0 else 1000.0
                self.cnc_cmd.spindle(linuxcnc.SPINDLE_FORWARD, float(rpm))
                self.spindle_running = True
                log("[SPINDLE] LIGADO a %.0f RPM" % rpm)
            else:
                self.cnc_cmd.spindle(linuxcnc.SPINDLE_OFF)
                self.spindle_running = False
                log("[SPINDLE] DESLIGADO")
        except Exception as e:
            log("[ERRO SPINDLE] %s" % e)

    def set_spindle_speed(self, rpm):
        """Ajusta a velocidade alvo (setpoint) do Spindle e atualiza em tempo real se ligado."""
        rpm = float(rpm)
        if rpm < 0:
            rpm = 0.0
        self.target_rpm = rpm
        with self.lock:
            # 0-based: N4=7 -> Addr 6
            self.holding_registers[6] = int(rpm)
            # 1-based: N4=7 -> Addr 7
            self.holding_registers[7] = int(rpm)
        log("[SPINDLE] Velocidade alvo (setpoint) configurada para: %.0f RPM" % rpm)

        is_on = self.spindle_running
        if self.cnc_stat:
            try:
                self.cnc_stat.poll()
                if self.cnc_stat.spindle[0]['enabled']:
                    is_on = True
            except Exception as e:
                import traceback
                log("[ERRO UPDATE LOOP] %s" % traceback.format_exc())

        if is_on and self.cnc_cmd:
            try:
                self.cnc_cmd.mode(linuxcnc.MODE_MANUAL)
                self.cnc_cmd.spindle(linuxcnc.SPINDLE_FORWARD, self.target_rpm)
                log("[SPINDLE] Rotação atualizada dinamicamente para: %.0f RPM" % self.target_rpm)
            except Exception as e:
                log("[ERRO SPINDLE RPM DINAMICO] %s" % e)

    def trigger_pulse_cmd(self, cmd_val):
        cmd_val = int(cmd_val)
        if cmd_val == 0:
            os.system("halcmd setp wsum.0.offset 0")
            self.cmd_w5 = 0
            with self.lock:
                self.holding_registers[4] = 0
                self.holding_registers[5] = 0
            log("[PULSO] Reset de comando (offset=0)")
            return

        if cmd_val in (4, 8):
            duration = 4.5 # Morsa pneumatica precisa de 4.5s
            desc = "ABRIR MORSA" if cmd_val == 4 else "FECHAR MORSA"
        elif cmd_val in (1, 2):
            duration = 2.0 # Porta
            desc = "ABRIR PORTA" if cmd_val == 1 else "FECHAR PORTA"
        elif cmd_val == 32:
            duration = 1.5 # Troca ferramenta
            desc = "TROCA DE FERRAMENTA (Alvo=%d)" % self.cmd_w6
        elif cmd_val == 64:
            duration = 1.5 # Home carrossel
            desc = "REFERENCIAR CARROSSEL (HOME)"
        elif cmd_val == 128:
            duration = 1.0 # Reset falhas
            desc = "RESET DE FALHAS"
        elif cmd_val == 16:
            duration = 1.5 # Limpeza
            desc = "LIMPEZA"
        elif cmd_val == 256:
            duration = 1.0
            desc = "START PROGRAMA G-CODE (AUTO_RUN)"
            if self.cnc_cmd:
                try:
                    self.cnc_cmd.mode(linuxcnc.MODE_AUTO)
                    self.cnc_cmd.auto(linuxcnc.AUTO_RUN, 0)
                    log("[LINUXCNC] Comando AUTO_RUN executado com sucesso!")
                except Exception as e:
                    log("[LINUXCNC ERRO AUTO_RUN] %s" % e)
        else:
            duration = 1.5
            desc = "COMANDO MASCARA %d" % cmd_val

        log("[COMANDO W5] Iniciar pulso: %s (Valor=%d, Duracao=%.1fs)" % (desc, cmd_val, duration))

        def pulse_worker():
            with self.pulse_lock:
                self.cmd_w5 = cmd_val
                with self.lock:
                    self.holding_registers[4] = cmd_val
                    self.holding_registers[5] = cmd_val
                os.system("halcmd setp wsum.0.offset %d" % cmd_val)
                time.sleep(duration)
                os.system("halcmd setp wsum.0.offset 0")
                self.cmd_w5 = 0
                with self.lock:
                    self.holding_registers[4] = 0
                    self.holding_registers[5] = 0
                log("[COMANDO W5] Pulso concluido para: %s (offset restaurado para 0)" % desc)

        t = threading.Thread(target=pulse_worker)
        t.daemon = True
        t.start()

    def update_tags_from_hal(self):
        while self.running:
            try:
                # W1: Status da máquina
                w1 = self.get_hal_pin("mb2hal.clp_in.00.int", 49)
                # W4: Ferramenta atual no Carrossel
                w4 = self.get_hal_pin("mb2hal.clp_in.03.float", 1)
                # W8: Seguranca (E-stop normal = 0, atuado = 1)
                estop_ok = self.get_hal_pin("iocontrol.0.user-enable-out", 1)
                w8 = 0 if estop_ok else 1

                # Sincroniza ferramenta alvo com a tela do Linux (PyVCP spinbox)
                # Se o operador alterar na tela do Linux, atualiza o alvo automaticamente
                pyvcp_tool = self.get_hal_pin("pyvcp.ferramenta-alvo", -1)
                if pyvcp_tool > 0 and pyvcp_tool != self.last_pyvcp_tool:
                    self.last_pyvcp_tool = pyvcp_tool
                    self.cmd_w6 = pyvcp_tool
                    os.system("halcmd sets ferramenta-alvo-manual %d" % pyvcp_tool)
                    log("[LINUX GUI] Operador alterou alvo na tela Linux para: %d" % pyvcp_tool)

                # Leitura de status, prog_running e velocidade real do Spindle
                spindle_on = 0
                real_rpm = 0
                prog_running = 0
                if self.cnc_stat:
                    try:
                        self.cnc_stat.poll()
                        sp = self.cnc_stat.spindle[0]
                        spindle_on = 1 if sp['enabled'] else 0
                        real_rpm = int(round(sp['speed']))
                        self.spindle_running = bool(spindle_on)
                        # INTERP_READING (1) ou INTERP_WAITING (2) indica codigo G rodando
                        if self.cnc_stat.interp_state in (linuxcnc.INTERP_READING, linuxcnc.INTERP_WAITING):
                            prog_running = 1
                    except Exception:
                        spindle_on = 1 if self.spindle_running else 0
                        real_rpm = int(round(self.target_rpm)) if spindle_on else 0

                # Injeta prog_running no Bit 12 de W1 (peso 4096)
                if prog_running:
                    w1 |= (1 << 12)
                else:
                    w1 &= ~(1 << 12)

                with self.lock:
                    # ==========================================================
                    # MAPA EXATO 1-BASED DO ELIPSE (PDU Address = N4):
                    # Elipse envia StartAddr=1, Count=8 !
                    # ==========================================================
                    # N4=1 -> Addr 1: Status W1
                    self.holding_registers[1] = w1
                    # N4=2 -> Addr 2: RPM Real Medido do Spindle (vel_atua)
                    self.holding_registers[2] = real_rpm
                    # N4=3 -> Addr 3: Estado Spindle 1=Ligado, 0=Desligado (spidle)
                    self.holding_registers[3] = spindle_on
                    # N4=4 -> Addr 4: Ferramenta no Carrossel W4 (carrosel)
                    self.holding_registers[4] = w4
                    # N4=5 -> Addr 5: Comando W5 (coamndo)
                    self.holding_registers[5] = self.cmd_w5
                    # N4=6 -> Addr 6: Ferramenta Alvo W6 (fer_alvo)
                    self.holding_registers[6] = self.cmd_w6
                    # N4=7 -> Addr 7: Setpoint de Velocidade RPM (vel_spind)
                    self.holding_registers[7] = int(self.target_rpm)
                    # N4=8 -> Addr 8: Seguranca W8 (seguranc)
                    self.holding_registers[8] = w8

                    # Espelho em Addr 0 caso cliente pergunte por 0
                    self.holding_registers[0] = w1

                    # Coils para bits de W1
                    for bit in range(12):
                        val_bit = 1 if (w1 & (1 << bit)) else 0
                        self.coils[bit + 1] = val_bit
                        self.coils[bit] = val_bit

            except Exception as e:
                import traceback
                log("[ERRO UPDATE LOOP] %s" % traceback.format_exc())

            time.sleep(0.05)

    def start(self):
        self.running = True
        t_hal = threading.Thread(target=self.update_tags_from_hal)
        t_hal.daemon = True
        t_hal.start()

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((self.host, self.port))
            s.listen(5)
            log("====================================================================")
            log(" SERVIDOR MODBUS TCP LINUXCNC RODANDO NA PORTA %d" % self.port)
            log(" IP de Escuta: %s:%d" % (self.host, self.port))
            log(" Aguardando conexao do Elipse E3...")
            log("====================================================================")
        except Exception as e:
            log("[ERRO BIND] %s" % e)
            return

        while self.running:
            try:
                client, addr = s.accept()
                log("[CONEXAO ELIPSE] Conectado de %s:%d" % (addr[0], addr[1]))
                t = threading.Thread(target=self.handle_client, args=(client, addr))
                t.daemon = True
                t.start()
            except KeyboardInterrupt:
                break
            except Exception as e:
                import traceback
                log("[ERRO UPDATE LOOP] %s" % traceback.format_exc())

        if self.hal_comp is not None:
            try:
                self.hal_comp.exit()
            except Exception as e:
                import traceback
                log("[ERRO UPDATE LOOP] %s" % traceback.format_exc())

    def handle_client(self, client, addr):
        client.settimeout(10.0)
        while self.running:
            try:
                header = self.recv_exact(client, 6)
                if not header or len(header) < 6:
                    break
                tid, proto, length = struct.unpack(">HHH", header)
                pdu = self.recv_exact(client, length)
                if not pdu or len(pdu) < length:
                    break
                
                resp_pdu = self.process_pdu(pdu)
                if resp_pdu:
                    resp_header = struct.pack(">HHH", tid, proto, len(resp_pdu))
                    client.sendall(resp_header + resp_pdu)
            except Exception:
                break

        try:
            client.close()
        except Exception:
            pass

    def recv_exact(self, sock, n):
        buf = bytearray()
        while len(buf) < n:
            try:
                chunk = sock.recv(n - len(buf))
                if not chunk:
                    return None
                buf.extend(chunk)
            except Exception:
                return None
        return bytes(buf)

    def process_pdu(self, pdu):
        unit_id = ord(pdu[0]) if isinstance(pdu[0], str) else pdu[0]
        func_code = ord(pdu[1]) if isinstance(pdu[1], str) else pdu[1]

        # FC 01 / FC 02
        if func_code in (1, 2):
            start_addr, count = struct.unpack(">HH", pdu[2:6])
            with self.lock:
                bits = [self.coils.get(start_addr + i, 0) for i in range(count)]
            byte_count = (count + 7) // 8
            byte_vals = bytearray(byte_count)
            for i, b in enumerate(bits):
                if b:
                    byte_vals[i // 8] |= (1 << (i % 8))
            return struct.pack(">BBB", unit_id, func_code, byte_count) + bytes(byte_vals)

        # FC 03 / FC 04 (Read Holding / Input Registers)
        elif func_code in (3, 4):
            start_addr, count = struct.unpack(">HH", pdu[2:6])
            # Log apenas mudancas de bloco para nao inundar
            if not hasattr(self, '_last_read_log') or self._last_read_log != (start_addr, count):
                self._last_read_log = (start_addr, count)
                log("[MODBUS RX FC03] StartAddr=%d, Count=%d" % (start_addr, count))
            reg_bytes = bytearray()
            with self.lock:
                for i in range(count):
                    curr = start_addr + i
                    val = self.holding_registers.get(curr, 0)
                    reg_bytes.extend(struct.pack(">H", val & 0xFFFF))
            byte_count = count * 2
            return struct.pack(">BBB", unit_id, func_code, byte_count) + bytes(reg_bytes)

        # FC 05 (Write Single Coil)
        elif func_code == 5:
            addr, val_raw = struct.unpack(">HH", pdu[2:6])
            val = 1 if val_raw == 0xFF00 else 0
            with self.lock:
                self.coils[addr] = val
            COIL_CMD_MAP = {
                1: 1, 2: 2, 3: 4, 4: 8, 5: 16, 6: 32, 7: 64, 8: 128,
                0: 1
            }
            cmd_mask = COIL_CMD_MAP.get(addr)
            if cmd_mask and val:
                self.trigger_pulse_cmd(cmd_mask)
            return pdu[:6]

        # FC 06 (Write Single Register)
        elif func_code == 6:
            addr, val = struct.unpack(">HH", pdu[2:6])
            log("[MODBUS RX FC06] Addr=%d, Val=%d" % (addr, val))
            # N4=3 -> Addr 3: Spindle On/Off (1 = Liga, 0 = Desliga)
            if addr == 3 and val in (0, 1):
                self.set_spindle_state(val == 1)
            # N4=7 -> Addr 7: Spindle Setpoint RPM (ex: 1000, 2000)
            elif addr == 7:
                self.set_spindle_speed(val)
            # N4=6 -> Addr 6: Ferramenta Alvo (1 a 8)
            elif addr == 6:
                self.set_target_tool(val)
            # N4=5 -> Addr 5: Comandos W5 (Pulso 1, 2, 4, 8, 16, 32, 64, 128)
            elif addr == 5:
                self.trigger_pulse_cmd(val)
            else:
                with self.lock:
                    self.holding_registers[addr] = val
            return pdu[:6]

        # FC 16 (Write Multiple Registers)
        elif func_code == 16:
            start_addr, count, byte_count = struct.unpack(">HHB", pdu[2:7])
            data = pdu[7:7 + byte_count]
            vals = struct.unpack(">%dH" % count, data)
            log("[MODBUS RX FC16] StartAddr=%d, Count=%d, Vals=%s" % (start_addr, count, str(vals)))
            for i, v in enumerate(vals):
                target_addr = start_addr + i
                if target_addr == 3 and v in (0, 1):
                    self.set_spindle_state(v == 1)
                elif target_addr == 7:
                    self.set_spindle_speed(v)
                elif target_addr == 6:
                    self.set_target_tool(v)
                elif target_addr == 5:
                    self.trigger_pulse_cmd(v)
                else:
                    with self.lock:
                        self.holding_registers[target_addr] = v
            return struct.pack(">BBHH", unit_id, func_code, start_addr, count)

        else:
            return struct.pack(">BBB", unit_id, func_code | 0x80, 0x01)

if __name__ == "__main__":
    port = 5020
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    bridge = LinuxCncModbusBridge(port=port)
    bridge.start()
