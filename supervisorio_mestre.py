#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Supervisório Mestre Web - Teste de Leitura e Escrita Modbus TCP
Simula o CLP Mestre Siemens, fornecendo interface web para:
- Ler status, ferramenta atual, porta e castanha do Torno Denford Mirac
- Enviar comandos de escrita (Abrir/Fechar Porta, Abrir/Fechar Castanha, Usinagem)
"""

import sys
import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Garante acesso à biblioteca pyModbusTCP
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Denford_Mirac_PC", "venv_modbus", "lib", "python3.13", "site-packages"))

try:
    from pyModbusTCP.client import ModbusClient
except ImportError:
    from pyModbusTCP.client import ModbusClient

LINUXCNC_IP = "172.16.145.141"
LINUXCNC_PORT = 1502
HTTP_PORT = 8088

# Cliente Modbus Mestre
modbus = ModbusClient(host=LINUXCNC_IP, port=LINUXCNC_PORT, timeout=1.0, auto_open=True)

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Supervisório Mestre - Célula Mirac</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @keyframes pulse-slow {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.8; transform: scale(1.02); }
    }
    .pulse-custom { animation: pulse-slow 2s infinite ease-in-out; }
  </style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col font-sans">
  
  <!-- Header -->
  <header class="bg-slate-900 border-b border-slate-800 px-6 py-4 flex flex-wrap justify-between items-center shadow-lg">
    <div class="flex items-center space-x-3">
      <div class="w-4 h-4 rounded-full bg-emerald-500 shadow-md shadow-emerald-500/50" id="indicator-net"></div>
      <div>
        <h1 class="text-xl font-bold tracking-tight text-white flex items-center gap-2">
          Supervisório Mestre Modbus TCP
          <span class="text-xs px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 font-mono">SIMULADOR CLP</span>
        </h1>
        <p class="text-xs text-slate-400">Alvo: Torno CNC Denford Mirac (<span class="font-mono text-emerald-400">172.16.145.141:1502</span>)</p>
      </div>
    </div>
    <div class="text-xs font-mono bg-slate-800 px-3 py-1.5 rounded-lg border border-slate-700 text-slate-300" id="last-update">
      Aguardando conexão...
    </div>
  </header>

  <!-- Conteúdo Principal -->
  <main class="flex-1 max-w-6xl w-full mx-auto p-6 space-y-6">

    <!-- Grid de Status e Leituras em Tempo Real -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      
      <!-- Card Ferramenta Atual -->
      <div class="bg-slate-900/90 rounded-2xl p-5 border border-slate-800 flex flex-col justify-between shadow-xl relative overflow-hidden">
        <div class="flex justify-between items-start">
          <span class="text-xs font-bold uppercase tracking-wider text-slate-400">Ferramenta Atual</span>
          <span class="text-xs font-mono text-slate-500">HR3 (40004)</span>
        </div>
        <div class="my-4 text-center">
          <span class="text-6xl font-black text-amber-400 tracking-tight font-mono" id="val-ferramenta">-</span>
          <span class="block text-xs text-slate-400 mt-1 uppercase">Posição na Torre</span>
        </div>
        <div class="text-xs text-slate-500 flex items-center justify-between border-t border-slate-800/80 pt-2">
          <span>Encaixada:</span>
          <span class="font-bold text-slate-300" id="val-ferr-encaixada">-</span>
        </div>
      </div>

      <!-- Card Status da Porta -->
      <div class="bg-slate-900/90 rounded-2xl p-5 border border-slate-800 flex flex-col justify-between shadow-xl">
        <div class="flex justify-between items-start">
          <span class="text-xs font-bold uppercase tracking-wider text-slate-400">Porta Pneumática</span>
          <span class="text-xs font-mono text-slate-500">HR7 (40008)</span>
        </div>
        <div class="my-3 text-center">
          <div class="inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2" id="badge-porta">
            <span class="w-3 h-3 rounded-full bg-slate-500" id="dot-porta"></span>
            <span id="text-porta">Lendo...</span>
          </div>
        </div>
        <div class="text-xs text-slate-500 flex items-center justify-between border-t border-slate-800/80 pt-2">
          <span>Sensor Fim de Curso:</span>
          <span class="font-mono text-slate-300" id="val-raw-porta">-</span>
        </div>
      </div>

      <!-- Card Status da Castanha -->
      <div class="bg-slate-900/90 rounded-2xl p-5 border border-slate-800 flex flex-col justify-between shadow-xl">
        <div class="flex justify-between items-start">
          <span class="text-xs font-bold uppercase tracking-wider text-slate-400">Castanha / Placa</span>
          <span class="text-xs font-mono text-slate-500">HR7 (40008)</span>
        </div>
        <div class="my-3 text-center">
          <div class="inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2" id="badge-castanha">
            <span class="w-3 h-3 rounded-full bg-slate-500" id="dot-castanha"></span>
            <span id="text-castanha">Lendo...</span>
          </div>
        </div>
        <div class="text-xs text-slate-500 flex items-center justify-between border-t border-slate-800/80 pt-2">
          <span>Pressão / Trava:</span>
          <span class="font-mono text-slate-300" id="val-raw-castanha">-</span>
        </div>
      </div>

      <!-- Card Status Máquina -->
      <div class="bg-slate-900/90 rounded-2xl p-5 border border-slate-800 flex flex-col justify-between shadow-xl">
        <div class="flex justify-between items-start">
          <span class="text-xs font-bold uppercase tracking-wider text-slate-400">Estado do LinuxCNC</span>
          <span class="text-xs font-mono text-slate-500">HR0 (40001)</span>
        </div>
        <div class="my-3 text-center space-y-1">
          <div class="text-xl font-bold" id="val-status-cnc">Aguardando...</div>
          <div class="text-xs text-slate-400 font-mono" id="val-rpm">0 RPM</div>
        </div>
        <div class="text-xs text-slate-500 flex items-center justify-between border-t border-slate-800/80 pt-2">
          <span>Último Eco (HR8):</span>
          <span class="font-mono text-emerald-400 font-bold" id="val-last-echo">-</span>
        </div>
      </div>

    </div>

    <!-- Seção de Controle e Escrita (Botões de Ação do CLP Mestre) -->
    <div class="bg-slate-900 rounded-3xl p-6 border border-slate-800 shadow-2xl space-y-6">
      
      <div>
        <h2 class="text-lg font-bold text-white flex items-center gap-2">
          <span>Painel de Comandos de Escrita (CLP Mestre &rarr; Torno)</span>
        </h2>
        <p class="text-xs text-slate-400">Ao clicar em um botão, o Mestre escreve diretamente no registrador <strong class="text-white font-mono">HR10 (40011)</strong> do LinuxCNC.</p>
      </div>

      <!-- Botões de Porta e Castanha -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        
        <!-- Bloco Porta -->
        <div class="bg-slate-950/70 p-5 rounded-2xl border border-slate-800 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-sm font-bold text-slate-200">Comando da Porta Pneumática</span>
            <span class="text-xs font-mono text-blue-400 bg-blue-500/10 px-2 py-0.5 rounded">HR10: Bits 4 e 5</span>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <button onclick="enviarComando('abrir_porta')" class="bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg shadow-emerald-900/30 flex items-center justify-center gap-2 transition duration-150">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 11V7a4 4 0 118 0m-4 8v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2z"></path></svg>
              ABRIR PORTA
            </button>
            <button onclick="enviarComando('fechar_porta')" class="bg-blue-600 hover:bg-blue-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg shadow-blue-900/30 flex items-center justify-center gap-2 transition duration-150">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2z"></path></svg>
              FECHAR PORTA
            </button>
          </div>
          <p class="text-[11px] text-slate-500">Envia pulso de escrita (Valor 16 para abrir / Valor 32 para fechar).</p>
        </div>

        <!-- Bloco Castanha -->
        <div class="bg-slate-950/70 p-5 rounded-2xl border border-slate-800 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-sm font-bold text-slate-200">Comando da Castanha (Fixação)</span>
            <span class="text-xs font-mono text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded">HR10: Bits 6 e 7</span>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <button onclick="enviarComando('abrir_castanha')" class="bg-amber-600 hover:bg-amber-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg shadow-amber-900/30 flex items-center justify-center gap-2 transition duration-150">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4"></path></svg>
              ABRIR CASTANHA
            </button>
            <button onclick="enviarComando('fechar_castanha')" class="bg-purple-600 hover:bg-purple-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg shadow-purple-900/30 flex items-center justify-center gap-2 transition duration-150">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
              FECHAR CASTANHA
            </button>
          </div>
          <p class="text-[11px] text-slate-500">Envia pulso de fixação pneumática (Valor 64 abrir / Valor 128 fechar).</p>
        </div>

      </div>

      <!-- Feedback de Operação e Console de Log -->
      <div class="bg-black/50 p-4 rounded-xl border border-slate-800 font-mono text-xs space-y-1">
        <div class="text-slate-400 flex justify-between border-b border-slate-800 pb-1 mb-2">
          <span>Log de Comunicação Modbus Mestre</span>
          <span id="log-status" class="text-emerald-400">ONLINE</span>
        </div>
        <div id="console-log" class="text-slate-300 max-h-24 overflow-y-auto space-y-0.5">
          <p class="text-slate-500">[Sistema pronto] Conectado ao LinuxCNC 172.16.145.141:1502.</p>
        </div>
      </div>

    </div>

  </main>

  <!-- Script Frontend -->
  <script>
    function addLog(msg) {
      const box = document.getElementById('console-log');
      const p = document.createElement('p');
      const hora = new Date().toLocaleTimeString();
      p.textContent = `[${hora}] ${msg}`;
      box.appendChild(p);
      box.scrollTop = box.scrollHeight;
    }

    async function enviarComando(acao) {
      addLog(`Enviando ordem: ${acao.toUpperCase()}...`);
      try {
        const resp = await fetch(`/api/cmd?action=${acao}`);
        const data = await resp.json();
        if (data.success) {
          addLog(`✓ Sucesso! Escrito valor ${data.cmd_value} em HR10 (40011).`);
        } else {
          addLog(`✗ Erro: ${data.error || 'Falha ao gravar no Modbus'}`);
        }
      } catch (e) {
        addLog(`✗ Falha de rede: ${e.message}`);
      }
    }

    async function atualizarStatus() {
      try {
        const resp = await fetch('/api/status');
        const data = await resp.json();

        if (data.online) {
          document.getElementById('indicator-net').className = 'w-4 h-4 rounded-full bg-emerald-500 shadow-md shadow-emerald-500/50';
          document.getElementById('last-update').textContent = 'Sincronizado: ' + new Date().toLocaleTimeString();
          
          // Ferramenta
          document.getElementById('val-ferramenta').textContent = data.ferramenta || '1';
          document.getElementById('val-ferr-encaixada').textContent = data.ferr_encaixada ? 'SIM (Encaixada)' : 'Em movimento';

          // Porta
          const bPorta = document.getElementById('badge-porta');
          const dPorta = document.getElementById('dot-porta');
          const tPorta = document.getElementById('text-porta');
          if (data.porta_aberta) {
            bPorta.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-emerald-500/20 text-emerald-400 border border-emerald-500/30';
            dPorta.className = 'w-3 h-3 rounded-full bg-emerald-400';
            tPorta.textContent = 'ABERTA';
          } else if (data.porta_fechada) {
            bPorta.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-blue-500/20 text-blue-400 border border-blue-500/30';
            dPorta.className = 'w-3 h-3 rounded-full bg-blue-400';
            tPorta.textContent = 'FECHADA';
          } else {
            bPorta.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-slate-800 text-slate-300';
            dPorta.className = 'w-3 h-3 rounded-full bg-amber-400';
            tPorta.textContent = 'INTERMEDIÁRIA';
          }
          document.getElementById('val-raw-porta').textContent = `Aberta=${data.porta_aberta} | Fechada=${data.porta_fechada}`;

          // Castanha
          const bCast = document.getElementById('badge-castanha');
          const dCast = document.getElementById('dot-castanha');
          const tCast = document.getElementById('text-castanha');
          if (data.castanha_fechada) {
            bCast.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-purple-500/20 text-purple-400 border border-purple-500/30';
            dCast.className = 'w-3 h-3 rounded-full bg-purple-400';
            tCast.textContent = 'FECHADA (PRESA)';
          } else if (data.castanha_aberta) {
            bCast.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-amber-500/20 text-amber-400 border border-amber-500/30';
            dCast.className = 'w-3 h-3 rounded-full bg-amber-400';
            tCast.textContent = 'ABERTA (SOLTA)';
          } else {
            bCast.className = 'inline-flex px-4 py-2 rounded-xl text-lg font-bold items-center gap-2 bg-slate-800 text-slate-300';
            dCast.className = 'w-3 h-3 rounded-full bg-slate-400';
            tCast.textContent = 'INDEFINIDO';
          }
          document.getElementById('val-raw-castanha').textContent = `Aberta=${data.castanha_aberta} | Presa=${data.castanha_fechada}`;

          // Máquina
          const stCnc = document.getElementById('val-status-cnc');
          if (data.prog_running) {
            stCnc.textContent = 'USINANDO';
            stCnc.className = 'text-xl font-bold text-emerald-400';
          } else if (data.estop_ok) {
            stCnc.textContent = 'MÁQUINA PRONTA';
            stCnc.className = 'text-xl font-bold text-blue-400';
          } else {
            stCnc.textContent = 'EMERGÊNCIA / ESTOP';
            stCnc.className = 'text-xl font-bold text-rose-500';
          }
          document.getElementById('val-rpm').textContent = `RPM Real: ${data.rpm_real} | Cmd: ${data.rpm_cmd}`;
          document.getElementById('val-last-echo').textContent = data.last_echo ? `${data.last_echo} (Confirmado)` : 'Nenhum';

        } else {
          document.getElementById('indicator-net').className = 'w-4 h-4 rounded-full bg-rose-500 shadow-md shadow-rose-500/50';
          document.getElementById('last-update').textContent = 'Erro ao ler Modbus';
        }
      } catch (e) {
        document.getElementById('indicator-net').className = 'w-4 h-4 rounded-full bg-rose-500';
      }
    }

    // Atualiza a cada 500 ms
    setInterval(atualizarStatus, 500);
    atualizarStatus();
  </script>
</body>
</html>
"""

class ModbusWebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        
        # Página principal
        if url.path == "/" or url.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
            return

        # API: Leitura de Status em Tempo Real
        if url.path == "/api/status":
            try:
                if not modbus.is_open:
                    modbus.open()
                regs = modbus.read_holding_registers(0, 9)
                if regs:
                    status_word = regs[0]
                    rpm_cmd = regs[1]
                    rpm_real = regs[2]
                    ferramenta = regs[3]
                    linha = regs[4]
                    pos_x = regs[5]
                    pos_z = regs[6]
                    sensors = regs[7]
                    last_echo = regs[8]

                    data = {
                        "online": True,
                        "estop_ok": bool(status_word & (1 << 0)),
                        "prog_running": bool(status_word & (1 << 1)),
                        "spindle_on": bool(status_word & (1 << 2)),
                        "prog_paused": bool(status_word & (1 << 3)),
                        "rpm_cmd": rpm_cmd,
                        "rpm_real": rpm_real,
                        "ferramenta": ferramenta,
                        "linha": linha,
                        "porta_aberta": bool(sensors & (1 << 0)),
                        "porta_fechada": bool(sensors & (1 << 1)),
                        "castanha_aberta": bool(sensors & (1 << 2)),
                        "castanha_fechada": bool(sensors & (1 << 3)),
                        "clp_ok": bool(sensors & (1 << 4)),
                        "ferr_encaixada": bool(sensors & (1 << 5)),
                        "last_echo": last_echo
                    }
                else:
                    data = {"online": False, "error": "Modbus read failed"}
            except Exception as e:
                data = {"online": False, "error": str(e)}

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return

        # API: Envio de Comandos de Escrita
        if url.path == "/api/cmd":
            params = parse_qs(url.query)
            action = params.get("action", [""])[0]

            cmd_map = {
                "abrir_porta": 16,
                "fechar_porta": 32,
                "abrir_castanha": 64,
                "fechar_castanha": 128,
                "play": 1,
                "pause": 2,
                "resume": 4,
                "abort": 8
            }

            cmd_val = cmd_map.get(action)
            if cmd_val is not None:
                try:
                    if not modbus.is_open:
                        modbus.open()
                    ok = modbus.write_single_register(10, cmd_val)
                    res = {"success": bool(ok), "cmd_value": cmd_val, "action": action}
                except Exception as e:
                    res = {"success": False, "error": str(e)}
            else:
                res = {"success": False, "error": "Comando desconhecido"}

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(res).encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

def run_server():
    server = HTTPServer(("0.0.0.0", HTTP_PORT), ModbusWebHandler)
    print(f"Supervisorio Mestre Web rodando em http://localhost:{HTTP_PORT}")
    server.serve_forever()

if __name__ == "__main__":
    run_server()
