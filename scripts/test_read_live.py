from pyModbusTCP.client import ModbusClient

c = ModbusClient(host="172.16.144.187", port=1502, auto_open=True)
regs = c.read_holding_registers(0, 10)
coils = c.read_coils(0, 20)
c.close()

print("HOLDING REGISTERS 0..9:", regs)
print("COILS 0..19:", coils)
