import paramiko

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('172.16.145.201', username='cnc', password='cncpc', timeout=5)

# 1. Matar processos antigos
ssh.exec_command('pkill -9 -f bridge_modbus_linuxcnc')
print('Processos antigos encerrados.')

# 2. Ler arquivo atual do servidor
sftp = ssh.open_sftp()
with sftp.open('/home/cnc/bridge_modbus_linuxcnc.py', 'r') as f:
    code = f.read().decode('utf-8')

# Substituir o bloco pulse_worker por um com lock non-blocking
target_str = 'log("[COMANDO W5] Iniciar pulso: %s (Valor=%d, Duracao=%.1fs)" % (desc, cmd_val, duration))\n\n        def pulse_worker():\n            with self.pulse_lock:'
replacement_str = '''# Protecao anti-congestionamento: descarta repeticoes enquanto um pulso estiver ativo
        if not self.pulse_lock.acquire(False):
            return

        log("[COMANDO W5] Iniciar pulso: %s (Valor=%d, Duracao=%.1fs)" % (desc, cmd_val, duration))

        def pulse_worker():
            try:'''

if target_str in code:
    code = code.replace(target_str, replacement_str)
    # Substitui o fim do bloco
    old_end = 'log("[COMANDO W5] Pulso concluido para: %s (offset restaurado para 0)" % desc)'
    new_end = 'log("[COMANDO W5] Pulso concluido para: %s (offset restaurado para 0)" % desc)\n            finally:\n                self.pulse_lock.release()'
    code = code.replace(old_end, new_end)
    with sftp.open('/home/cnc/bridge_modbus_linuxcnc.py', 'w') as f:
        f.write(code.encode('utf-8'))
    print('Script bridge_modbus_linuxcnc.py corrigido com acquire(False)!')
else:
    print('Aviso: Bloco alvo nao encontrado literalmente, verificando trecho...')

sftp.close()

# 3. Limpa o log e inicia o novo daemon
ssh.exec_command('> /home/cnc/bridge.log')
ssh.exec_command('nohup python2 /home/cnc/bridge_modbus_linuxcnc.py > /home/cnc/bridge.log 2>&1 &')
print('Novo daemon iniciado.')

ssh.close()
