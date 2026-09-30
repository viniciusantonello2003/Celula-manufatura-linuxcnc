# -*- coding: utf-8 -*-
"""
Simulação de Monte Carlo Completa — Célula de Manufatura IFSC
Analisa:
1. Produção Nominal (1000 replicações, 100 peças OK).
2. Stress Test de Concorrência e Conflito de Recursos (Robô P1).
3. Avaliação de Políticas de Prioridade do Robô (Downstream vs Upstream vs FIFO vs Aleatório).
4. Detecção de Deadlocks, Starvation, Violação de 1-Safe e Bloqueios por Backpressure.
5. Impacto de Taxas de Refugo Elevadas e Variações Extremas.
"""
import random
import math
import statistics
import json
import os

random.seed(42)

def run_single_simulation(policy="downstream_first", scrap_torno=0.06, scrap_fresa=0.03, target_ok=100, t_torno_mean=180.0, t_fresa_mean=55.0):
    # Initial Marking
    M = {
        'P0': 1, 'P1': 1, 'P2': 0,
        'P3': 1, 'P4': 0, 'P5': 0, 'P6': 0,
        'P7': 1, 'P8': 0, 'P9': 0, 'P10': 0, 'P11': 0,
        'P12': 1, 'P13': 0, 'P14': 0, 'P15': 0,
        'P16': 1, 'P17': 0, 'P18': 0, 'P19': 0, 'P20': 0, 'P21': 0, 'P22': 0
    }
    
    # Inspection results bound to piece currently in inspection
    insp1_verdict = None # 'OK' or 'NOK'
    insp2_verdict = None # 'OK' or 'NOK'
    
    current_time = 0.0
    
    # Event list: [(time, event_type, data)]
    # Types: 'T1_READY', 'T2_READY', 'T4_READY', 'INSP1_READY', 'T6_READY', 'T8_READY', 'T9_READY', 'T11_READY', 'INSP2_READY', 'T13_READY', 'T15_READY'
    events = []
    
    # Telemetry tracking
    busy_torno = 0.0
    busy_fresa = 0.0
    busy_robot = 0.0
    blocked_torno_waiting_insp1 = 0.0 # Time P6=1 waiting for P7=1
    blocked_insp1_waiting_fresa = 0.0 # Time P9=OK waiting for P12=1
    
    time_p5_start = None
    time_p14_start = None
    time_robot_busy_start = None
    time_p6_start = None
    time_p9_ok_start = None
    
    pieces_ok = 0
    pieces_nok_torno = 0
    pieces_nok_fresa = 0
    total_tarugos_fed = 0
    
    # Maximum steps safety limit to catch infinite loops or deadlocks
    step_count = 0
    max_steps = 100000
    deadlock_detected = False
    safe_violated = False

    def schedule(dt, ev_type):
        nonlocal events
        events.append((current_time + dt, ev_type))
        events.sort(key=lambda x: x[0])

    def sample_normal(mean, std):
        val = random.gauss(mean, std)
        return max(val, mean * 0.5)

    while pieces_ok < target_ok and step_count < max_steps:
        step_count += 1
        
        # 1-Safe verification
        for p, count in M.items():
            if p not in ['P11', 'P20', 'P22']: # counters
                if count > 1:
                    safe_violated = True
        if M['P1'] + M['P2'] != 1:
            safe_violated = True
            
        # Check transition enabling candidates that require robot (P1=1) or immediate conditions
        # Note: Immediate firings when resources are ready
        # If robot is free (M['P1'] == 1):
        candidates = []
        
        if M['P1'] == 1:
            # T0: Feed Torno (P0=1, P3=1, P1=1)
            if M['P0'] >= 1 and M['P3'] >= 1:
                candidates.append(('T0', 1)) # default priority weight
            # T3: Unload Torno to Insp 1 (P6=1, P7=1, P1=1)
            if M['P6'] >= 1 and M['P7'] >= 1:
                candidates.append(('T3', 3))
            # Insp 1 decision execution:
            if M['P9'] >= 1:
                if insp1_verdict == 'NOK':
                    candidates.append(('T5', 4)) # T5: Discard Scrap 1
                elif insp1_verdict == 'OK' and M['P12'] >= 1:
                    candidates.append(('T7', 4)) # T7: Load Fresa (requires P12=1)
            # T10: Unload Fresa to Insp 2 (P15=1, P16=1, P1=1)
            if M['P15'] >= 1 and M['P16'] >= 1:
                candidates.append(('T10', 5))
            # Insp 2 decision execution:
            if M['P18'] >= 1:
                if insp2_verdict == 'OK':
                    candidates.append(('T12', 6)) # T12: Palletize OK
                elif insp2_verdict == 'NOK':
                    candidates.append(('T14', 6)) # T14: Discard Scrap 2

        # Fire candidate according to policy
        if candidates:
            if policy == "downstream_first":
                # Higher number = more downstream
                candidates.sort(key=lambda c: c[1], reverse=True)
                chosen_t = candidates[0][0]
            elif policy == "upstream_first":
                # Lower number = more upstream
                candidates.sort(key=lambda c: c[1])
                chosen_t = candidates[0][0]
            elif policy == "random":
                chosen_t = random.choice(candidates)[0]
            else: # FIFO / default
                chosen_t = candidates[0][0]
                
            # Fire chosen transition
            if chosen_t == 'T0':
                M['P0'] = 0; M['P3'] = 0; M['P1'] = 0
                M['P4'] = 1; M['P2'] = 1
                total_tarugos_fed += 1
                time_robot_busy_start = current_time
                dt = sample_normal(6.5, 0.5)
                schedule(dt, 'T1_FINISH_LOAD_TORNO')
                continue
                
            elif chosen_t == 'T3':
                M['P6'] = 0; M['P7'] = 0; M['P1'] = 0
                M['P3'] = 1; M['P2'] = 1; M['P8'] = 1 # Torno P3 liberated!
                if time_p6_start is not None:
                    blocked_torno_waiting_insp1 += (current_time - time_p6_start)
                    time_p6_start = None
                time_robot_busy_start = current_time
                dt = sample_normal(5.5, 0.4)
                schedule(dt, 'T4_FINISH_PLACE_INSP1')
                continue
                
            elif chosen_t == 'T5':
                M['P9'] = 0; M['P1'] = 0
                M['P10'] = 1; M['P2'] = 1
                time_robot_busy_start = current_time
                dt = sample_normal(4.0, 0.3)
                schedule(dt, 'T6_FINISH_SCRAP1')
                continue
                
            elif chosen_t == 'T7':
                M['P9'] = 0; M['P1'] = 0; M['P12'] = 0
                M['P13'] = 1; M['P2'] = 1; M['P7'] = 1 # Insp 1 P7 liberated!
                if time_p9_ok_start is not None:
                    blocked_insp1_waiting_fresa += (current_time - time_p9_ok_start)
                    time_p9_ok_start = None
                time_robot_busy_start = current_time
                dt = sample_normal(6.0, 0.5)
                schedule(dt, 'T8_FINISH_LOAD_FRESA')
                continue
                
            elif chosen_t == 'T10':
                M['P15'] = 0; M['P16'] = 0; M['P1'] = 0
                M['P12'] = 1; M['P2'] = 1; M['P17'] = 1 # Fresa P12 liberated!
                time_robot_busy_start = current_time
                dt = sample_normal(5.5, 0.4)
                schedule(dt, 'T11_FINISH_PLACE_INSP2')
                continue
                
            elif chosen_t == 'T12':
                M['P18'] = 0; M['P1'] = 0
                M['P19'] = 1; M['P2'] = 1
                time_robot_busy_start = current_time
                dt = sample_normal(5.0, 0.4)
                schedule(dt, 'T13_FINISH_PALLET')
                continue
                
            elif chosen_t == 'T14':
                M['P18'] = 0; M['P1'] = 0
                M['P21'] = 1; M['P2'] = 1
                time_robot_busy_start = current_time
                dt = sample_normal(4.0, 0.3)
                schedule(dt, 'T15_FINISH_SCRAP2')
                continue

        # If no immediate transitions can fire, advance time to next event
        if not events:
            # Deadlock check: No events scheduled and no transition enabled
            if pieces_ok < target_ok:
                deadlock_detected = True
            break
            
        # Advance time to next event
        next_event_time, ev_type = events.pop(0)
        dt_adv = next_event_time - current_time
        current_time = next_event_time
        
        # Telemetry updates
        if M['P5'] == 1:
            busy_torno += dt_adv
        if M['P14'] == 1:
            busy_fresa += dt_adv
        if M['P2'] == 1:
            busy_robot += dt_adv
            
        # Process event
        if ev_type == 'T1_FINISH_LOAD_TORNO':
            M['P4'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P5'] = 1 # Torno starts machining
            # P0 auto-reloads (continuous feeding)
            M['P0'] = 1
            dt = sample_normal(t_torno_mean, 6.0)
            schedule(dt, 'T2_FINISH_MACHINING_TORNO')
            
        elif ev_type == 'T2_FINISH_MACHINING_TORNO':
            M['P5'] = 0; M['P6'] = 1 # Torno machining complete
            time_p6_start = current_time
            
        elif ev_type == 'T4_FINISH_PLACE_INSP1':
            M['P8'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P9'] = 1 # OpenCV Insp 1 starts
            dt = sample_normal(2.5, 0.3)
            schedule(dt, 'INSP1_DECISION_READY')
            
        elif ev_type == 'INSP1_DECISION_READY':
            # Decide verdict based on scrap rate
            if random.random() < scrap_torno:
                insp1_verdict = 'NOK'
            else:
                insp1_verdict = 'OK'
                time_p9_ok_start = current_time
                
        elif ev_type == 'T6_FINISH_SCRAP1':
            M['P10'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P7'] = 1; M['P11'] += 1 # Insp 1 freed, scrap counted
            pieces_nok_torno += 1
            insp1_verdict = None
            
        elif ev_type == 'T8_FINISH_LOAD_FRESA':
            M['P13'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P14'] = 1 # Fresa starts machining
            insp1_verdict = None
            dt = sample_normal(t_fresa_mean, 3.0)
            schedule(dt, 'T9_FINISH_MACHINING_FRESA')
            
        elif ev_type == 'T9_FINISH_MACHINING_FRESA':
            M['P14'] = 0; M['P15'] = 1 # Fresa machining complete
            
        elif ev_type == 'T11_FINISH_PLACE_INSP2':
            M['P17'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P18'] = 1 # OpenCV Insp 2 starts
            dt = sample_normal(3.0, 0.4)
            schedule(dt, 'INSP2_DECISION_READY')
            
        elif ev_type == 'INSP2_DECISION_READY':
            if random.random() < scrap_fresa:
                insp2_verdict = 'NOK'
            else:
                insp2_verdict = 'OK'
                
        elif ev_type == 'T13_FINISH_PALLET':
            M['P19'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P16'] = 1; M['P20'] += 1 # Insp 2 freed, piece OK counted!
            pieces_ok += 1
            insp2_verdict = None
            
        elif ev_type == 'T15_FINISH_SCRAP2':
            M['P21'] = 0; M['P2'] = 0
            M['P1'] = 1; M['P16'] = 1; M['P22'] += 1 # Insp 2 freed, scrap counted
            pieces_nok_fresa += 1
            insp2_verdict = None

    makespan = current_time
    throughput_ph = (pieces_ok / makespan) * 3600.0 if makespan > 0 else 0
    util_torno = (busy_torno / makespan) * 100.0 if makespan > 0 else 0
    util_fresa = (busy_fresa / makespan) * 100.0 if makespan > 0 else 0
    util_robot = (busy_robot / makespan) * 100.0 if makespan > 0 else 0
    
    return {
        'makespan': makespan,
        'throughput_ph': throughput_ph,
        'util_torno': util_torno,
        'util_fresa': util_fresa,
        'util_robot': util_robot,
        'deadlock': deadlock_detected,
        'safe_violated': safe_violated,
        'tarugos_fed': total_tarugos_fed,
        'nok_torno': pieces_nok_torno,
        'nok_fresa': pieces_nok_fresa,
        'blocked_torno_time': blocked_torno_waiting_insp1,
        'blocked_insp1_time': blocked_insp1_waiting_fresa
    }

print("=== INICIANDO SIMULAÇÃO DE MONTE CARLO (1000 REPLICAÇÕES) ===")

# 1. Nominal Run: 1000 replications (Downstream-first policy)
nominal_results = []
for i in range(1000):
    res = run_single_simulation(policy="downstream_first")
    nominal_results.append(res)

makespans = [r['makespan'] for r in nominal_results]
tputs = [r['throughput_ph'] for r in nominal_results]
u_tornos = [r['util_torno'] for r in nominal_results]
u_fresas = [r['util_fresa'] for r in nominal_results]
u_robots = [r['util_robot'] for r in nominal_results]
tarugos = [r['tarugos_fed'] for r in nominal_results]
nok_t = [r['nok_torno'] for r in nominal_results]
nok_f = [r['nok_fresa'] for r in nominal_results]
blocked_t = [r['blocked_torno_time'] for r in nominal_results]
blocked_i1 = [r['blocked_insp1_time'] for r in nominal_results]

# 2. Stress Test de Políticas de Prioridade do Robô (100 rodadas cada)
policies = ["downstream_first", "upstream_first", "random"]
policy_comparison = {}

for pol in policies:
    pol_res = [run_single_simulation(policy=pol) for _ in range(200)]
    policy_comparison[pol] = {
        'makespan_mean': statistics.mean([r['makespan'] for r in pol_res]),
        'deadlocks': sum(1 for r in pol_res if r['deadlock']),
        'safe_violations': sum(1 for r in pol_res if r['safe_violated']),
        'blocked_torno_mean': statistics.mean([r['blocked_torno_time'] for r in pol_res]),
        'blocked_insp1_mean': statistics.mean([r['blocked_insp1_time'] for r in pol_res]),
        'u_torno': statistics.mean([r['util_torno'] for r in pol_res]),
        'u_robot': statistics.mean([r['util_robot'] for r in pol_res])
    }

# 3. Stress Test de Refugo Elevado (Scrap Torno 25%, Scrap Fresa 15%)
high_scrap_res = [run_single_simulation(scrap_torno=0.25, scrap_fresa=0.15) for _ in range(200)]

# 4. Stress Test: Tempo de Torno Próximo ao da Fresa (Sem gargalo bem definido: Torno 60s, Fresa 55s)
balanced_res = [run_single_simulation(t_torno_mean=60.0, t_fresa_mean=55.0) for _ in range(200)]

summary = {
    'nominal': {
        'makespan_mean': statistics.mean(makespans),
        'makespan_std': statistics.stdev(makespans),
        'makespan_ci95': (statistics.mean(makespans) - 1.96 * statistics.stdev(makespans)/math.sqrt(1000),
                          statistics.mean(makespans) + 1.96 * statistics.stdev(makespans)/math.sqrt(1000)),
        'tput_mean': statistics.mean(tputs),
        'tput_std': statistics.stdev(tputs),
        'util_torno_mean': statistics.mean(u_tornos),
        'util_fresa_mean': statistics.mean(u_fresas),
        'util_robot_mean': statistics.mean(u_robots),
        'tarugos_mean': statistics.mean(tarugos),
        'nok_torno_mean': statistics.mean(nok_t),
        'nok_fresa_mean': statistics.mean(nok_f),
        'yield_real': (100.0 / statistics.mean(tarugos)) * 100.0,
        'blocked_torno_mean': statistics.mean(blocked_t),
        'blocked_insp1_mean': statistics.mean(blocked_i1),
        'deadlocks_found': sum(1 for r in nominal_results if r['deadlock']),
        'safe_violations': sum(1 for r in nominal_results if r['safe_violated'])
    },
    'policy_comparison': policy_comparison,
    'high_scrap': {
        'makespan_mean': statistics.mean([r['makespan'] for r in high_scrap_res]),
        'tarugos_mean': statistics.mean([r['tarugos_fed'] for r in high_scrap_res]),
        'nok_torno_mean': statistics.mean([r['nok_torno'] for r in high_scrap_res]),
        'nok_fresa_mean': statistics.mean([r['nok_fresa'] for r in high_scrap_res]),
        'deadlocks': sum(1 for r in high_scrap_res if r['deadlock'])
    },
    'balanced_line': {
        'makespan_mean': statistics.mean([r['makespan'] for r in balanced_res]),
        'util_torno': statistics.mean([r['util_torno'] for r in balanced_res]),
        'util_fresa': statistics.mean([r['util_fresa'] for r in balanced_res]),
        'blocked_torno_mean': statistics.mean([r['blocked_torno_time'] for r in balanced_res]),
        'blocked_insp1_mean': statistics.mean([r['blocked_insp1_time'] for r in balanced_res])
    }
}

print(json.dumps(summary, indent=2))
