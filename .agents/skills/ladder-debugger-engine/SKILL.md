---
name: ladder-debugger-engine
description: Linter estático e depurador formal de código Ladder (.rungs) integrado com a Rede de Petri 1-Safe da célula IFSC. Valida coerência de tags, integridade do método do selo (auto-retenção), ausência de bobinas duplicadas e espelhamento 1:1 de estados.
---

# 🛠️ Skill: Ladder Debugger Engine (Célula IFSC & studio.rungs)

Esta skill fornece depuração rápida, análise estática e verificação formal do arquivo de lógica Ladder [`documentacao/Ladder/PI4_teste.rungs`](../../documentacao/Ladder/PI4_teste.rungs).

## 🎯 Quando Utilizar
- Sempre que novas rotinas, degraus (rungs) ou intertravamentos forem criados no `studio.rungs.dev`.
- Para validar se as variáveis e condições de transição correspondem exatamente à Rede de Petri.
- Para prevenir conflitos de varredura (Scan Race) e quebra de auto-retenção (Selo).

## 🚀 Como Executar
No terminal ou via script:
```powershell
python verificador_ladder_petri.py
```
Ou dê um duplo clique no atalho:
```cmd
verificar_ladder.bat
```

## 📋 Regras de Verificação
1. **Consistência de Tags:** Nenhuma tag pode ser chamada em `XIC`, `XIO` ou `OTE` sem estar declarada em `parameters` ou `localTags`.
2. **Método do Selo (Auto-Retenção):** Cada estado `M_n` deve possuir `[XIC(gatilho), XIC(M_n)]` com desenergização estrita por `XIO(M_{n+1})`.
3. **Bobinas Exclusivas:** Nenhuma bobina `OTE` de saída física pode ser comandada em rungs concorrentes sem intertravamento.
4. **Espelhamento Petri:** As memórias $M$ e saídas $P$ devem coincidir com os lugares ativos da célula.
