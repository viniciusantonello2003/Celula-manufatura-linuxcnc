from pymodbus.server.sync import StartTcpServer
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
import threading

regs = [0]*100

store = ModbusSlaveContext(
    hr=ModbusSequentialDataBlock(0, regs),
    zero_mode=True
)

context = ModbusServerContext(slaves=store, single=True)

def console():
    global regs
    while True:
        try:
            cmd = input("Digite: indice valor (ex: 12 1): ")
            i, v = map(int, cmd.split())
            regs[i] = v
            store.setValues(3, i, [v])
            print(f"MW{i} = {v}")
        except:
            print("Erro no comando")

threading.Thread(target=console, daemon=True).start()

print("CLP Modbus TCP simulado rodando na porta 5020")
StartTcpServer(context, address=("127.0.0.1", 5020))
