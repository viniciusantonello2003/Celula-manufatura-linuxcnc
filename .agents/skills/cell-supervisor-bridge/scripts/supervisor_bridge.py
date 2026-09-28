"""
supervisor_bridge.py
Estrutura de supervisão que integra uma Rede de Petri com ações do LinuxCNC.
Demonstra o ciclo de leitura de sensores -> cálculo de transições habilitadas -> disparo e comando de máquina.
"""

import time

class PetriNetSupervisor:
    def __init__(self, places, transitions, initial_marking):
        self.places = places
        self.transitions = transitions
        self.marking = initial_marking.copy()
        self.action_handlers = {}

    def register_action(self, transition_name, callback):
        self.action_handlers[transition_name] = callback

    def is_enabled(self, t_name):
        trans = self.transitions[t_name]
        for p, weight in trans['inputs'].items():
            if self.marking.get(p, 0) < weight:
                return False
        return True

    def fire(self, t_name):
        if not self.is_enabled(t_name):
            print(f"[BLOQUEADO] Transição {t_name} não está habilitada!")
            return False

        trans = self.transitions[t_name]
        print(f"\n[DISPARO] Transição {t_name} disparando...")

        # Executa a ação física correspondente se houver handler
        if t_name in self.action_handlers:
            success = self.action_handlers[t_name]()
            if not success:
                print(f"[FALHA NA AÇÃO] Ação física associada a {t_name} falhou!")
                return False

        # Atualiza a marcação
        for p, weight in trans['inputs'].items():
            self.marking[p] -= weight
        for p, weight in trans['outputs'].items():
            self.marking[p] = self.marking.get(p, 0) + weight

        print(f"[NOVO ESTADO] Marcação atual: {self.marking}")
        return True

    def get_enabled_transitions(self):
        return [t for t in self.transitions if self.is_enabled(t)]

# Exemplo de uso para célula com torno Denford Mirac
if __name__ == "__main__":
    places = ["P_BufferEntrada", "P_TornoLivre", "P_Usinando", "P_BufferSaida"]
    transitions = {
        "T_Carregar": {
            "inputs": {"P_BufferEntrada": 1, "P_TornoLivre": 1},
            "outputs": {"P_Usinando": 1}
        },
        "T_FimUsinagem": {
            "inputs": {"P_Usinando": 1},
            "outputs": {"P_TornoLivre": 1, "P_BufferSaida": 1}
        }
    }
    initial_marking = {"P_BufferEntrada": 2, "P_TornoLivre": 1, "P_Usinando": 0, "P_BufferSaida": 0}

    supervisor = PetriNetSupervisor(places, transitions, initial_marking)

    # Ações associadas ao hardware real
    supervisor.register_action("T_Carregar", lambda: print(">>> [HARDWARE] Acionando alimentador de peças e fechando placa do torno"))
    supervisor.register_action("T_FimUsinagem", lambda: print(">>> [HARDWARE] Enviando ciclo G-code para o LinuxCNC e aguardando M02"))

    print(f"Estado Inicial: {supervisor.marking}")
    # Simula ciclo de 1 peça
    supervisor.fire("T_Carregar")
    supervisor.fire("T_FimUsinagem")
