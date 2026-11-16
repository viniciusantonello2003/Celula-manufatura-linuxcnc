import os
from gerar_expansao_completa import (
    main_nodes, ok1_nodes, nok1_nodes, ok2_nodes, nok2_nodes, coords, view_width
)
from gerar_todo_projeto import all_places, all_transitions
from gerar_html_completo import svg_full

# Montando a lógica do JavaScript do Simulador
# M dict
m_dict_entries = ", ".join([f"{p}: 1" if p in ['P1', 'P3', 'P7', 'P12', 'P16'] else f"{p}: 0" for p in all_places])

js_logic = f"""
    // Petri Net State ({len(all_places)} Places) — P0 inicia em 0 e aguarda o disparo de T_In
    let M = {{ {m_dict_entries} }};

    let countNOK1 = 0;
    let countOK1 = 0;
    let countNOK2 = 0;
    let countOK2 = 0;
    let autoInterval = null;
    let autoDelay = 1000;

    let scale = 1.0;
    let panX = 0;
    let panY = 0;
    let isDragging = false;
    let startX = 0;
    let startY = 0;

    const viewport = document.getElementById('viewport');
    const svgEl = document.getElementById('svgPetri');

    function applyTransform() {{
      svgEl.style.transform = `translate(${{panX}}px, ${{panY}}px) scale(${{scale}})`;
      document.getElementById('lblZoom').innerText = `${{Math.round(scale * 100)}}%`;
    }}

    function fitToScreen() {{
      const vRect = viewport.getBoundingClientRect();
      const sWidth = {view_width};
      const sHeight = 700;
      scale = Math.min((vRect.width - 40) / sWidth, (vRect.height - 40) / sHeight);
      panX = (vRect.width - sWidth * scale) / 2;
      panY = (vRect.height - sHeight * scale) / 2;
      applyTransform();
    }}

    window.addEventListener('resize', fitToScreen);
    window.addEventListener('DOMContentLoaded', fitToScreen);

    viewport.addEventListener('mousedown', (e) => {{
      if (e.target.closest('.t-node')) return;
      isDragging = true;
      startX = e.clientX - panX;
      startY = e.clientY - panY;
      viewport.classList.add('grabbing-cursor');
    }});

    window.addEventListener('mousemove', (e) => {{
      if (!isDragging) return;
      panX = e.clientX - startX;
      panY = e.clientY - startY;
      applyTransform();
    }});

    window.addEventListener('mouseup', () => {{
      isDragging = false;
      viewport.classList.remove('grabbing-cursor');
    }});

    viewport.addEventListener('wheel', (e) => {{
      e.preventDefault();
      const rect = viewport.getBoundingClientRect();
      const mouseX = e.clientX - rect.left;
      const mouseY = e.clientY - rect.top;

      const zoomFactor = e.deltaY < 0 ? 1.15 : 0.85;
      const newScale = Math.min(Math.max(scale * zoomFactor, 0.15), 3.5);

      panX = mouseX - (mouseX - panX) * (newScale / scale);
      panY = mouseY - (mouseY - panY) * (newScale / scale);
      scale = newScale;

      applyTransform();
    }}, {{ passive: false }});

    document.getElementById('btnZoomIn').onclick = () => {{ scale = Math.min(scale * 1.25, 3.5); applyTransform(); }};
    document.getElementById('btnZoomOut').onclick = () => {{ scale = Math.max(scale * 0.8, 0.15); applyTransform(); }};
    document.getElementById('btnFit').onclick = fitToScreen;
    document.getElementById('btn100').onclick = () => {{ scale = 1.0; panX = 0; panY = 0; applyTransform(); }};

    document.getElementById('btnFullscreen').onclick = () => {{
      if (!document.fullscreenElement) {{
        document.documentElement.requestFullscreen().catch(() => {{}});
      }} else {{
        document.exitFullscreen().catch(() => {{}});
      }}
    }};

    // Condicoes de Habilitacao ({len(all_transitions)} Transicoes)
    function isEn(t) {{
      if (t === 'T_In') return M.P0 === 0;
      // Torno Carga
      if (t === 'T0') return M.P0 >= 1 && M.P3 >= 1 && M.P1 >= 1;
      if (t === 'T0_1') return M.P4_1 >= 1 && M.P2 >= 1;
      if (t === 'T0_2') return M.P4_2 >= 1 && M.P2 >= 1;
      if (t === 'T1') return M.P4_3 >= 1 && M.P2 >= 1;
      // Torneamento
      if (t === 'T2') return M.P5 >= 1;
      // Torno Descarga
      if (t === 'T3') return M.P6 >= 1 && M.P7 >= 1 && M.P1 >= 1;
      if (t === 'T3_1') return M.P8_1 >= 1 && M.P2 >= 1;
      if (t === 'T3_2') return M.P8_2 >= 1 && M.P2 >= 1;
      if (t === 'T4') return M.P8_3 >= 1 && M.P2 >= 1;
      // Inspecao 1
      if (t === 'T5') return M.P9 >= 1 && M.P1 >= 1; // NOK 1
      if (t === 'T5_1') return M.P10_1 >= 1 && M.P2 >= 1;
      if (t === 'T5_2') return M.P10_2 >= 1 && M.P2 >= 1;
      if (t === 'T6') return M.P10_3 >= 1 && M.P2 >= 1;
      // Carga Fresa
      if (t === 'T7') return M.P9 >= 1 && M.P1 >= 1 && M.P12 >= 1; // OK 1 -> Fresa
      if (t === 'T7_1') return M.P13_1 >= 1 && M.P2 >= 1;
      if (t === 'T7_2') return M.P13_2 >= 1 && M.P2 >= 1;
      if (t === 'T8') return M.P13_3 >= 1 && M.P2 >= 1;
      // Fresamento
      if (t === 'T9') return M.P14 >= 1;
      // Descarga Fresa
      if (t === 'T10') return M.P15 >= 1 && M.P16 >= 1 && M.P1 >= 1;
      if (t === 'T10_1') return M.P17_1 >= 1 && M.P2 >= 1;
      if (t === 'T10_2') return M.P17_2 >= 1 && M.P2 >= 1;
      if (t === 'T11') return M.P17_3 >= 1 && M.P2 >= 1;
      // Inspecao 2 - Palete OK
      if (t === 'T12') return M.P18 >= 1 && M.P1 >= 1; // OK 2 -> Palete
      if (t === 'T12_1') return M.P19_1 >= 1 && M.P2 >= 1;
      if (t === 'T12_2') return M.P19_2 >= 1 && M.P2 >= 1;
      if (t === 'T13') return M.P19_3 >= 1 && M.P2 >= 1;
      // Inspecao 2 - Sucata Fresa
      if (t === 'T14') return M.P18 >= 1 && M.P1 >= 1; // NOK 2
      if (t === 'T14_1') return M.P21_1 >= 1 && M.P2 >= 1;
      if (t === 'T14_2') return M.P21_2 >= 1 && M.P2 >= 1;
      if (t === 'T15') return M.P21_3 >= 1 && M.P2 >= 1;
      return false;
    }}

    function fire(t) {{
      if (!isEn(t)) return false;

      const tEl = document.getElementById(`tr_${{t}}`);
      if (tEl) {{
        tEl.classList.add('firing');
        setTimeout(() => tEl.classList.remove('firing'), 250);
      }}

      let logText = "";

      if (t === 'T_In') {{
        M.P0 = 1;
        logText = "T_In: Sensor detectou tarugo! Ficha em P0. T0 habilitada.";
      }} else if (t === 'T0') {{
        M.P0 = 0; M.P3 = 0; M.P1 = 0;
        M.P4_1 = 1; M.P2 = 1;
        logText = "T0: Inicia Carga do Torno! Comanda abrir porta e abrir castanhas (P4_1=1). Robô: P1(0)➔P2(1).";
      }} else if (t === 'T0_1') {{
        M.P4_1 = 0; M.P4_2 = 1;
        logText = "T0_1: Porta e Castanhas abertas! Robô alimenta placa do Torno (P4_2=1).";
      }} else if (t === 'T0_2') {{
        M.P4_2 = 0; M.P4_3 = 1;
        logText = "T0_2: Tarugo inserido! Comanda fechar castanha, recuar robô e fechar porta (P4_3=1).";
      }} else if (t === 'T1') {{
        M.P4_3 = 0; M.P2 = 0;
        M.P1 = 1; M.P5 = 1;
        logText = "T1: Torno travado e Robô em Home! Torneamento iniciado (P5=1). Robô Livre: P2(0)➔P1(1).";
      }} else if (t === 'T2') {{
        M.P5 = 0; M.P6 = 1;
        logText = "T2: Fim do torneamento (M30)! Porta abre. Torno Concluído (P6=1).";
      }} else if (t === 'T3') {{
        M.P6 = 0; M.P7 = 0; M.P1 = 0;
        M.P8_1 = 1; M.P2 = 1;
        logText = "T3: Insp 1 livre! Robô engaja para descarregar torno (P8_1=1).";
      }} else if (t === 'T3_1') {{
        M.P8_1 = 0; M.P8_2 = 1; M.P3 = 1;
        logText = "T3_1: Castanha abre! Robô translada para Insp 1 (TORNO P3 LIBERADO!).";
      }} else if (t === 'T3_2') {{
        M.P8_2 = 0; M.P8_3 = 1;
        logText = "T3_2: Peça assentada no berço de Insp 1. Robô solta e recua (P8_3=1).";
      }} else if (t === 'T4') {{
        M.P8_3 = 0; M.P2 = 0;
        M.P1 = 1; M.P9 = 1;
        logText = "T4: Robô em Home! Câmera 1 OpenCV afere diâmetros (P9=1).";
      }} else if (t === 'T5') {{
        M.P9 = 0; M.P1 = 0;
        M.P10_1 = 1; M.P2 = 1;
        logText = "T5 [DECISÃO 1]: REPROVADO no Torno (NOK 1)! Robô engaja para refugo (P10_1=1).";
      }} else if (t === 'T5_1') {{
        M.P10_1 = 0; M.P10_2 = 1;
        logText = "T5_1: Refugo seguro pela garra! Robô translada p/ Sucata 1 (P10_2=1).";
      }} else if (t === 'T5_2') {{
        M.P10_2 = 0; M.P10_3 = 1; M.P7 = 1;
        logText = "T5_2: Robô sobre Sucata 1. Solta peça (INSP 1 P7 LIBERADA!).";
      }} else if (t === 'T6') {{
        M.P10_3 = 0; M.P2 = 0;
        M.P11 = 1; M.P1 = 1;
        countNOK1++;
        logText = "T6: Peça na Caixa de Sucata 1 (P11=1)! Robô em Home: P2(0)➔P1(1).";
      }} else if (t === 'T7') {{
        M.P9 = 0; M.P1 = 0; M.P12 = 0;
        M.P13_1 = 1; M.P2 = 1;
        countOK1++;
        logText = "T7 [DECISÃO 1]: APROVADO Torno (OK 1)! Fresa inicia abertura de porta/morsa (P13_1=1).";
      }} else if (t === 'T7_1') {{
        M.P13_1 = 0; M.P13_2 = 1; M.P7 = 1;
        logText = "T7_1: Fresa aberta! Robô pega da Insp 1 e leva à Fresa (INSP 1 P7 LIBERADA!).";
      }} else if (t === 'T7_2') {{
        M.P13_2 = 0; M.P13_3 = 1;
        logText = "T7_2: Peça na morsa da Fresa! Comanda fechar morsa/porta e recuar robô (P13_3=1).";
      }} else if (t === 'T8') {{
        M.P13_3 = 0; M.P2 = 0;
        M.P1 = 1; M.P14 = 1;
        logText = "T8: Morsa travada e Robô em Home! Fresamento iniciado (P14=1) — CONCORRÊNCIA ATIVA!";
      }} else if (t === 'T9') {{
        M.P14 = 0; M.P15 = 1;
        logText = "T9: Fim da furação dos 4 furos (M30)! Porta abre. Fresa Concluída (P15=1).";
      }} else if (t === 'T10') {{
        M.P15 = 0; M.P16 = 0; M.P1 = 0;
        M.P17_1 = 1; M.P2 = 1;
        logText = "T10: Insp 2 livre! Robô engaja para descarregar a Fresa (P17_1=1).";
      }} else if (t === 'T10_1') {{
        M.P17_1 = 0; M.P17_2 = 1; M.P12 = 1;
        logText = "T10_1: Morsa abre! Robô translada para Insp 2 (FRESA P12 LIBERADA!).";
      }} else if (t === 'T10_2') {{
        M.P17_2 = 0; M.P17_3 = 1;
        logText = "T10_2: Peça assentada na mesa de Insp 2. Robô solta e recua (P17_3=1).";
      }} else if (t === 'T11') {{
        M.P17_3 = 0; M.P2 = 0;
        M.P1 = 1; M.P18 = 1;
        logText = "T11: Robô em Home! Câmera 2 OpenCV afere furação e acabamento (P18=1).";
      }} else if (t === 'T12') {{
        M.P18 = 0; M.P1 = 0;
        M.P19_1 = 1; M.P2 = 1;
        logText = "T12 [DECISÃO 2]: APROVADO Final (OK 2)! Robô engaja para Palete Conforme (P19_1=1).";
      }} else if (t === 'T12_1') {{
        M.P19_1 = 0; M.P19_2 = 1;
        logText = "T12_1: Flange boa segura pelo robô! Translada para Palete OK (P19_2=1).";
      }} else if (t === 'T12_2') {{
        M.P19_2 = 0; M.P19_3 = 1; M.P16 = 1;
        logText = "T12_2: Robô sobre Palete. Solta peça (INSP 2 P16 LIBERADA!).";
      }} else if (t === 'T13') {{
        M.P19_3 = 0; M.P2 = 0;
        M.P20 = 1; M.P1 = 1;
        countOK2++;
        logText = "T13: Flange entregue no Palete de Peças Aprovadas (P20=1)! Robô em Home.";
      }} else if (t === 'T14') {{
        M.P18 = 0; M.P1 = 0;
        M.P21_1 = 1; M.P2 = 1;
        logText = "T14 [DECISÃO 2]: REPROVADO na Furação (NOK 2)! Robô engaja para refugo (P21_1=1).";
      }} else if (t === 'T14_1') {{
        M.P21_1 = 0; M.P21_2 = 1;
        logText = "T14_1: Refugo 2 seguro pela garra! Translada para Sucata 2 (P21_2=1).";
      }} else if (t === 'T14_2') {{
        M.P21_2 = 0; M.P21_3 = 1; M.P16 = 1;
        logText = "T14_2: Robô sobre Sucata 2. Solta peça (INSP 2 P16 LIBERADA!).";
      }} else if (t === 'T15') {{
        M.P21_3 = 0; M.P2 = 0;
        M.P22 = 1; M.P1 = 1;
        countNOK2++;
        logText = "T15: Peça na Caixa de Sucata da Fresa (P22=1)! Robô em Home.";
      }}

      addLog(logText);
      document.getElementById('lblAction').innerText = logText;
      update();
      return true;
    }}

    function userFire(t) {{
      if (isEn(t)) {{
        fire(t);
      }}
    }}

    function addLog(msg) {{
      const now = new Date().toTimeString().split(' ')[0];
      const log = document.getElementById('logConsole');
      const item = document.createElement('div');
      item.innerHTML = `<span class="text-slate-500">[${{now}}]</span> ${{msg}}`;
      log.prepend(item);
    }}

    function toggleLogModal() {{
      const modal = document.getElementById('logModal');
      modal.classList.toggle('hidden');
      modal.classList.toggle('flex');
    }}

    function toggleRestrictionsModal() {{
      const modal = document.getElementById('restModal');
      modal.classList.toggle('hidden');
      modal.classList.toggle('flex');
    }}

    function update() {{
      for (const k of Object.keys(M)) {{
        const dot = document.getElementById(`tk_${{k}}`);
        if (dot) {{
          dot.classList.toggle('hidden', M[k] === 0);
        }}
      }}

      // Telemetria Robô
      const cardRobo = document.getElementById('cardRobo');
      const stRobo = document.getElementById('stRobo');
      const subRobo = document.getElementById('subRobo');
      const dotRobo = document.getElementById('dotRobo');

      if (M.P1 === 1) {{
        cardRobo.className = "p-2 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-between transition-all shadow-sm";
        stRobo.className = "text-emerald-400 font-bold text-sm block leading-tight";
        stRobo.innerText = "P1: LIVRE";
        subRobo.innerText = "Disponível para transporte e transições";
        dotRobo.className = "w-4 h-4 rounded-full bg-emerald-400/30 border border-emerald-400 flex items-center justify-center";
      }} else {{
        cardRobo.className = "p-2 rounded-xl bg-amber-500/10 border border-amber-500/40 flex items-center justify-between transition-all shadow-sm";
        stRobo.className = "text-amber-400 font-bold text-sm block leading-tight";
        stRobo.innerText = "P2: OPERANDO";
        subRobo.innerText = "Robô manipulando peça / máquina";
        dotRobo.className = "w-4 h-4 rounded-full bg-amber-400/30 border border-amber-400 flex items-center justify-center animate-ping";
      }}

      // Telemetria Torno
      const cardTorno = document.getElementById('cardTorno');
      const stTorno = document.getElementById('stTorno');
      const subTorno = document.getElementById('subTorno');
      const spinTorno = document.getElementById('spinTorno');

      if (M.P5 === 1) {{
        cardTorno.className = "p-2 rounded-xl bg-blue-500/20 border border-blue-500/40 flex items-center justify-between transition-all shadow-sm";
        stTorno.innerText = "TORNEANDO (P5=1)";
        stTorno.className = "text-blue-300 font-bold text-sm block leading-tight";
        subTorno.innerText = "Placa girando a 2500 RPM • Porta fechada";
        spinTorno.classList.remove('hidden');
        spinTorno.classList.add('spinning');
      }} else if (M.P3 === 1) {{
        cardTorno.className = "p-2 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between transition-all shadow-sm";
        stTorno.innerText = "LIVRE (P3=1)";
        stTorno.className = "text-blue-400 font-bold text-sm block leading-tight";
        subTorno.innerText = "Pronto para receber tarugo";
        spinTorno.classList.add('hidden');
      }} else if (M.P4_1 === 1 || M.P4_2 === 1 || M.P4_3 === 1) {{
        cardTorno.className = "p-2 rounded-xl bg-sky-500/20 border border-sky-500/50 flex items-center justify-between transition-all shadow-sm";
        stTorno.innerText = "CARGA TORNO";
        stTorno.className = "text-sky-300 font-bold text-sm block leading-tight";
        subTorno.innerText = M.P4_1 ? "P4_1: Abrindo Porta/Castanha" : (M.P4_2 ? "P4_2: Robô Alimentando" : "P4_3: Fechando Castanha/Porta");
        spinTorno.classList.add('hidden');
      }} else if (M.P6 === 1) {{
        cardTorno.className = "p-2 rounded-xl bg-slate-900/60 border border-slate-700 flex items-center justify-between transition-all shadow-sm";
        stTorno.innerText = "CONCLUÍDO (P6=1)";
        stTorno.className = "text-slate-300 font-bold text-sm block leading-tight";
        subTorno.innerText = "Aguardando retirada para Insp 1";
        spinTorno.classList.add('hidden');
      }}

      // Telemetria Insp 1
      const cardInsp1 = document.getElementById('cardInsp1');
      const stInsp1 = document.getElementById('stInsp1');
      const subInsp1 = document.getElementById('subInsp1');
      const beamInsp1 = document.getElementById('beamInsp1');

      if (M.P9 === 1) {{
        cardInsp1.className = "p-2 rounded-xl bg-purple-500/20 border border-purple-500/40 flex items-center justify-between transition-all shadow-sm";
        stInsp1.innerText = "INSPECIONANDO (P9=1)";
        stInsp1.className = "text-purple-300 font-bold text-sm block leading-tight";
        subInsp1.innerText = "OpenCV: analisando diâmetros do torno";
        beamInsp1.classList.remove('hidden');
      }} else if (M.P7 === 1) {{
        cardInsp1.className = "p-2 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between transition-all shadow-sm";
        stInsp1.innerText = "LIVRE (P7=1)";
        stInsp1.className = "text-purple-400 font-bold text-sm block leading-tight";
        subInsp1.innerText = "Estação de visão pós-torno pronta";
        beamInsp1.classList.add('hidden');
      }} else {{
        cardInsp1.className = "p-2 rounded-xl bg-slate-900/60 border border-slate-700 flex items-center justify-between transition-all shadow-sm";
        stInsp1.innerText = "OCUPADO";
        stInsp1.className = "text-slate-300 font-bold text-sm block leading-tight";
        subInsp1.innerText = "Transferência / Inspeção em curso";
        beamInsp1.classList.add('hidden');
      }}

      // Telemetria Fresa
      const cardFresa = document.getElementById('cardFresa');
      const stFresa = document.getElementById('stFresa');
      const subFresa = document.getElementById('subFresa');
      const spinFresa = document.getElementById('spinFresa');

      if (M.P14 === 1) {{
        cardFresa.className = "p-2 rounded-xl bg-amber-500/20 border border-amber-500/40 flex items-center justify-between transition-all shadow-sm";
        stFresa.innerText = "FRESANDO (P14=1)";
        stFresa.className = "text-amber-300 font-bold text-sm block leading-tight";
        subFresa.innerText = "Furação dos 4 furos • Morsa travada";
        spinFresa.classList.remove('hidden');
        spinFresa.classList.add('spinning');
      }} else if (M.P12 === 1) {{
        cardFresa.className = "p-2 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between transition-all shadow-sm";
        stFresa.innerText = "LIVRE (P12=1)";
        stFresa.className = "text-amber-400 font-bold text-sm block leading-tight";
        subFresa.innerText = "Pronta para receber peça aprovada";
        spinFresa.classList.add('hidden');
      }} else if (M.P13_1 === 1 || M.P13_2 === 1 || M.P13_3 === 1) {{
        cardFresa.className = "p-2 rounded-xl bg-amber-500/20 border border-amber-500/50 flex items-center justify-between transition-all shadow-sm";
        stFresa.innerText = "CARGA FRESA";
        stFresa.className = "text-amber-300 font-bold text-sm block leading-tight";
        subFresa.innerText = M.P13_1 ? "P13_1: Abrindo Porta/Morsa" : (M.P13_2 ? "P13_2: Robô Alimentando" : "P13_3: Fechando Morsa/Porta");
        spinFresa.classList.add('hidden');
      }} else if (M.P15 === 1) {{
        cardFresa.className = "p-2 rounded-xl bg-slate-900/60 border border-slate-700 flex items-center justify-between transition-all shadow-sm";
        stFresa.innerText = "CONCLUÍDO (P15=1)";
        stFresa.className = "text-slate-300 font-bold text-sm block leading-tight";
        subFresa.innerText = "Aguardando retirada para Insp 2";
        spinFresa.classList.add('hidden');
      }}

      // Telemetria Insp 2
      const cardInsp2 = document.getElementById('cardInsp2');
      const stInsp2 = document.getElementById('stInsp2');
      const subInsp2 = document.getElementById('subInsp2');
      const beamInsp2 = document.getElementById('beamInsp2');

      if (M.P18 === 1) {{
        cardInsp2.className = "p-2 rounded-xl bg-purple-500/20 border border-purple-500/40 flex items-center justify-between transition-all shadow-sm";
        stInsp2.innerText = "INSPECIONANDO (P18=1)";
        stInsp2.className = "text-purple-300 font-bold text-sm block leading-tight";
        subInsp2.innerText = "OpenCV: inspeção final de furação";
        beamInsp2.classList.remove('hidden');
      }} else if (M.P16 === 1) {{
        cardInsp2.className = "p-2 rounded-xl bg-slate-900 border border-slate-800 flex items-center justify-between transition-all shadow-sm";
        stInsp2.innerText = "LIVRE (P16=1)";
        stInsp2.className = "text-purple-400 font-bold text-sm block leading-tight";
        subInsp2.innerText = "Cabine de visão final pronta";
        beamInsp2.classList.add('hidden');
      }} else {{
        cardInsp2.className = "p-2 rounded-xl bg-slate-900/60 border border-slate-700 flex items-center justify-between transition-all shadow-sm";
        stInsp2.innerText = "OCUPADO";
        stInsp2.className = "text-slate-300 font-bold text-sm block leading-tight";
        subInsp2.innerText = "Transferência / Inspeção em curso";
        beamInsp2.classList.add('hidden');
      }}

      // Atualiza visual das Transicoes
      const allT = {all_transitions};
      for (const tId of allT) {{
        const el = document.getElementById(`tr_${{tId}}`);
        if (el) {{
          if (isEn(tId)) {{
            el.classList.add('enabled');
            el.classList.remove('disabled');
          }} else {{
            el.classList.remove('enabled');
            el.classList.add('disabled');
          }}
        }}
      }}

      // Contadores
      document.getElementById('lblP0').innerText = M.P0;
      document.getElementById('cntNOK1').innerText = countNOK1;
      document.getElementById('cntOK1').innerText = countOK1;
      document.getElementById('cntNOK2').innerText = countNOK2;
      document.getElementById('cntOK2').innerText = countOK2;
      document.getElementById('lblP1').innerText = `P1: ${{M.P1}}`;
      document.getElementById('lblP2').innerText = `P2: ${{M.P2}}`;

      const vText = Object.keys(M).map(k => `${{k}}:${{M[k]}}`).join(' ');
      document.getElementById('vectorConsole').innerText = `M(t) = [ ${{vText}} ]`;
    }}

    // Botao Avancar Passo
    document.getElementById('btnStep').onclick = () => {{
      const allT = {all_transitions};
      const enabledList = allT.filter(t => t !== 'T_In' && isEn(t));

      if (enabledList.length === 0 && isEn('T_In')) {{
        enabledList.push('T_In');
      }}

      if (enabledList.length === 0) {{
        addLog("Nenhuma transição habilitada. Clique em '📥 Sensor Peça (T_In ➔ P0)' ou Reset M₀.");
        return;
      }}

      let chosen;
      // Prioridade Estação 1 se estiver para decidir (T7 94% / T5 6%)
      if (enabledList.includes('T7') && enabledList.includes('T5')) {{
        chosen = Math.random() < 0.94 ? 'T7' : 'T5';
      }} else if (enabledList.includes('T12') && enabledList.includes('T14')) {{
        chosen = Math.random() < 0.97 ? 'T12' : 'T14';
      }} else {{
        chosen = enabledList[0];
      }}

      fire(chosen);
    }};

    // Auto Execution
    const btnAuto = document.getElementById('btnAuto');
    btnAuto.onclick = () => {{
      if (autoInterval) {{
        clearInterval(autoInterval);
        autoInterval = null;
        document.getElementById('autoIcon').innerText = '▶';
        document.getElementById('autoText').innerText = 'Auto-Execução';
        btnAuto.className = "px-3.5 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs shadow-md transition flex items-center gap-1.5";
      }} else {{
        document.getElementById('autoIcon').innerText = '⏸';
        document.getElementById('autoText').innerText = 'Pausar';
        btnAuto.className = "px-3.5 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-white font-semibold text-xs shadow-md transition flex items-center gap-1.5";
        autoInterval = setInterval(() => {{
          document.getElementById('btnStep').click();
        }}, autoDelay);
      }}
    }};

    document.getElementById('spdSlow').onclick = () => {{
      autoDelay = 2000;
      updateSpeedButtons('spdSlow');
      restartAuto();
    }};
    document.getElementById('spdNorm').onclick = () => {{
      autoDelay = 1000;
      updateSpeedButtons('spdNorm');
      restartAuto();
    }};
    document.getElementById('spdFast').onclick = () => {{
      autoDelay = 450;
      updateSpeedButtons('spdFast');
      restartAuto();
    }};

    function updateSpeedButtons(activeId) {{
      ['spdSlow', 'spdNorm', 'spdFast'].forEach(id => {{
        const btn = document.getElementById(id);
        if (id === activeId) {{
          btn.className = "px-2 py-1 rounded bg-blue-600 text-white font-bold text-[11px]";
        }} else {{
          btn.className = "px-2 py-1 rounded hover:bg-slate-700 text-slate-300 text-[11px]";
        }}
      }});
    }}

    function restartAuto() {{
      if (autoInterval) {{
        clearInterval(autoInterval);
        autoInterval = setInterval(() => {{
          document.getElementById('btnStep').click();
        }}, autoDelay);
      }}
    }}

    document.getElementById('btnFeedPiece').onclick = () => {{
      if (isEn('T_In')) {{
        fire('T_In');
      }} else {{
        addLog("Sensor T_In inibido: Bancada de entrada já contém uma peça aguardando (P0 = 1).");
      }}
    }};

    document.getElementById('btnReset').onclick = () => {{
      if (autoInterval) document.getElementById('btnAuto').click();
      M = {{ {m_dict_entries} }};
      addLog("Sistema reinicializado para M₀ (P0=0, aguardando sensor T_In).");
      document.getElementById('lblAction').innerText = "Sistema reinicializado. M₀ carregado (P0=0). Dispare T_In (Sensor de Peça) para iniciar.";
      update();
    }};

    update();
    addLog("Simulador da Célula IFSC inicializado com sucesso. Modelo Espelho 1:1 Ladder Ativo ({len(all_places)} Lugares, {len(all_transitions)} Transições).");
"""

# Montagem final do arquivo HTML
base_dir = os.path.dirname(os.path.abspath(__file__))
backup_html = os.path.join(base_dir, "backup_antiga_etapa1", "Visualizador_Simulador_Celula.html")
target_html = os.path.join(base_dir, "Visualizador_Simulador_Celula.html")

with open(backup_html, "r", encoding="utf-8") as f:
    orig_html = f.read()

# Substituir SVG
svg_start = orig_html.find('<svg id="svgPetri"')
svg_end = orig_html.find('</svg>') + 6
header_part = orig_html[:svg_start]
tail_part = orig_html[svg_end:]

# Substituir Script
script_start = tail_part.find('<script>') + 8
script_end = tail_part.find('</script>')

full_html = header_part + svg_full + tail_part[:script_start] + js_logic + tail_part[script_end:]

with open(target_html, "w", encoding="utf-8") as f:
    f.write(full_html)

print("HTML Visualizador_Simulador_Celula.html gerado com sucesso!")
