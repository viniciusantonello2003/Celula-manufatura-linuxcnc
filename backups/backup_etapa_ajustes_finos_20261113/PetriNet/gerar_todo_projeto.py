import os

# Gerador da aplicação completa e sincronização automática
from gerar_expansao_completa import (
    main_nodes, ok1_nodes, nok1_nodes, ok2_nodes, nok2_nodes, coords, view_width
)

all_places = [
    # Máquinas e recursos
    'P3', 'P7', 'P12', 'P16', 'P1', 'P2',
    # Main
    'P0', 'P4_1', 'P4_2', 'P4_3', 'P5', 'P6', 'P8_1', 'P8_2', 'P8_3', 'P9',
    # NOK 1
    'P10_1', 'P10_2', 'P10_3', 'P11',
    # OK 1 (Fresa)
    'P13_1', 'P13_2', 'P13_3', 'P14', 'P15', 'P17_1', 'P17_2', 'P17_3', 'P18',
    # OK 2 (Palete)
    'P19_1', 'P19_2', 'P19_3', 'P20',
    # NOK 2 (Sucata 2)
    'P21_1', 'P21_2', 'P21_3', 'P22'
]

all_transitions = [
    'T_In',
    'T0', 'T0_1', 'T0_2', 'T1', 'T2', 'T3', 'T3_1', 'T3_2', 'T4',
    'T5', 'T5_1', 'T5_2', 'T6',
    'T7', 'T7_1', 'T7_2', 'T8', 'T9', 'T10', 'T10_1', 'T10_2', 'T11',
    'T12', 'T12_1', 'T12_2', 'T13',
    'T14', 'T14_1', 'T14_2', 'T15'
]

print(f"Total de Lugares: {len(all_places)}")
print(f"Total de Transições: {len(all_transitions)}")
