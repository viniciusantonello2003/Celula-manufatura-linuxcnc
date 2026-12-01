import struct

with open(r'C:\TIA Projects\PI 9\System\PEData.plf', 'rb') as f:
    data = f.read()

# Vamos procurar pelos padrões de IP: 172, 16, 145, 151
ip_bytes = bytes([172, 16, 145, 151])
pos = 0
print("Ocorrências de IP 172.16.145.151:")
while True:
    pos = data.find(ip_bytes, pos)
    if pos == -1:
        break
    print(f" - Offset {pos}: bytes vizinhos: {data[pos-10:pos+30]}")
    pos += 4

# Vamos procurar por 502 (0x01F6 em little-endian: \xf6\x01 ou big-endian: \x01\xf6)
pos = 0
print("\nOcorrências de porta 502 (0x01F6):")
target = b'\xf6\x01'
count = 0
while count < 10:
    pos = data.find(target, pos)
    if pos == -1:
        break
    # Verifica se está próximo das redes (offset 350000 a 400000)
    if 350000 <= pos <= 400000:
        print(f" - Offset {pos}: {data[pos-8:pos+16]}")
    pos += 2
    count += 1

# Procurar por 40001 (0x9C41 -> little endian: \x41\x9c)
pos = 0
print("\nOcorrências de 40001 (0x9C41):")
target = b'\x41\x9c'
while True:
    pos = data.find(target, pos)
    if pos == -1:
        break
    if 350000 <= pos <= 400000:
        print(f" - Offset {pos}: {data[pos-8:pos+16]}")
    pos += 2
