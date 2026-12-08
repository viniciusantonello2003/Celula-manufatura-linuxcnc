#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Supervisório Mestre Twido & Robô ABB - Interface Web
Simula o CLP Mestre e fornece ferramentas de diagnóstico para:
- Conectar via Modbus TCP a qualquer CLP Twido (ou simulador local)
- Testar e acionar individualmente todas as saídas (%Q / %M 0 a 15) para descobrir o cabeamento das DI10 do robô
- Monitorar todas as entradas (%I 0 a 15) para detectar o pulso de fim de ciclo (DO10_1) do robô
- Executar e cronometrar as 4 rotinas de manufatura com handshake automático
"""

import sys
import os
import json
import time
import threading
from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Garante acesso ao pyModbusTCP
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "Denford_Mirac_PC", "venv_modbus", "lib", "python3.13", "site-packages"))

try:
    from pyModbusTCP.client import ModbusClient
except ImportError:
    print("[ERRO] pyModbusTCP nao encontrado! Instale com: pip install pyModbusTCP")
    sys.exit(1)

HTTP_PORT = 8089

class TwidoMasterController:
    def __init__(self):
        self.host = "172.16.145.150"
        self.port = 502
        self.unit_id = 1
        self.timeout = 1.0
        self.connected = False
        self.client = None
        self.coils_state = [False] * 16
        self.inputs_state = [False] * 16
        self.logs = []
        self.lock = threading.RLock()
        self.routine_running = False
        self.routine_name = ""
        self.routine_start_time = 0

        # Inicia cliente Modbus
        self.reconnect(self.host, self.port)

        # Thread de leitura cíclica (10Hz)
        self.polling_thread = threading.Thread(target=self._poll_loop, daemon=True)
        self.polling_thread.start()

    def log(self, message):
        timestamp = time.strftime("%H:%M:%S")
        entry = f"[{timestamp}] {message}"
        print(entry)
        with self.lock:
            self.logs.append(entry)
            if len(self.logs) > 80:
                self.logs.pop(0)

    def reconnect(self, host, port):
        with self.lock:
            self.host = host
            self.port = int(port)
            if self.client:
                try:
                    self.client.close()
                except Exception:
                    pass
            self.client = ModbusClient(host=self.host, port=self.port, timeout=self.timeout, auto_open=True, unit_id=self.unit_id)
            self.log(f"Configurando Modbus para {self.host}:{self.port} (Unit ID {self.unit_id})...")

    def _poll_loop(self):
        while True:
            try:
                if self.client:
                    # Lê 16 Coils (%M / %Q)
                    c_res = self.client.read_coils(0, 16)
                    # Lê 16 Discrete Inputs (%I)
                    i_res = self.client.read_discrete_inputs(0, 16)

                    # Se falhar a leitura de discrete inputs, tenta ler coils como alternativa caso o Twido use apenas coils
                    if i_res is None:
                        # Alguns Twidos respondem apenas a read_coils ou read_holding_registers
                        pass

                    with self.lock:
                        if c_res is not None:
                            self.coils_state = [bool(b) for b in c_res]
                            self.connected = True
                        else:
                            self.connected = False

                        if i_res is not None:
                            self.inputs_state = [bool(b) for b in i_res]
            except Exception as e:
                with self.lock:
                    self.connected = False
            time.sleep(0.1)

    def write_coil(self, address, value):
        if not (0 <= address < 16):
            return False, "Endereço inválido"
        try:
            res = self.client.write_single_coil(address, bool(value))
            if res:
                self.log(f"Canal {address} -> {'LIGADO (1)' if value else 'DESLIGADO (0)'}")
                return True, "OK"
            else:
                self.log(f"[ERRO] Falha ao escrever no Canal {address}")
                return False, "Falha na comunicação Modbus"
        except Exception as e:
            return False, str(e)

    def pulse_coil(self, address, duration=1.0):
        if not (0 <= address < 16):
            return False, "Endereço inválido"
        def _pulse():
            self.write_coil(address, True)
            time.sleep(duration)
            self.write_coil(address, False)
        t = threading.Thread(target=_pulse, daemon=True)
        t.start()
        return True, f"Pulso de {duration}s disparado no canal {address}"

    def trigger_routine(self, routine_id, trigger_channel, end_channel=0, timeout=25.0):
        if self.routine_running:
            return False, "Uma rotina já está em execução!"

        def _worker():
            self.routine_running = True
            self.routine_name = f"Rotina {routine_id}"
            self.routine_start_time = time.time()
            self.log(f"=== INICIANDO {self.routine_name} ===")
            self.log(f"Ativando Canal de Disparo {trigger_channel}...")

            # 1. Ativa o canal de comando
            self.write_coil(trigger_channel, True)

            # Espera 1.0s para o robô detectar no WaitUntil
            time.sleep(1.0)

            # Desliga o canal de comando (para liberar o WaitDI do robô)
            self.write_coil(trigger_channel, False)
            self.log(f"Canal {trigger_channel} desligado. Aguardando execução do Robô...")

            # 2. Aguarda o retorno de Fim de Ciclo no canal de entrada
            cycle_done = False
            start_t = time.time()
            while time.time() - start_t < timeout:
                with self.lock:
                    if self.inputs_state[end_channel]:
                        cycle_done = True
                        break
                time.sleep(0.05)

            duration = round(time.time() - self.routine_start_time, 2)
            if cycle_done:
                self.log(f"Sucesso: {self.routine_name} concluída com sinal de Fim de Ciclo em {duration}s!")
            else:
                self.log(f"Aviso: Tempo limite atingido ({timeout}s). Não foi detectado sinal no Canal de Retorno {end_channel}.")

            self.routine_running = False
            self.routine_name = ""

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        return True, f"Disparada Rotina {routine_id}"


controller = TwidoMasterController()

HTML_PAGE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Supervisório Mestre - CLP Twido & Robô ABB</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @keyframes pulse-fast {
      0%, 100% { transform: scale(1); opacity: 1; }
      50% { transform: scale(1.05); opacity: 0.85; }
    }
    .anim-pulse { animation: pulse-fast 1s infinite ease-in-out; }
  </style>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen flex flex-col font-sans selection:bg-blue-600 selection:text-white">

  <!-- Header -->
  <header class="bg-slate-900 border-b border-slate-800 px-6 py-4 flex flex-wrap justify-between items-center shadow-lg">
    <div class="flex items-center space-x-3">
      <div class="w-4 h-4 rounded-full transition-all duration-300" id="net-indicator" style="background-color: #ef4444;"></div>
      <div>
        <h1 class="text-xl font-bold tracking-tight text-white flex items-center gap-2">
          Supervisório Mestre Twido &amp; Robô ABB
          <span class="text-xs px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30 font-mono">MODBUS TCP</span>
        </h1>
        <p class="text-xs text-slate-400">Alvo: <span class="font-mono text-emerald-400" id="current-target">-</span> | Status: <span class="font-semibold" id="net-status-text">Desconectado</span></p>
      </div>
    </div>
    
    <!-- Seletor Rápido de IP/Rede -->
    <div class="flex items-center gap-2 bg-slate-800/80 p-1.5 rounded-xl border border-slate-700/80">
      <input type="text" id="target-ip" class="bg-slate-900 border border-slate-700 text-xs text-white rounded-lg px-2.5 py-1.5 w-36 font-mono focus:outline-none focus:border-blue-500" placeholder="IP do Twido" value="172.16.145.150">
      <input type="number" id="target-port" class="bg-slate-900 border border-slate-700 text-xs text-white rounded-lg px-2 py-1.5 w-16 font-mono focus:outline-none focus:border-blue-500" placeholder="Porta" value="502">
      <button onclick="applyConfig()" class="bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg transition shadow-md">
        Conectar
      </button>
      <button onclick="presetLocalSim()" class="bg-slate-700 hover:bg-slate-600 text-slate-300 text-xs px-2.5 py-1.5 rounded-lg transition" title="Muda para 127.0.0.1:1502 (Simulador)">
        Simulador
      </button>
    </div>
  </header>

  <!-- Conteudo Principal -->
  <main class="flex-1 max-w-7xl w-full mx-auto p-6 space-y-6">

    <!-- Banner de Status de Execucao da Rotina -->
    <div id="routine-banner" class="hidden bg-blue-950/80 border border-blue-500/50 rounded-2xl p-4 flex items-center justify-between shadow-2xl">
      <div class="flex items-center gap-4">
        <span class="w-4 h-4 rounded-full bg-blue-400 anim-pulse"></span>
        <div>
          <h3 class="text-base font-bold text-white flex items-center gap-2" id="routine-banner-title">Executando Rotina...</h3>
          <p class="text-xs text-blue-300">Robô em movimento. Aguardando sinal de Fim de Ciclo (DO10_1)...</p>
        </div>
      </div>
      <div class="text-2xl font-black font-mono text-blue-400" id="routine-timer">0.0s</div>
    </div>

    <!-- SEÇÃO 1: PAINEL DE OPERAÇÃO DAS 4 ROTINAS DO ROBÔ -->
    <div class="bg-slate-900/90 rounded-2xl p-6 border border-slate-800 shadow-xl">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-4 border-b border-slate-800/80 pb-3">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            🚀 Execução das Rotinas de Manufatura
            <span class="text-xs font-normal text-slate-400">(Handshake Automático)</span>
          </h2>
          <p class="text-xs text-slate-400 mt-0.5">Selecione o canal físico correspondente à entrada do Robô e dispare o ciclo completo.</p>
        </div>
        <div class="flex items-center gap-2 text-xs text-slate-300 bg-slate-800/80 px-3 py-1 rounded-lg border border-slate-700/60">
          <span>Canal de Retorno (Fim de Ciclo):</span>
          <select id="sel-retorno" class="bg-slate-900 text-emerald-400 font-mono text-xs border border-slate-700 rounded px-1.5 py-0.5" onchange="saveMapping()">
            <!-- Options preenchidos via JS -->
          </select>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
        <!-- Rotina 1 -->
        <div class="bg-slate-950/60 border border-slate-800 hover:border-blue-500/50 rounded-xl p-4 flex flex-col justify-between transition group shadow-md">
          <div>
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase tracking-wider text-blue-400">Rotina 1</span>
              <div class="text-xs flex items-center gap-1 text-slate-400">
                <span>Canal:</span>
                <select id="sel-rot-1" class="bg-slate-900 text-white font-mono text-xs border border-slate-700 rounded px-1" onchange="saveMapping()"></select>
              </div>
            </div>
            <h4 class="font-bold text-white text-sm mb-1">Pegar Peça no Alimentador</h4>
            <p class="text-xs text-slate-400">Desloca para o magazine, fecha garra e recua.</p>
          </div>
          <button onclick="runRoutine(1)" class="mt-4 w-full bg-blue-600 hover:bg-blue-500 text-white font-semibold py-2.5 rounded-lg text-xs transition flex items-center justify-center gap-2 shadow-lg shadow-blue-600/30">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M4.5 3.5v13l11-6.5-11-6.5z"/></svg>
            Disparar Rotina 1
          </button>
        </div>

        <!-- Rotina 2 -->
        <div class="bg-slate-950/60 border border-slate-800 hover:border-emerald-500/50 rounded-xl p-4 flex flex-col justify-between transition group shadow-md">
          <div>
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase tracking-wider text-emerald-400">Rotina 2</span>
              <div class="text-xs flex items-center gap-1 text-slate-400">
                <span>Canal:</span>
                <select id="sel-rot-2" class="bg-slate-900 text-white font-mono text-xs border border-slate-700 rounded px-1" onchange="saveMapping()"></select>
              </div>
            </div>
            <h4 class="font-bold text-white text-sm mb-1">Carregar no Torno CNC</h4>
            <p class="text-xs text-slate-400">Insere a peça na placa da castanha do torno.</p>
          </div>
          <button onclick="runRoutine(2)" class="mt-4 w-full bg-emerald-600 hover:bg-emerald-500 text-white font-semibold py-2.5 rounded-lg text-xs transition flex items-center justify-center gap-2 shadow-lg shadow-emerald-600/30">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M4.5 3.5v13l11-6.5-11-6.5z"/></svg>
            Disparar Rotina 2
          </button>
        </div>

        <!-- Rotina 3 -->
        <div class="bg-slate-950/60 border border-slate-800 hover:border-amber-500/50 rounded-xl p-4 flex flex-col justify-between transition group shadow-md">
          <div>
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase tracking-wider text-amber-400">Rotina 3</span>
              <div class="text-xs flex items-center gap-1 text-slate-400">
                <span>Canal:</span>
                <select id="sel-rot-3" class="bg-slate-900 text-white font-mono text-xs border border-slate-700 rounded px-1" onchange="saveMapping()"></select>
              </div>
            </div>
            <h4 class="font-bold text-white text-sm mb-1">Descarregar do Torno</h4>
            <p class="text-xs text-slate-400">Agarra a peça usinada e retira da castanha.</p>
          </div>
          <button onclick="runRoutine(3)" class="mt-4 w-full bg-amber-600 hover:bg-amber-500 text-white font-semibold py-2.5 rounded-lg text-xs transition flex items-center justify-center gap-2 shadow-lg shadow-amber-600/30">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M4.5 3.5v13l11-6.5-11-6.5z"/></svg>
            Disparar Rotina 3
          </button>
        </div>

        <!-- Rotina 4 -->
        <div class="bg-slate-950/60 border border-slate-800 hover:border-purple-500/50 rounded-xl p-4 flex flex-col justify-between transition group shadow-md">
          <div>
            <div class="flex justify-between items-start mb-2">
              <span class="text-xs font-bold uppercase tracking-wider text-purple-400">Rotina 4</span>
              <div class="text-xs flex items-center gap-1 text-slate-400">
                <span>Canal:</span>
                <select id="sel-rot-4" class="bg-slate-900 text-white font-mono text-xs border border-slate-700 rounded px-1" onchange="saveMapping()"></select>
              </div>
            </div>
            <h4 class="font-bold text-white text-sm mb-1">Despejar na Saída</h4>
            <p class="text-xs text-slate-400">Leva à rampa de saída ou mesa de inspeção.</p>
          </div>
          <button onclick="runRoutine(4)" class="mt-4 w-full bg-purple-600 hover:bg-purple-500 text-white font-semibold py-2.5 rounded-lg text-xs transition flex items-center justify-center gap-2 shadow-lg shadow-purple-600/30">
            <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20"><path d="M4.5 3.5v13l11-6.5-11-6.5z"/></svg>
            Disparar Rotina 4
          </button>
        </div>
      </div>
    </div>

    <!-- SEÇÃO 2: PAINEL DE DIAGNÓSTICO E MAPEAMENTO INDIVIDUAL (16 SAÍDAS) -->
    <div class="bg-slate-900/90 rounded-2xl p-6 border border-slate-800 shadow-xl">
      <div class="flex flex-wrap items-center justify-between gap-2 mb-4 border-b border-slate-800/80 pb-3">
        <div>
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            🔍 Painel de Descoberta e Teste de Saídas (%Q / %M)
            <span class="text-xs font-normal text-slate-400">(Identificação dos Bornes e DI10)</span>
          </h2>
          <p class="text-xs text-slate-400 mt-0.5">
            Clique em <strong>"Pulso"</strong> ou <strong>"Toggle"</strong> em cada canal e olhe no FlexPendant ou nos LEDs do módulo DSQC 652 do robô qual DI10 acendeu.
            Digite o nome na caixinha para salvar o mapeamento!
          </p>
        </div>
        <button onclick="clearAllCoils()" class="bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30 text-xs font-semibold px-3 py-1.5 rounded-lg transition">
          Desligar Todas as Saídas
        </button>
      </div>

      <!-- Grid de 16 canais de saída -->
      <div class="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-8 gap-3" id="coils-grid">
        <!-- Gerado via JavaScript -->
      </div>
    </div>

    <!-- SEÇÃO 3: MONITORAMENTO DE ENTRADAS (%I - RETORNO DO ROBÔ) E LOGS -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      
      <!-- Card Entradas Digitais (%I) -->
      <div class="bg-slate-900/90 rounded-2xl p-5 border border-slate-800 shadow-xl flex flex-col">
        <h3 class="text-sm font-bold text-white mb-2 flex items-center gap-2">
          📥 Entradas Digitais do Twido (%I0.0 a %I0.15)
        </h3>
        <p class="text-xs text-slate-400 mb-4">Acompanhe qual entrada pisca quando o robô der o pulso de término (DO10_1).</p>
        
        <div class="grid grid-cols-4 gap-2.5 flex-1" id="inputs-grid">
          <!-- Gerado via JavaScript -->
        </div>
      </div>

      <!-- Card Terminal de Logs -->
      <div class="md:col-span-2 bg-slate-900/90 rounded-2xl p-5 border border-slate-800 shadow-xl flex flex-col">
        <div class="flex justify-between items-center mb-3">
          <h3 class="text-sm font-bold text-white flex items-center gap-2">
            📋 Registro de Eventos e Comunicação
          </h3>
          <button onclick="clearLogs()" class="text-xs text-slate-400 hover:text-white transition">Limpar</button>
        </div>
        <div class="flex-1 bg-slate-950 rounded-xl p-3 font-mono text-xs text-slate-300 overflow-y-auto max-h-56 space-y-1 border border-slate-800" id="log-box">
          Aguardando conexão...
        </div>
      </div>

    </div>

  </main>

  <!-- Script da Interface -->
  <script>
    let config = {
      ip: '127.0.0.1',
      port: 1502,
      r1: 0,
      r2: 1,
      r3: 2,
      r4: 3,
      ret: 0,
      notes: {}
    };

    // Carrega configuracoes salvas do LocalStorage
    try {
      const saved = localStorage.getItem('twido_supervisor_cfg');
      if (saved) {
        config = Object.assign(config, JSON.parse(saved));
      }
    } catch (e) {}

    document.getElementById('target-ip').value = config.ip;
    document.getElementById('target-port').value = config.port;

    // Inicializa selects de rotinas
    function initSelects() {
      const sels = ['sel-rot-1', 'sel-rot-2', 'sel-rot-3', 'sel-rot-4', 'sel-retorno'];
      sels.forEach(sId => {
        const el = document.getElementById(sId);
        el.innerHTML = '';
        for (let i = 0; i < 16; i++) {
          const opt = document.createElement('option');
          opt.value = i;
          opt.innerText = `Ch ${i} (%M${i} / %Q0.${i})`;
          el.appendChild(opt);
        }
      });

      document.getElementById('sel-rot-1').value = config.r1;
      document.getElementById('sel-rot-2').value = config.r2;
      document.getElementById('sel-rot-3').value = config.r3;
      document.getElementById('sel-rot-4').value = config.r4;
      document.getElementById('sel-retorno').value = config.ret;
    }

    function saveMapping() {
      config.r1 = parseInt(document.getElementById('sel-rot-1').value);
      config.r2 = parseInt(document.getElementById('sel-rot-2').value);
      config.r3 = parseInt(document.getElementById('sel-rot-3').value);
      config.r4 = parseInt(document.getElementById('sel-rot-4').value);
      config.ret = parseInt(document.getElementById('sel-retorno').value);
      localStorage.setItem('twido_supervisor_cfg', JSON.stringify(config));
    }

    function saveNote(ch, val) {
      config.notes[ch] = val;
      localStorage.setItem('twido_supervisor_cfg', JSON.stringify(config));
    }

    // Renderiza o grid de 16 Coils
    function buildCoilsGrid() {
      const container = document.getElementById('coils-grid');
      container.innerHTML = '';
      for (let i = 0; i < 16; i++) {
        const note = config.notes[i] || '';
        const card = document.createElement('div');
        card.id = `coil-card-${i}`;
        card.className = "bg-slate-950 border border-slate-800 rounded-xl p-3 flex flex-col justify-between shadow-md";
        card.innerHTML = `
          <div>
            <div class="flex justify-between items-center mb-1">
              <span class="text-xs font-bold text-slate-300 font-mono">Ch ${i}</span>
              <span id="coil-dot-${i}" class="w-2.5 h-2.5 rounded-full bg-slate-700"></span>
            </div>
            <div class="text-[10px] text-slate-500 font-mono">%M${i} / %Q0.${i}</div>
            <input type="text" class="mt-2 w-full bg-slate-900 border border-slate-800 rounded px-1.5 py-0.5 text-[11px] text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-500" placeholder="Ex: DI10_9" value="${note}" oninput="saveNote(${i}, this.value)">
          </div>
          <div class="mt-3 flex gap-1.5">
            <button onclick="pulseCoil(${i})" class="flex-1 bg-blue-600/30 hover:bg-blue-600 border border-blue-500/40 text-blue-200 hover:text-white text-[10px] font-semibold py-1 rounded transition text-center" title="Pulso de 1s">
              Pulso
            </button>
            <button id="coil-tog-btn-${i}" onclick="toggleCoil(${i})" class="flex-1 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 text-[10px] font-semibold py-1 rounded transition text-center">
              Ligar
            </button>
          </div>
        `;
        container.appendChild(card);
      }
    }

    // Renderiza o grid de 16 Entradas
    function buildInputsGrid() {
      const container = document.getElementById('inputs-grid');
      container.innerHTML = '';
      for (let i = 0; i < 16; i++) {
        const item = document.createElement('div');
        item.id = `in-item-${i}`;
        item.className = "bg-slate-950 border border-slate-800 rounded-lg p-2 flex items-center justify-between";
        item.innerHTML = `
          <div>
            <div class="text-[11px] font-bold text-slate-300 font-mono">In ${i}</div>
            <div class="text-[9px] text-slate-500 font-mono">%I0.${i}</div>
          </div>
          <span id="in-dot-${i}" class="w-3 h-3 rounded-full bg-slate-700"></span>
        `;
        container.appendChild(item);
      }
    }

    let lastCoils = [];
    let lastInputs = [];

    // Polling de Status
    async function updateStatus() {
      try {
        const res = await fetch('/api/status');
        const data = await res.json();

        // Conexao
        const ind = document.getElementById('net-indicator');
        const txt = document.getElementById('net-status-text');
        const tgt = document.getElementById('current-target');
        tgt.innerText = `${data.host}:${data.port}`;

        if (data.connected) {
          ind.style.backgroundColor = '#10b981';
          ind.style.boxShadow = '0 0 10px #10b981';
          txt.innerText = 'Conectado';
          txt.className = 'font-semibold text-emerald-400';
        } else {
          ind.style.backgroundColor = '#ef4444';
          ind.style.boxShadow = 'none';
          txt.innerText = 'Desconectado';
          txt.className = 'font-semibold text-rose-400';
        }

        // Atualiza Coils
        lastCoils = data.coils;
        data.coils.forEach((val, i) => {
          const dot = document.getElementById(`coil-dot-${i}`);
          const card = document.getElementById(`coil-card-${i}`);
          const togBtn = document.getElementById(`coil-tog-btn-${i}`);
          if (dot && togBtn && card) {
            if (val) {
              dot.className = "w-2.5 h-2.5 rounded-full bg-emerald-400 shadow-md shadow-emerald-400/50";
              card.className = "bg-emerald-950/20 border border-emerald-500/50 rounded-xl p-3 flex flex-col justify-between shadow-md";
              togBtn.innerText = "Desligar";
              togBtn.className = "flex-1 bg-red-600/40 hover:bg-red-600 border border-red-500 text-red-100 text-[10px] font-semibold py-1 rounded transition text-center";
            } else {
              dot.className = "w-2.5 h-2.5 rounded-full bg-slate-700";
              card.className = "bg-slate-950 border border-slate-800 rounded-xl p-3 flex flex-col justify-between shadow-md";
              togBtn.innerText = "Ligar";
              togBtn.className = "flex-1 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 text-[10px] font-semibold py-1 rounded transition text-center";
            }
          }
        });

        // Atualiza Inputs
        lastInputs = data.inputs;
        data.inputs.forEach((val, i) => {
          const dot = document.getElementById(`in-dot-${i}`);
          const item = document.getElementById(`in-item-${i}`);
          if (dot && item) {
            if (val) {
              dot.className = "w-3 h-3 rounded-full bg-emerald-400 shadow-md shadow-emerald-400/50";
              item.className = "bg-emerald-950/40 border border-emerald-500 rounded-lg p-2 flex items-center justify-between";
            } else {
              dot.className = "w-3 h-3 rounded-full bg-slate-700";
              item.className = "bg-slate-950 border border-slate-800 rounded-lg p-2 flex items-center justify-between";
            }
          }
        });

        // Banner de Rotina em execucao
        const banner = document.getElementById('routine-banner');
        if (data.routine_running) {
          banner.classList.remove('hidden');
          document.getElementById('routine-banner-title').innerText = `Executando ${data.routine_name}...`;
          const elapsed = (Date.now() / 1000 - data.routine_start_time).toFixed(1);
          document.getElementById('routine-timer').innerText = `${elapsed}s`;
        } else {
          banner.classList.add('hidden');
        }

        // Logs
        const logBox = document.getElementById('log-box');
        if (data.logs && data.logs.length > 0) {
          logBox.innerHTML = data.logs.map(l => `<div class="leading-relaxed">${l}</div>`).join('');
          logBox.scrollTop = logBox.scrollHeight;
        }

      } catch (e) {}
    }

    async function applyConfig() {
      const ip = document.getElementById('target-ip').value.trim();
      const port = parseInt(document.getElementById('target-port').value.trim());
      config.ip = ip;
      config.port = port;
      localStorage.setItem('twido_supervisor_cfg', JSON.stringify(config));
      await fetch(`/api/config?ip=${encodeURIComponent(ip)}&port=${port}`);
    }

    function presetLocalSim() {
      document.getElementById('target-ip').value = '127.0.0.1';
      document.getElementById('target-port').value = '1502';
      applyConfig();
    }

    async function toggleCoil(ch) {
      const current = lastCoils[ch] || false;
      const nextVal = current ? 0 : 1;
      await fetch(`/api/write_coil?ch=${ch}&val=${nextVal}`);
    }

    async function pulseCoil(ch) {
      await fetch(`/api/pulse_coil?ch=${ch}&duration=1.0`);
    }

    async function clearAllCoils() {
      for (let i = 0; i < 16; i++) {
        if (lastCoils[i]) {
          await fetch(`/api/write_coil?ch=${i}&val=0`);
        }
      }
    }

    async function runRoutine(id) {
      const triggerCh = config[`r${id}`];
      const endCh = config.ret;
      await fetch(`/api/run_routine?id=${id}&trigger=${triggerCh}&end=${endCh}`);
    }

    function clearLogs() {
      document.getElementById('log-box').innerHTML = '';
    }

    initSelects();
    buildCoilsGrid();
    buildInputsGrid();
    setInterval(updateStatus, 300);
  </script>
</body>
</html>
"""

