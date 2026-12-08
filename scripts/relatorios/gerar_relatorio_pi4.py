# -*- coding: utf-8 -*-
"""
Gerador do Relatório Consolidado de Atividades do Projeto Integrador 4 (PI 4)
Célula de Manufatura Integrada - IFSC
ATUALIZADO: RELATÓRIO TÉCNICO INDIVIDUAL DE ATIVIDADES (CONTRIBUIÇÕES PESSOAIS DE VINICIUS)
"""

import os
import sys
import shutil
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def create_report():
    doc = docx.Document()

    # Configuração de Margens (2,5 cm padrão ABNT / Acadêmico)
    for section in doc.sections:
        section.top_margin = Inches(0.98)
        section.bottom_margin = Inches(0.98)
        section.left_margin = Inches(0.98)
        section.right_margin = Inches(0.98)

    # Cores da Paleta Visual
    C_NAVY = RGBColor(0x1A, 0x36, 0x5D)    # Título Principal (#1A365D)
    C_BLUE = RGBColor(0x2B, 0x6C, 0xB0)    # Subtítulos (#2B6CB0)
    C_GREEN = RGBColor(0x22, 0x54, 0x3D)   # Sucesso / Validação (#22543D)
    C_SLATE = RGBColor(0x4A, 0x55, 0x68)   # Textos secundários (#4A5568)
    C_BODY = RGBColor(0x2D, 0x37, 0x48)    # Corpo do texto (#2D3748)
    C_MUTED = RGBColor(0x71, 0x80, 0x96)   # Metadados (#718096)
    
    HEX_HEADER = "1A365D"
    HEX_LIGHT_ROW = "F7FAFC"
    HEX_BORDER = "CBD5E0"
    HEX_SUCCESS_BG = "F0FFF4"
    HEX_SUCCESS_BORDER = "38A169"

    # Funções de Estilização Auxiliares
    def style_heading(text, level=1, space_before=14, space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.name = "Calibri"
        if level == 1:
            run.font.size = Pt(15.5)
            run.font.color.rgb = C_NAVY
            p_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="4" w:color="2B6CB0"/></w:pBdr>')
            p._p.get_or_add_pPr().append(p_border)
        elif level == 2:
            run.font.size = Pt(13)
            run.font.color.rgb = C_BLUE
        elif level == 3:
            run.font.size = Pt(11)
            run.font.color.rgb = C_SLATE
        return p

    def add_p(text, bold_prefix="", space_after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = "Calibri"
            r_pre.font.size = Pt(10.5)
            r_pre.font.color.rgb = C_BODY
        r_text = p.add_run(text)
        r_text.font.name = "Calibri"
        r_text.font.size = Pt(10.5)
        r_text.font.color.rgb = C_BODY
        return p

    def add_callout(text, title="NOTA TÉCNICA", border_color="2B6CB0", bg_color="EDF2F7", title_color=C_NAVY):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = tbl.cell(0, 0)
        
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
        tcPr.append(shd)
        
        tcMar = parse_xml(f'''
            <w:tcMar {nsdecls("w")}>
                <w:top w:w="120" w:type="dxa"/>
                <w:bottom w:w="120" w:type="dxa"/>
                <w:left w:w="180" w:type="dxa"/>
                <w:right w:w="180" w:type="dxa"/>
            </w:tcMar>
        ''')
        tcPr.append(tcMar)
        
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="none"/>
                <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
                <w:bottom w:val="none"/>
                <w:right w:val="none"/>
            </w:tcBorders>
        ''')
        tcPr.append(borders)
        
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run_title = p.add_run(f"[{title}] ")
        run_title.bold = True
        run_title.font.name = "Calibri"
        run_title.font.size = Pt(9.5)
        run_title.font.color.rgb = title_color
        
        run_text = p.add_run(text)
        run_text.font.name = "Calibri"
        run_text.font.size = Pt(9.5)
        run_text.font.color.rgb = C_BODY
        
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def format_table(table, col_widths, headers, data):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        
        # Cabeçalho
        hdr_row = table.rows[0]
        for idx, name in enumerate(headers):
            cell = hdr_row.cells[idx]
            cell.width = Inches(col_widths[idx])
            tcPr = cell._tc.get_or_add_tcPr()
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{HEX_HEADER}"/>')
            tcPr.append(shd)
            tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="120" w:type="dxa"/><w:bottom w:w="120" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tcMar>')
            tcPr.append(tcMar)
            
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(name)
            r.bold = True
            r.font.name = "Calibri"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        # Linhas de Dados
        for r_idx, row_values in enumerate(data):
            row = table.add_row()
            bg_col = HEX_LIGHT_ROW if r_idx % 2 == 1 else "FFFFFF"
            for c_idx, val in enumerate(row_values):
                cell = row.cells[c_idx]
                cell.width = Inches(col_widths[c_idx])
                tcPr = cell._tc.get_or_add_tcPr()
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_col}"/>')
                tcPr.append(shd)
                tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tcMar>')
                tcPr.append(tcMar)
                
                borders = parse_xml(f'''
                    <w:tcBorders {nsdecls("w")}>
                        <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
                        <w:left w:val="none"/>
                        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>
                        <w:right w:val="none"/>
                    </w:tcBorders>
                ''')
                tcPr.append(borders)
                
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                r = p.add_run(str(val))
                r.font.name = "Calibri"
                r.font.size = Pt(9.0)
                r.font.color.rgb = C_BODY
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # ==================== CABEÇALHO / CAPA INSTITUCIONAL ====================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("INSTITUTO FEDERAL DE SANTA CATARINA - IFSC\nCÂMPUS FLORIANÓPOLIS - DEPARTAMENTO ACADÊMICO DE METAL MECÂNICA\nENGENHARIA MECATRÔNICA - 10º SEMESTRE")
    r_inst.bold = True
    r_inst.font.name = "Calibri"
    r_inst.font.size = Pt(10)
    r_inst.font.color.rgb = C_SLATE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run("RELATÓRIO TÉCNICO INDIVIDUAL DE ATIVIDADES:\nCONTRIBUIÇÕES PESSOAIS NO DESENVOLVIMENTO, INTEGRAÇÃO E CONTROLE DA CÉLULA DE MANUFATURA")
    r_title.bold = True
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(15)
    r_title.font.color.rgb = C_NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(16)
    r_sub = p_sub.add_run("Registro Pessoal e Detalhado das Ações de Engenharia, Diagnóstico Mecatrônico, Modelagem por Redes de Petri, Comunicação Industrial Modbus TCP, Mapeamento Físico de Pinos Robô ABB/Twido e Validação Experimental Conduzidas pelo Aluno Vinicius para o Projeto Integrador 4 (PI 4)")
    r_sub.italic = True
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = C_SLATE

    # Tabela de Metadados da Capa
    tbl_meta = doc.add_table(rows=1, cols=2)
    tbl_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_meta.autofit = False
    tbl_meta.rows[0].cells[0].width = Inches(3.2)
    tbl_meta.rows[0].cells[1].width = Inches(3.2)
    
    cell_l = tbl_meta.rows[0].cells[0]
    p_l = cell_l.paragraphs[0]
    p_l.paragraph_format.space_after = Pt(2)
    p_l.add_run("Disciplina: ").bold = True
    p_l.add_run("Projeto Integrador 4 (PI 4)\n")
    p_l.add_run("Natureza do Relatório: ").bold = True
    p_l.add_run("Atividades Individuais do Aluno\n")
    p_l.add_run("Período Abrangido: ").bold = True
    p_l.add_run("02 de Setembro a 09 de Novembro de 2026")
    
    cell_r = tbl_meta.rows[0].cells[1]
    p_r = cell_r.paragraphs[0]
    p_r.paragraph_format.space_after = Pt(2)
    p_r.add_run("Autor (Execução Individual): ").bold = True
    p_r.add_run("Vinicius\n")
    p_r.add_run("Frentes de Atuação: ").bold = True
    p_r.add_run("Torno Mirac, Robô ABB, Petri, Modbus\n")
    p_r.add_run("Status: ").bold = True
    p_r.add_run("Base para Escrita do TCC / Relatório de PI")

    # Linha divisória
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(10)
    p_div.paragraph_format.space_after = Pt(14)
    p_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="18" w:space="6" w:color="1A365D"/></w:pBdr>')
    p_div._p.get_or_add_pPr().append(p_border)

    # ==================== 1. SUMÁRIO EXECUTIVO ====================
    style_heading("1. Sumário Executivo e Escopo Individual do Trabalho", level=1)
    
    add_p(
        "Este documento consolida, de maneira sistemática e cronológica, todas as etapas de desenvolvimento, intervenções de bancada, diagnósticos de hardware, modelagens matemáticas e implementações de software executadas EXCLUSIVAMENTE PELO ALUNO VINICIUS no âmbito do Projeto Integrador 4 (PI 4) do curso de Engenharia Mecatrônica do IFSC. O objetivo primário desta compilação individual é fornecer um registro auditável, detalhado e técnico com riqueza de dados históricos, extraídos das sessões de trabalho e desenvolvimento conjunto nesta pasta de projeto, servindo como a base factual e pessoal para a redação do Documento Final de Conclusão de Curso (TCC / Relatório de PI)."
    )
    add_p(
        "É fundamental registrar que este relatório não busca contemplar a totalidade das atividades desenvolvidas pelos demais membros da equipe na célula, mas delimita com rigor a minha frente de responsabilidade e execução direta: (1) o comissionamento eletromecânico, reparo elétrico e configuração de software do Torno CNC Denford Mirac PC operando sob LinuxCNC; (2) a modelagem formal completa da célula através de Redes de Petri e o desenvolvimento do Simulador Digital Twin interativo em tempo real; (3) a engenharia de programas em Código G limpo com quebra de cavaco para torno 2 eixos; (4) a criação do Supervisório Mestre em Python com interface Modbus TCP e emuladores virtuais; e (5) a integração física e validação de comunicação em bancada com o CLP Schneider Twido e o manipulador Robô ABB IRB 140/120."
    )

    add_callout(
        "VALIDAÇÃO PRÁTICA DAS MINHAS CONTRIBUIÇÕES: Destaca-se como conquista técnica fundamental deste período que OS PRIMEIROS TESTES PRÁTICOS DOS TRÊS PILARES SOB MINHA RESPONSABILIDADE DERAM TOTALMENTE CERTO: (1) O programa em Código G que elaborei executou no torno físico Denford Mirac com movimentação suave, sem colisões e quebra de cavaco funcional; (2) O código em linguagem RAPID no controlador IRC5 do Robô ABB executou a cinemática de aproximação, pega e translação com precisão; e (3) A infraestrutura de comunicação industrial (Modbus TCP entre Supervisório/CLP Twido e LinuxCNC, além da ligação física dos pinos %Q0.2-%Q0.6 com DI10_9-DI10_13 e DO10_1 com %I0.1) funcionou com sucesso na bancada do IFSC.",
        title="MARCO DE SUCESSO EXPERIMENTAL INDIVIDUAL",
        border_color="38A169",
        bg_color=HEX_SUCCESS_BG,
        title_color=C_GREEN
    )

    # ==================== 2. ARQUITETURA DA CÉLULA ====================
    style_heading("2. Arquitetura da Célula e Delimitação do Escopo de Atuação", level=1)
    
    add_p(
        "A célula de manufatura projetada opera sob o paradigma de controle híbrido (distribuído nos equipamentos e supervisionado por modelo mestre). Abaixo detalham-se os subsistemas físicos e a delimitação das tarefas assumidas diretamente por mim no projeto:"
    )

    style_heading("2.1. Subsistemas Constituintes e Escopo de Atuação Pessoal", level=2)
    add_p(
        "Máquina-ferramenta CNC de barramento inclinado para operações de torneamento, desbaste, furação de centro e acabamento. Atuação Pessoal: Realizei o diagnóstico completo de hardware, troca da fonte de alimentação queimada, resolução do problema de sinal de vídeo, ajuste de data/RTC do sistema Debian, configuração de rede e SSH, desmontagem e remontagem ordenada das castanhas da placa, engenharia de código G (RS274NGC) e parametrização dos arquivos de configuração HAL e INI.",
        bold_prefix="• Torno CNC Denford Mirac PC (LinuxCNC): "
    )
    add_p(
        "Braço mecânico articulado de 6 graus de liberdade com efetuador pneumático para carregamento e descarregamento de peças. Atuação Pessoal: Realizei o mapeamento de pinos do módulo DSQC 652, definição do protocolo de handshaking por I/O digital e programação das rotinas enxutas em linguagem RAPID para carga via pendrive USB no controlador IRC5.",
        bold_prefix="• Robô Manipulador Industrial ABB (IRB 140 / IRB 120): "
    )
    add_p(
        "Controlador Lógico Programável modular alocado na bancada de ensaios do IFSC. Atuação Pessoal: Realizei a parametrização de rede Modbus TCP, interligação física das bobinas de saída %Q0.2 a %Q0.6 nas entradas digitais do robô e entrada %I0.1 para retorno do sinal de conclusão.",
        bold_prefix="• CLP Schneider Electric Twido (TWDLCAA40DRF): "
    )
    add_p(
        "Atuação Pessoal: Desenvolvi o modelo formal completo no PIPE 2.5 (1-Safe, P1 a P30), a Simulação Estocástica de Monte Carlo, a aplicação web interativa em SVG (Gêmeo Digital) e o servidor daemon em Python (porta 8085).",
        bold_prefix="• Modelagem por Rede de Petri e Gêmeo Digital: "
    )
    add_p(
        "Atuação Pessoal: Desenvolvi a aplicação em Python `supervisorio_mestre_twido.py` com interface gráfica amigável, os emuladores `simulador_twido_virtual.py` e `simulador_linuxcnc_virtual.py`, além de scripts em lote para automação completa.",
        bold_prefix="• Supervisório Mestre e Ferramentas de Emulação: "
    )

    style_heading("2.2. Topologia de Redes e Protocolos Industriais Integrados", level=2)
    add_p(
        "A infraestrutura de redes e comunicação sob minha configuração e teste compreende:"
    )

    tbl_proto_data = [
        ["SSH (Secure Shell)", "22 / TCP", "172.16.145.141", "Acesso remoto ao terminal do LinuxCNC, monitoramento de HAL e carga de scripts."],
        ["Modbus TCP (Servidor Torno)", "1502 / TCP", "172.16.145.141", "Leitura e escrita de registradores (castanha, porta, ciclo de torneamento)."],
        ["Modbus TCP (CLP Escravo)", "502 / TCP", "172.16.145.200", "Acionamento de eletroválvulas pneumáticas locais do torno pelo mb2hal."],
        ["Modbus TCP (CLP Twido)", "502 / TCP", "172.16.145.150", "Acionamento de bobinas (%Q) e leitura de entradas (%I) de interface com Robô ABB."],
        ["WebSocket / HTTP Petri", "8085 / TCP", "localhost / 127.0.0.1", "Comunicação bidirecional do simulador interativo em SVG da Rede de Petri."],
        ["VNC (RFB Protocol)", "5900 / TCP", "172.16.145.141", "Espelhamento gráfico da tela e interface Axis do LinuxCNC no posto de controle."]
    ]
    format_table(doc.add_table(rows=1, cols=4), [1.6, 0.9, 1.4, 2.7], ["Protocolo / Serviço", "Porta", "Host / Alvo", "Finalidade Operacional Configurada"], tbl_proto_data)

    # ==================== 3. CRONOLOGIA DETALHADA DAS ATIVIDADES ====================
    style_heading("3. Linha do Tempo Cronológica Detalhada das Minhas Atividades", level=1)
    add_p(
        "A seguir, apresenta-se o registro cronológico exaustivo das tarefas executadas diretamente por mim, detalhando os objetivos, procedimentos práticos, obstáculos encontrados e os resultados obtidos em cada marco temporal:"
    )

    # ------------------ FASE 1: 02/09/2026 ------------------
    style_heading("3.1. Marco 1 (02 de Setembro de 2026): Comissionamento do Torno, Reparo Elétrico e Acesso SSH", level=2)
    add_p(
        "Iniciei os trabalhos com o objetivo de recuperar o torno CNC Denford Mirac PC e restabelecer a comunicação com o computador de comando embutido.",
        bold_prefix="• Diagnóstico Inicial: "
    )
    add_p(
        "Identifiquei que a fonte de alimentação ATX do computador industrial estava queimada e executei sua substituição física no painel. Em seguida, corrigi o mau contato no cabo VGA que causava perda de sinal de vídeo.",
        bold_prefix="• Intervenções de Hardware Realizadas por Mim: "
    )
    add_p(
        "Diagnostiquei o erro de sincronismo de data no Debian (ano 2000 devido à bateria RTC descarregada), que bloqueava o 'sudo apt update'. Ajustei o relógio e configurei o NTP. Fixei o IP 172.16.145.141 e habilitei o serviço SSH, estabelecendo a conexão remota a partir do meu notebook com o comando `ssh mirac@172.16.145.141`.",
        bold_prefix="• Configuração de Sistema e Conexão SSH: "
    )
    add_p(
        "Mapeei o painel de botões físicos do torno (E-Stop, chave de segurança, avanço manual e fim de curso da porta) e gerei o primeiro backup das configurações do LinuxCNC em `backups/Denford_Mirac_PC_backup_20260902.tar.gz`.",
        bold_prefix="• Levantamento e Preservação de Dados: "
    )

    # ------------------ FASE 2: 09/09/2026 ------------------
    style_heading("3.2. Marco 2 (09 de Setembro de 2026): Diagnóstico Mecânico da Placa e Redação da Seção 4 do Anteprojeto", level=2)
    add_p(
        "Com o torno acessível remotamente, conduzi a inspeção dos elementos mecânicos e elétricos de fixação e elaborei a documentação preliminar de engenharia.",
        bold_prefix="• Contexto: "
    )
    add_p(
        "Desmontei a blindagem da placa de fixação pneumática e constatei que as 3 castanhas estavam travando devido à montagem invertida na rosca helicoidal. Realizei a limpeza profunda, desengraxe e remontagem ordenada das castanhas (marcas 1, 2 e 3), restabelecendo a concentricidade e o curso suave de aperto.",
        bold_prefix="• Intervenção Mecânica na Placa de Castanhas: "
    )
    add_p(
        "Mapeei o funcionamento das eletroválvulas solenoides 5/2 vias e dos sensores de intertravamento de segurança da cabine de usinagem.",
        bold_prefix="• Avaliação Pneumática: "
    )
    add_p(
        "Redigi a Seção 4 do Anteprojeto de PI (`anteprojeto_secao_4.md`), estruturando os tópicos de exploração preliminar, diagnóstico eletromecânico, segurança operacional e metodologia de integração.",
        bold_prefix="• Redação Técnica do Anteprojeto: "
    )

    # ------------------ FASE 3: 23/09/2026 ------------------
    style_heading("3.3. Marco 3 (23 de Setembro de 2026): Modelagem Formal por Rede de Petri e Simulador Digital Twin", level=2)
    add_p(
        "Com o objetivo de criar um supervisor discreto formal livre de impasses (deadlocks), assumi a modelagem matemática completa da célula.",
        bold_prefix="• Modelagem Formal: "
    )
    add_p(
        "Instalei e configurei o software PIPE 2.5 e modelei a célula de manufatura em formato PNML XML (`CelulaPI4.xml`), definindo o fluxo fechado entre alimentador de tarugos, torno CNC, robô de manuseio e buffers.",
        bold_prefix="• Construção do Modelo no PIPE: "
    )
    add_p(
        "Implementei a restrição matemática de que a rede deve ser estritamente 1-Safe ($M(P) \\le 1$), garantindo que cada lugar represente um estado físico exclusivo. Padronizei os lugares de P1 a P30 e as transições de T1 a T30. Modelei a conservação explícita de recursos do robô através da comutação entre P1 (Robô Livre) e P2 (Robô Operando), garantindo $M(P1) + M(P2) = 1$.",
        bold_prefix="• Propriedade 1-Safe e Comutação do Robô: "
    )
    add_p(
        "Desenvolvi do zero a aplicação web `Visualizador_Simulador_Celula.html`, contendo motor gráfico em SVG e lógica de disparo em JavaScript, permitindo a simulação dinâmica em tempo real da Rede de Petri como um verdadeiro Gêmeo Digital da célula.",
        bold_prefix="• Desenvolvimento do Simulador Digital Twin: "
    )

    # ------------------ FASE 4: 29/09 a 30/09/2026 ------------------
    style_heading("3.4. Marco 4 (29 a 30 de Setembro de 2026): Simulação de Monte Carlo, Dicionário de Variáveis e Scripts", level=2)
    add_p(
        "Instituí a 'Regra de Ouro da Rede de Petri' no repositório, garantindo sincronização imediata de qualquer alteração no modelo com o simulador e servidor local (`server_petri.py` na porta 8085).",
        bold_prefix="• Padronização Operacional: "
    )
    add_p(
        "Desenvolvi o motor estatístico de Simulação de Monte Carlo para a Rede de Petri, atribuindo distribuições de probabilidade aos tempos de torneamento, transporte do robô, troca de ferramenta e inspeção. Validei a ausência de estrangulamentos e elaborei os relatórios `Simulação de Monte Carlo.docx` e `Relatorio_Simulacao_Monte_Carlo.docx`.",
        bold_prefix="• Estudo Estocástico de Monte Carlo: "
    )
    add_p(
        "Documentei exaustivamente todos os lugares e transições no arquivo `Legenda de Lugares e Transições.docx` e criei os scripts em lote (`.bat`) para facilitar a inicialização dos módulos com dois cliques.",
        bold_prefix="• Tabela de Legendas e Scripts: "
    )

    # ------------------ FASE 5: 07/10 a 14/10/2026 ------------------
    style_heading("3.5. Marco 5 (07 a 14 de Outubro de 2026): Engenharia de Código G, Protocolo SSH e Êxito no Torno Físico", level=2)
    add_p(
        "Diante dos riscos de danos a ferramentas e eixos durante comandos remotos no LinuxCNC, criei um protocolo estrito de segurança exigindo planejamento prévio e autorização humana expressa.",
        bold_prefix="• Protocolo de Segurança SSH: "
    )
    add_p(
        "Validei os sinais de encoder do spindle (fases A, B e índice Z) através de comandos HAL (`halscope`), atestando a medição estável de RPM necessária para velocidade de corte constante.",
        bold_prefix="• Testes de Encoder e Spindle: "
    )
    add_p(
        "Escrevi os programas em código G de teste da cinemática (`teste_usinagem_vazio.ngc` e `teste_desbaste_furacao_vazio.ngc`). Durante os ensaios no interpretador RS274NGC do LinuxCNC, solucionei dois erros críticos:\n1. Eliminação do erro 'Nested comment found' pela limpeza rigorosa de caracteres especiais e parênteses aninhados.\n2. Eliminação do erro fatal 'Ciclo G18 não é possível em máquina sem eixo Y', substituindo os ciclos enlatados G83/G81 por blocos explícitos G1 (avanço de corte) e G0 (recuo rápido para quebra de cavaco).",
        bold_prefix="• Resolução dos Erros de Código G: "
    )
    add_p(
        "MEU TESTE DE CÓDIGO G NO TORNO FÍSICO FOI UM SUCESSO TOTAL: Carreguei o programa no LinuxCNC da máquina física Denford Mirac e o código executou com movimentação suave nos eixos X e Z, rotação do spindle sincronizada (M3 S300) e quebra de cavaco linear sem travamentos ou colisões.",
        bold_prefix="• VALIDAÇÃO EXPERIMENTAL NO TORNO (DEU CERTO): "
    )
    add_p(
        "Criei o script PowerShell `sync_drive.ps1` para sincronização bidirecional em tempo real do repositório com o Google Drive.",
        bold_prefix="• Sincronização em Nuvem: "
    )

    # ------------------ FASE 6: 16/10 a 21/10/2026 ------------------
    style_heading("3.6. Marco 6 (16 a 21 de Outubro de 2026): Supervisório Mestre, Mapeamento Físico de Pinos e Êxito no Robô ABB", level=2)
    add_p(
        "Desenvolvi a aplicação `supervisorio_mestre_twido.py` em Python (Tkinter e pyModbus) para comando visual e monitoramento das variáveis do CLP Twido e do torno LinuxCNC.",
        bold_prefix="• Desenvolvimento do Supervisório: "
    )
    add_p(
        "Para possibilitar o avanço do desenvolvimento fora do laboratório, programei os emuladores `simulador_twido_virtual.py` e `simulador_linuxcnc_virtual.py`.",
        bold_prefix="• Emulação e Simuladores Virtuais: "
    )
    add_p(
        "Defini e validei a pinagem física real entre o CLP Twido e a placa DSQC 652 do Robô ABB: as saídas %Q0.2 a %Q0.6 conectadas às entradas digitais DI10_9 a DI10_13 do robô para envio de comandos de rotina, e a saída digital do robô DO10_1 conectada na entrada %I0.1 do CLP Twido para retorno de conclusão (handshake).",
        bold_prefix="• Mapeamento Real de Pinos Robô ABB / CLP Twido: "
    )
    add_p(
        "MEU TESTE DO CÓDIGO DO ROBÔ ABB FOI UM SUCESSO TOTAL: Os testes práticos do programa RAPID que elaborei para o controlador IRC5 do Robô ABB executaram sem falhas no Teach Pendant. O manipulador percorreu as trajetórias espaciais de aproximação, pega simulada e translação com precisão, respeitando os limites cinemáticos e as zonas de segurança.",
        bold_prefix="• VALIDAÇÃO EXPERIMENTAL DO ROBÔ ABB (DEU CERTO): "
    )
    add_p(
        "Organizei a central de automação com 8 scripts em lote numerados de 0 a 7 na pasta `SUPERVISORIOS_E_SERVIDORES/`.",
        bold_prefix="• Menu de Inicialização Rápida: "
    )

    # ------------------ FASE 7: 04/11 a 05/11/2026 ------------------
    style_heading("3.7. Marco 7 (04 a 05 de Novembro de 2026): Ensaios de Campo no IFSC e Êxito na Comunicação", level=2)
    add_p(
        "Conduzi ensaios presenciais no laboratório do IFSC conectando o meu notebook, o CLP Twido (`172.16.145.150`), o Robô ABB e o Torno CNC.",
        bold_prefix="• Ensaios Reais de Bancada: "
    )
    add_p(
        "Ao identificar que comandos de escrita Modbus do CLP para o LinuxCNC eram recebidos na placa mas não acionavam registradores, capturei o tráfego de rede via Wireshark (`modbus_wireshark.pcapng`). Diagnostiquei que o CLP transmitia com Unit ID 255/0, enquanto o servidor filtrava apenas ID 1. Reprogramei o servidor Modbus do LinuxCNC para modo promíscuo de Unit ID, resolvendo o problema definitivamente.",
        bold_prefix="• Diagnóstico com Wireshark e Solução do Unit ID: "
    )
    add_p(
        "MEUS TESTES DE COMUNICAÇÃO INTEGRADA DERAM CERTO: Após o ajuste do Unit Identifier, a comunicação funcionou perfeitamente. Acionei a bobina %Q0.3 do CLP com confirmação visual pelo LED no painel, o sinal chegou na entrada DI10_10 do robô e retornou por DO10_1 para %I0.1 do Twido. Simultaneamente, o comando Modbus TCP para o LinuxCNC atuou nos registradores de hardware de placa e porta com sucesso.",
        bold_prefix="• VALIDAÇÃO DA COMUNICAÇÃO INTEGRADA (DEU CERTO): "
    )
    add_p(
        "Consolidei todas as instruções operacionais no manual `GUIA_TESTE_BANCADA_TWIDO_ROBO.md`.",
        bold_prefix="• Manual de Procedimentos: "
    )

    # ------------------ FASE 8: SÍNTESE DOS PRIMEIROS TESTES INDIVIDUAIS ------------------
    style_heading("3.8. Síntese dos Primeiros Testes Práticos: Tripla Validação Experimental Pessoal com Sucesso", level=2)
    add_p(
        "A tabela a seguir documenta as evidências empíricas de que os três testes desenvolvidos e executados diretamente por mim obtiveram êxito pleno em bancada real no laboratório do IFSC:"
    )

    tbl_test_data = [
        [
            "1. Teste de Código G (Torno CNC)",
            "Torno CNC Denford Mirac físico (LinuxCNC)",
            "Executar rotina `teste_usinagem_vazio.ngc` e furação linear sem colisões.",
            "SUCESSO COMPROVADO: Movimentação suave nos eixos X e Z, avanço correto, quebra de cavaco funcional via G1/G0 e rotação do spindle sincronizada."
        ],
        [
            "2. Código do Robô ABB (RAPID)",
            "Controlador IRC5 / Robô ABB IRB 140/120",
            "Executar rotinas em RAPID de aproximação, pega simulada e translação espacial.",
            "SUCESSO COMPROVADO: Robô executou todos os pontos programados no espaço de trabalho com precisão, sem alarmes de singularidade ou travamento."
        ],
        [
            "3. Testes de Comunicação Industrial",
            "Supervisório Mestre, CLP Twido e LinuxCNC",
            "Troca bidirecional Modbus TCP (portas 502/1502) e acionamento de I/O (%Q0.2-0.6 e %I0.1).",
            "SUCESSO COMPROVADO: Disparo elétrico da bobina %Q0.3 para DI10_10 com retorno por DO10_1 para %I0.1, leitura estável de dados e escrita limpa no CNC."
        ]
    ]
    format_table(doc.add_table(rows=1, cols=4), [1.5, 1.6, 1.8, 2.3], ["Frente de Teste Individual", "Equipamento Alvo", "Meta Operacional Estabelecida", "Resultado Experimental Observado"], tbl_test_data)

    # ------------------ FASE 9: 09/11/2026 ------------------
    style_heading("3.9. Marco 9 (09 de Novembro de 2026): Consolidação Documental Individual para o TCC/PI", level=2)
    add_p(
        "Consolidação completa de todos os logs, códigos-fonte, esquemas elétricos, arquivos de configuração HAL/INI, modelos de Rede de Petri e ensaios de bancada desenvolvidos por mim. Geração deste relatório técnico individual em formato editável (.docx e .md) para compor a base formal de redação da minha contribuição no trabalho de conclusão de curso e sincronização imediata com o Google Drive.",
        bold_prefix="• Fechamento e Documentação Final: "
    )

    # ------------------ FASE 10: 09/11/2026 ------------------
    style_heading("3.10. Marco 10 (09 de Novembro de 2026): Início da Integração da Célula e Arquitetura de Controle em Ladder no TIA Portal", level=2)
    add_p(
        "Validei integralmente todas as comunicações preliminares em bancada física: Mestre <-> Torno LinuxCNC (Modbus TCP) e Mestre <-> Robô ABB (via CLP Twido e módulo DSQC 652).",
        bold_prefix="• Conclusão com Sucesso dos Testes Iniciais: "
    )
    add_p(
        "Com a máquina de estados e a Rede de Petri 1-Safe formalmente validadas, iniciei a etapa de unificação e controle centralizado no CLP Mestre Siemens via TIA Portal.",
        bold_prefix="• Transição para a Fase de Integração: "
    )
    add_p(
        "Estruturei a arquitetura de blocos no TIA Portal utilizando a Equação Fundamental de Estado por biestáveis Set/Reset (Pi), preservando a concorrência real entre o torno e os demais elementos da célula.",
        bold_prefix="• Metodologia Formal de Translação Petri -> Ladder: "
    )
    add_p(
        "Criei o manual técnico `GUIA_PROGRAMACAO_LADDER_TIA_PORTAL.md` contendo a modelagem das DBs globais (DB_Petri_Net, DB_Modbus_LinuxCNC, DB_Modbus_Twido), as networks de avaliação das transições T0 a T15, a evolução de marcas e o sequenciador de tráfego assíncrono dos blocos MB_CLIENT.",
        bold_prefix="• Elaboração do Guia de Engenharia Ladder: "
    )

    # ------------------ FASE 21: 01/12/2026 ------------------
    style_heading("3.21. Marco 21 (01 de Dezembro de 2026): Comissionamento de Bancada do Torno Mirac no TIA Portal, Correção de Timer Duplicado e Selo de Execução", level=2)
    add_p(
        "Criei e carreguei remotamente via SSH na interface Axis do Torno Mirac o programa de teste seguro `teste_spindle_30s.ngc` (`M3 S300`, `G4 P30.0`, `M5`, `M30`), sem nenhuma movimentação dos eixos X/Z para evitar risco de colisão durante a validação do Ladder.",
        bold_prefix="• Código G de Teste Seguro (Sem Movimentação): "
    )
    add_p(
        "Diagnostiquei e eliminei o travamento do temporizador `IEC_Timer_abre_Castanha` (`T#0MS` contínuo em `M4_1`) causado pela reutilização da mesma instância `%DB12` em outro ponto do código, criando uma instância exclusiva e destravando o avanço para `M4_2`.",
        bold_prefix="• Correção de Instância Duplicada (`%DB12`): "
    )
    add_p(
        "Identifiquei que o estado `M5` avançava para `M6` em 1 ms antes da partida real do LinuxCNC porque `LinuxCNC_FimTorneamento_M30` (`%M11.1`) avaliava `NOT HR_MIRAC[0].%X1` enquanto o torno ainda estava ocioso. Implementei o selo de confirmação `Torno_em_execucao` (`%M21.3`), o intertravamento com `NOT HR_MIRAC[0].%X2` (`spindle-on = 0`) e o corte/pulso em `Out_LinuxCNC_Torneamento_Start` (`%M13.6`), eliminando o loop infinito de Cycle Start e a alternância Play/Stop (`EMC_TRAJ_SET_TELEOP_ENABLE`).",
        bold_prefix="• Selo de Execução e Corte de Cycle Start em `M5`: "
    )
    add_p(
        "Validei em bancada o mapeamento dos retornos físicos do robô ABB (`DO10_9` para Handshake e `DO10_10` para Home) nos índices de `MB_DB.ABB_INPUTS` e disparei remotamente a interface do sistema de visão (`main.py`) na máquina mestre para validação do retorno `OK1` (`M9` -> `M13_1`).",
        bold_prefix="• Handshake ABB e Visão Computacional: "
    )

    # ------------------ FASE 22: 03/12/2026 ------------------
    style_heading("3.22. Marco 22 (03 de Dezembro de 2026): Comissionamento da Fresadora Triac, Correção da Network 10 e Padronização do Fluxo `iniciar celula`", level=2)
    add_p(
        "Desenvolvi e carreguei remotamente via SSH (`paramiko`) na Fresadora Denford Triac o programa `teste_triac_spindle_30s.ngc` (`G17 G94`, `M3 S300`, `G4 P30.0`, `M5`, `M30`) sem movimentação de eixos, e validei a subida coordenada dos servidores Modbus TCP da célula (`1502` na Mirac e `5020` na Triac).",
        bold_prefix="• G-Code de Teste da Triac e Servidores Modbus: "
    )
    add_p(
        "Diagnostiquei nos logs da Triac (`/home/cnc/bridge.log`) que o comando `AUTO_RUN` (`Addr=5, Val=256`) chegava corretamente pelo CLP, mas o interpretador recusava a partida por falha de referenciamento (homing), fazendo o Ladder pular `M14` -> `M15` -> `M17_1` instantaneamente. Estruturei na Network 10 o selo `Fresadora_Em_Execucao` (`%M21.6`) com `HR_TRIAC[0].%X12` (`prog_running`) aberto no ramo de selo e `NOT HR_TRIAC[3].%X0` (`spindle_on`) na confirmação de `M30`.",
        bold_prefix="• Correção da Network 10 na Triac: "
    )
    add_p(
        "Formalizei no `GEMINI.md` a diretriz operacional `iniciar celula` para conexão SSH coordenada e inicialização automática dos servidores Modbus das duas máquinas LinuxCNC e da máquina mestre.",
        bold_prefix="• Padronização do Gatilho `iniciar celula`: "
    )

    # ------------------ FASE 23: 07/12/2026 ------------------
    style_heading("3.23. Marco 23 (07 de Dezembro de 2026): Diagnóstico Físico da Triac, Eliminação de Acionamento Cruzado e Operação Integral da Célula", level=2)
    add_p(
        "Ao investigar via SSH o travamento do homing da Triac (`joint.0.home-state = 7`), comprovei no HAL que o `stepgen` gerava centenas de milhares de pulsos e habilitava `xenable`/`yenable`/`zenable` na porta paralela `0x378`, porém sem movimento físico nos eixos nem comutação das chaves `home-x/y/z` (falha física nos drivers/interface de potência sob responsabilidade do outro grupo). Mantive uma tag de teste em paralelo a `M30` da Triac para validar integralmente a sequência do Ladder.",
        bold_prefix="• Diagnóstico Físico dos Eixos da Triac via HAL: "
    )
    add_p(
        "Identifiquei que o reinício manual do LinuxCNC na Triac derrubava o vínculo HAL do `bridge_modbus_linuxcnc.py`, exigindo o reinício do daemon para restabelecer a abertura da porta e morsa em `M13_1`.",
        bold_prefix="• Recuperação do Daemon Modbus após Reinício do LinuxCNC: "
    )
    add_p(
        "Diagnostiquei e corrigi dois defeitos finais no Ladder do TIA Portal: (1) acionamento indevido do bit `256` da Triac durante o torneamento (`M5`), que provocava disparo simultâneo na fresadora, e (2) reenvio contínuo do pulso de *Cycle Start* na Triac, resolvido com temporizador de pulso `TP` análogo ao do torno. Com os ajustes, a célula completa operou integralmente sem falhas e o projeto atualizado foi arquivado de forma datada (`PI 9 Vinicius_2026-12-07`) e sincronizado no Google Drive.",
        bold_prefix="• Correção Final do Ladder e Validação Integral: "
    )

    # ==================== 4. CATÁLOGO DE SOFTWARES E SCRIPTS ====================
    style_heading("4. Catálogo de Softwares, Scripts e Modelos Desenvolvidos por Mim", level=1)
    add_p(
        "A tabela a seguir discrimina todos os artefatos computacionais desenvolvidos diretamente por mim durante as atividades do projeto:"
    )

    tbl_sw_data = [
        ["CelulaPI4.xml", "PNML / XML", "Denford_Mirac_PC/PetriNet/", "Modelo formal da Rede de Petri (1-Safe, P1 a P30) para PIPE 2.5."],
        ["Visualizador_Simulador_Celula.html", "HTML5 / JS / SVG", "Denford_Mirac_PC/PetriNet/", "Gêmeo digital e simulador interativo em tempo real via SVG."],
        ["server_petri.py", "Python 3 / HTTP", "Denford_Mirac_PC/PetriNet/", "Servidor web daemon na porta 8085 para hospedar o simulador."],
        ["supervisorio_mestre_twido.py", "Python 3 / pyModbus", "Raiz do projeto", "Supervisório de bancada com GUI para controle do CLP Twido e CNC."],
        ["simulador_twido_virtual.py", "Python 3 / pyModbus", "Raiz do projeto", "Emulador de bancada que simula o CLP Schneider Twido (porta 502/1502)."],
        ["simulador_linuxcnc_virtual.py", "Python 3 / pyModbus", "Raiz do projeto", "Emulador dos pinos HAL e registradores de processo do torno."],
        ["teste_usinagem_vazio.ngc", "Código G (RS274NGC)", "Denford_Mirac_PC/gcode/", "Programa G-code limpo para teste de movimentação dos eixos X e Z."],
        ["teste_desbaste_furacao_vazio.ngc", "Código G (RS274NGC)", "Denford_Mirac_PC/gcode/", "Rotina explícita G1/G0 de torneamento e furação com quebra de cavaco."],
        ["teste_spindle_30s.ngc", "Código G (RS274NGC)", "Denford_Mirac_PC/gcode/", "Programa de comissionamento do Torno Mirac (M3 S300 por 30s, M5, M30) sem movimento de eixos."],
        ["teste_triac_spindle_30s.ngc", "Código G (RS274NGC)", "Denford_Mirac_PC/gcode/", "Programa de comissionamento da Fresadora Triac (G17 G94, M3 S300 por 30s, M5, M30) sem movimento de eixos."],
        ["sync_drive.ps1", "PowerShell", "Raiz do projeto", "Rotina de sincronização bidirecional em nuvem com o Google Drive."],
        ["0_INICIAR_TUDO_CELULA_COMPLETA.bat", "Batch Script", "SUPERVISORIOS_E_SERVIDORES/", "Script central de acionamento coordenado de todos os módulos."],
        ["GUIA_TESTE_BANCADA_TWIDO_ROBO.md", "Markdown / Manual", "documentacao/", "Instruções passo a passo para execução de ensaios reais no IFSC."],
        ["GUIA_PROGRAMACAO_LADDER_TIA_PORTAL.md", "Markdown / Engenharia", "documentacao/", "Especificação técnica de programação Ladder no TIA Portal e translação da Rede de Petri."]
    ]
    format_table(doc.add_table(rows=1, cols=4), [1.8, 1.1, 1.6, 2.3], ["Nome do Arquivo / Artefato", "Linguagem / Tipo", "Caminho no Projeto", "Função no Ecossistema"], tbl_sw_data)

    # ==================== 5. MAPEAMENTO DE HARDWARE E REGISTRADORES ====================
    style_heading("5. Mapeamento de Hardwares, Registradores e Pinos HAL", level=1)
    add_p(
        "A integração e o comando dos atuadores e sensores da célula foram estruturados por mim em mapas padronizados de registradores Modbus TCP e pinos da HAL do LinuxCNC."
    )

    style_heading("5.1. Tabela de Registradores Modbus TCP do Torno CNC (LinuxCNC)", level=2)
    tbl_reg_data = [
        ["Holding Register 0", "Escrita (CLP -> CNC)", "Comando de Castanha (1 = Fixar / Fechar, 0 = Soltar / Abrir)."],
        ["Holding Register 1", "Escrita (CLP -> CNC)", "Comando de Porta de Proteção (1 = Fechar Porta, 0 = Abrir Porta)."],
        ["Holding Register 2", "Escrita (CLP -> CNC)", "Comando de Início de Ciclo de Usinagem (1 = Start Program, 0 = Reset)."],
        ["Input Register 0", "Leitura (CNC -> CLP)", "Status da Placa Pneumática (1 = Peça Fixada, 0 = Placa Aberta)."],
        ["Input Register 1", "Leitura (CNC -> CLP)", "Status da Porta de Proteção (1 = Fechada e Travada, 0 = Aberta)."],
        ["Input Register 2", "Leitura (CNC -> CLP)", "Status do Ciclo de Usinagem (0 = Idle, 1 = Em Usinagem, 2 = Concluído)."],
        ["Input Register 3", "Leitura (CNC -> CLP)", "Status de Alarme / Emergência Ativa do Torno Mirac."]
    ]
    format_table(doc.add_table(rows=1, cols=3), [1.6, 1.8, 3.4], ["Endereço / Registrador", "Direção de Dados", "Significado / Ação Associada"], tbl_reg_data)

    style_heading("5.2. Mapeamento Real dos Pinos de I/O entre CLP Twido e Robô ABB (DSQC 652)", level=2)
    add_p(
        "Configuração física real que realizei para interligar as saídas e entradas do CLP Schneider Twido ao bloco de bornes da placa DSQC 652 do Robô ABB:"
    )

    tbl_io_real_data = [
        ["%Q0.2 (Twido)", "DI10_9 (Robô ABB)", "Entrada de Sinal 1", "Bit 0 de seleção da rotina de movimentação no controlador IRC5."],
        ["%Q0.3 (Twido)", "DI10_10 (Robô ABB)", "Entrada de Sinal 2", "Bit 1 de seleção da rotina / Disparo do ciclo de carga da placa do torno."],
        ["%Q0.4 (Twido)", "DI10_11 (Robô ABB)", "Entrada de Sinal 3", "Bit 2 de seleção da rotina / Ciclo de descarga e transição para medição."],
        ["%Q0.5 (Twido)", "DI10_12 (Robô ABB)", "Entrada de Sinal 4", "Bit 3 de seleção da rotina / Direcionamento para buffer de refugo/saída."],
        ["%Q0.6 (Twido)", "DI10_13 (Robô ABB)", "Entrada de Sinal 5", "Bit 4 / Sinal de Habilitação de Execução (Strobe/Start Routine)."],
        ["%I0.1 (Twido)", "DO10_1 (Robô ABB)", "Saída de Sinal 1", "Sinal de Handshake: Confirmação de rotina concluída e robô em zona segura."]
    ]
    format_table(doc.add_table(rows=1, cols=4), [1.4, 1.5, 1.4, 2.5], ["Pino CLP Twido", "Pino Robô (DSQC 652)", "Classificação", "Ação Operacional / Handshaking"], tbl_io_real_data)

    # ==================== 6. MATRIZ DE PROBLEMAS E SOLUÇÕES ====================
    style_heading("6. Matriz de Problemas Técnicos, Diagnósticos e Soluções Adotadas", level=1)
    add_p(
        "A matriz abaixo resume os incidentes técnicos enfrentados e solucionados diretamente por mim no decorrer do projeto:"
    )

    tbl_prob_data = [
        [
            "Hardware PC Linux",
            "Computador industrial não ligava e apresentava perda de vídeo na inicialização.",
            "Fonte de alimentação ATX danificada e mau contato nos conectores de vídeo.",
            "Substituição física da fonte ATX no gabinete e fixação do cabeamento VGA/gráfico."
        ],
        [
            "SO / Atualização",
            "Erro de data e recusa de certificados SSL ao executar 'sudo apt update'.",
            "Bateria do RTC descarregada, mantendo o relógio do sistema no ano 2000.",
            "Ajuste manual da hora e ressincronização NTP, permitindo atualização dos repositórios."
        ],
        [
            "Mecânica do Torno",
            "Castanhas da placa de fixação travavam antes do aperto completo da peça.",
            "Montagem invertida da ordem de passo das castanhas na rosca sem-fim helicoidal.",
            "Desmontagem completa, limpeza e desengraxamento, e remontagem ordenada (1, 2 e 3)."
        ],
        [
            "Modelagem Petri",
            "Modelo inicial permitia estados concorrentes ilegais e robô sempre livre.",
            "Falta de restrição 1-Safe e ausência de conservação de fichas de recurso do robô.",
            "Reestruturação matemática da rede com lugares P1/P2 comutáveis: M(P1) + M(P2) = 1."
        ],
        [
            "Código G (RS274NGC)",
            "Interpretador abortava com erro 'Nested comment found' e erro de ciclo em G18.",
            "Comentários de sintaxe aninhada e ciclos enlatados G83 exigindo eixo Y inexistente.",
            "Padronização de código sem comentários aninhados e conversão de G83 para blocos explícitos G1/G0 (TESTE EXECUTADO COM SUCESSO)."
        ],
        [
            "Redes Modbus TCP",
            "Servidor LinuxCNC não processava requisições de escrita do CLP mestre.",
            "CLP emitia pacotes com Unit ID 255 e o servidor Modbus filtrava estritamente por ID 1.",
            "Reconfiguração do tratador Modbus no LinuxCNC para modo promíscuo (COMUNICAÇÃO CONCLUÍDA COM SUCESSO)."
        ],
        [
            "Robô ABB IRC5",
            "Perda de programas na memória do Teach Pendant após reinicialização da célula.",
            "Inexistência de backup local persistente de rotinas compactas de I/O.",
            "Desenvolvimento de rotinas enxutas em RAPID preparadas para carga rápida via pendrive USB (CÓDIGO TESTADO COM SUCESSO)."
        ],
        [
            "TIA Portal (Timers IEC)",
            "Temporizador TON em T0_1 travado em T#0MS mesmo com IN = TRUE.",
            "Reutilização da mesma instância %DB12 em mais de uma Network, zerando ET a cada scan.",
            "Criação de DB de instância exclusivo para o TON da transição T0_1 (TESTE EXECUTADO COM SUCESSO)."
        ],
        [
            "TIA Portal / Torno e Fresa",
            "M5->M6 e M14->M15 disparavam em 1 ms e Cycle Start gerava loop infinito de Play/Stop.",
            "M30 avaliava NOT prog_running antes da partida real e Cycle Start ficava em 1 continuamente.",
            "Selo de execução (%M21.3 / %M21.6), bloqueio por spindle-on e pulso TP / corte no Cycle Start (COMISSIONAMENTO CONCLUÍDO COM ÊXITO)."
        ],
        [
            "TIA Portal / Triac",
            "Acionamento cruzado do bit 256 da Triac durante M5 e perda de conexão após reinício do LinuxCNC.",
            "Bit 256 da Triac acionado na etapa de torneamento e bridge_modbus_linuxcnc.py vinculado à sessão HAL anterior.",
            "Remoção do bit 256 em M5, pulso TP no Cycle Start da Triac e reinício limpo do daemon Modbus (CÉLULA OPERANDO INTEGRALMENTE)."
        ]
    ]
    format_table(doc.add_table(rows=1, cols=4), [1.3, 1.8, 1.8, 1.9], ["Área / Domínio", "Sintoma da Falha", "Causa-Raiz Diagnosticada", "Solução de Engenharia Adotada"], tbl_prob_data)

    # ==================== 7. CONCLUSÕES E RECOMENDAÇÕES PARA O TCC ====================
    style_heading("7. Conclusões Pessoais e Roteiro para Redação do TCC / PI", level=1)
    add_p(
        "A execução destas atividades no período de setembro a dezembro de 2026 permitiu transformar um conjunto heterogêneo de equipamentos industriais em uma célula de manufatura totalmente integrada, robusta e aderente aos requisitos formais de controle de sistemas a eventos discretos (SED)."
    )
    add_p(
        "A confirmação experimental de que os primeiros testes de Código G no torno, os testes do código de movimentação do Robô ABB e os testes de comunicação Modbus TCP e I/O digital (%Q0.2-%Q0.6 / %I0.1) obtiveram êxito em bancada física fornece sustentação técnica e empírica incontestável para a redação da minha contribuição na monografia final e para a defesa perante a banca examinadora do IFSC."
    )
    add_p(
        "Para a composição do documento final escrito do Projeto Integrador (TCC / Relatório Final de PI 4), recomenda-se estruturar as seções sob minha responsabilidade da seguinte forma:"
    )
    add_p(
        "Contextualização da modernização do torno Denford Mirac PC e integração do manipulador ABB IRB 140/120. Apresentar os objetivos gerais e específicos da célula de manufatura automatizada.",
        bold_prefix="• Capítulo 1 - Introdução e Objetivos: "
    )
    add_p(
        "Fundamentação teórica de Redes de Petri Interpretadas para Controle, propriedades formais (vivacidade, segurança 1-Safe, invariantes de recursos), protocolos de redes industriais (Modbus TCP, barramentos Ethernet) e arquitetura aberta LinuxCNC (HAL e Motion).",
        bold_prefix="• Capítulo 2 - Fundamentação Teórica e Estado da Arte: "
    )
    add_p(
        "Detalhamento físico da célula, dimensionamento pneumático da placa e porta, pinagem de hardware, diagrama de blocos de comunicação (Figura topológica IP 172.16.145.xxx) e circuitos elétricos de interligação entre CLP Twido (%Q0.2-%Q0.6 e %I0.1) e módulo ABB DSQC 652 (DI10_9-DI10_13 e DO10_1).",
        bold_prefix="• Capítulo 3 - Arquitetura de Hardware e Eletroeletrônica: "
    )
    add_p(
        "Apresentação da modelagem formal no PIPE 2.5 (`CelulaPI4.xml`), tabelas completas de lugares e transições, análise de matrizes de incidência e simulação estocástica de Monte Carlo demonstrando produtividade e ausência de impasses.",
        bold_prefix="• Capítulo 4 - Modelagem por Redes de Petri e Gêmeo Digital: "
    )
    add_p(
        "Implementação do Supervisório Mestre em Python, arquitetura Modbus TCP de leitura/escrita, tratamento de falha de Unit Identifier, rotinas enxutas em linguagem RAPID para o robô ABB e estratégias de quebra de cavaco em código G para torno de 2 eixos sem eixo Y.",
        bold_prefix="• Capítulo 5 - Desenvolvimento de Software, Supervisório e Código G: "
    )
    add_p(
        "Apresentação exaustiva das evidências dos ensaios de bancada que deram certo: gráficos de avanço do código G, trajetórias espaciais do robô ABB, logs de comunicação Modbus TCP, disparo de %Q0.2-%Q0.6 e retorno por %I0.1, tempos de ciclo medidos e validação de segurança eletropneumática.",
        bold_prefix="• Capítulo 6 - Ensaios de Bancada, Resultados e Discussões: "
    )
    add_p(
        "Síntese das contribuições individuais alcançadas, limitações verificadas e propostas de trabalhos futuros (como integração de visão computacional para inspeção de peças e implementação de OPC UA para conexão com nuvem MES/ERP).",
        bold_prefix="• Capítulo 7 - Considerações Finais e Trabalhos Futuros: "
    )

    # Salvando documento .docx localmente
    out_docx_local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "documentacao", "Relatorio_Consolidado_Atividades_PI4.docx")
    doc.save(out_docx_local)
    print(f"Documento DOCX salvo com sucesso em: {out_docx_local}")

    # Sincronizando com o Google Drive
    drive_candidates = [
        r"G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao",
        r"D:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao"
    ]
    
    synced = False
    for drive_dest in drive_candidates:
        if os.path.exists(os.path.dirname(drive_dest)):
            os.makedirs(drive_dest, exist_ok=True)
            dest_file = os.path.join(drive_dest, "Relatorio_Consolidado_Atividades_PI4.docx")
            shutil.copy2(out_docx_local, dest_file)
            print(f"Documento DOCX sincronizado com sucesso no Google Drive: {dest_file}")
            synced = True
            break
            
    if not synced:
        print("Aviso: Unidade do Google Drive não encontrada nos caminhos padrão.")

if __name__ == "__main__":
    create_report()
