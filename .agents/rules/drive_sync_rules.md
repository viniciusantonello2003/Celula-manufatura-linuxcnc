# Regra de Sincronização Contínua de Novos Arquivos com o Google Drive

## Diretriz Obrigatória:
Toda vez que o assistente **gerar, criar ou modificar um arquivo na pasta local do projeto** (`c:\Users\compu\Documents\Vinicius\SSH_linuxCNC`):
1. **Espelhar Imediatamente no Google Drive**:
   - Copiar o arquivo recém-criado/alterado diretamente para o caminho equivalente dentro da pasta Antigravity no Google Drive:
     `G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\`
   - Se o arquivo estiver dentro de uma subpasta (ex: `Denford_Mirac_PC\PetriNet\`), a mesma subpasta deve ser criada/mantida no Google Drive.
2. **Manter Organização Contínua**:
   - Isso garante que a pasta no Google Drive esteja sempre perfeitamente atualizada em tempo real, sem depender apenas do comando final de encerramento.
3. **Exceções**:
   - Não sincronizar a pasta interna `.git/` nem ambientes virtuais `venv*`.