class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        url = urlparse(self.path)
        qs = parse_qs(url.query)

        if url.path == "/" or url.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))

        elif url.path == "/api/status":
            with controller.lock:
                data = {
                    "connected": controller.connected,
                    "host": controller.host,
                    "port": controller.port,
                    "coils": controller.coils_state,
                    "inputs": controller.inputs_state,
                    "routine_running": controller.routine_running,
                    "routine_name": controller.routine_name,
                    "routine_start_time": controller.routine_start_time,
                    "logs": controller.logs[-30:]
                }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))

        elif url.path == "/api/config":
            ip = qs.get("ip", ["127.0.0.1"])[0]
            port = qs.get("port", ["1502"])[0]
            controller.reconnect(ip, port)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True}).encode("utf-8"))

        elif url.path == "/api/write_coil":
            ch = int(qs.get("ch", [0])[0])
            val = int(qs.get("val", [0])[0]) == 1
            ok, msg = controller.write_coil(ch, val)
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": ok, "msg": msg}).encode("utf-8"))

        elif url.path == "/api/pulse_coil":
            ch = int(qs.get("ch", [0])[0])
            duration = float(qs.get("duration", [1.0])[0])
            ok, msg = controller.pulse_coil(ch, duration)
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": ok, "msg": msg}).encode("utf-8"))

        elif url.path == "/api/run_routine":
            routine_id = int(qs.get("id", [1])[0])
            trigger_ch = int(qs.get("trigger", [0])[0])
            end_ch = int(qs.get("end", [0])[0])
            ok, msg = controller.trigger_routine(routine_id, trigger_ch, end_ch)
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": ok, "msg": msg}).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    server = ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), RequestHandler)
    print("=" * 65)
    print("   SUPERVISÓRIO MESTRE TWIDO & ROBÔ ABB - SERVIDOR ATIVO")
    print("=" * 65)
    print(f" Interface Web disponível em: http://localhost:{HTTP_PORT}")
    print(f" Alvo Modbus inicial: {controller.host}:{controller.port}")
    print(" Pressione Ctrl+C para encerrar.")
    print("=" * 65)
    server.serve_forever()

if __name__ == "__main__":
    run_server()
