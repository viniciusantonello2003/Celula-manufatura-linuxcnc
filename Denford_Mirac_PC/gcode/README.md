# Códigos G (Programas de Usinagem CNC)

Esta pasta é o repositório organizado de programas em Código G (`.ngc`, `.nc`, `.tap`) para a máquina torno **Denford Mirac PC** com **LinuxCNC**.

## Diretrizes de Uso:
1. **Nomenclatura**: Utilize nomes descritivos com extensão `.ngc` (exemplo: `peca_pino_eixo.ngc`, `teste_usinagem_vazio.ngc`).
2. **Segurança**:
   - Sempre defina o plano de trabalho (`G18` para torno - eixos X e Z).
   - Use velocidades de aproximação seguras e planos de recuo antes de trocas de ferramentas.
3. **Isolamento de Arquivos Críticos**:
   - Manter todos os códigos G dentro desta pasta evita poluir o diretório raiz da máquina (`Denford_Mirac_PC/`), onde ficam exclusivamente os arquivos críticos do sistema LinuxCNC (`.ini`, `.hal`, `.var`, `.tbl`).
