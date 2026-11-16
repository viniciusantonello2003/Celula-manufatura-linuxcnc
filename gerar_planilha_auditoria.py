# -*- coding: utf-8 -*-
"""
Gerador de Planilha de Auditoria e Checklist de Estados e Saídas do Ladder
Célula de Manufatura Flexível IFSC - Projeto Integrador 4 (PI 4)
Compatível 100% com Google Planilhas (Google Sheets) e Microsoft Excel (.xlsx)
"""

import os
import shutil
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

def create_audit_spreadsheet():
    wb = openpyxl.Workbook()
    
    # -------------------------------------------------------------------------
    # ESTILOS VISUAIS
    # -------------------------------------------------------------------------
    FONT_FAMILY = "Calibri"
    
    font_main_title = Font(name=FONT_FAMILY, size=15, bold=True, color="FFFFFF")
    font_sub_title = Font(name=FONT_FAMILY, size=10, italic=True, color="E2E8F0")
    font_meta_b = Font(name=FONT_FAMILY, size=10, bold=True, color="1A365D")
    font_meta_v = Font(name=FONT_FAMILY, size=10, color="2D3748")
    
    font_sec_hdr = Font(name=FONT_FAMILY, size=11, bold=True, color="1A365D")
    font_col_hdr = Font(name=FONT_FAMILY, size=10, bold=True, color="FFFFFF")
    
    font_tag = Font(name=FONT_FAMILY, size=11, bold=True, color="1E3A8A")
    font_bold = Font(name=FONT_FAMILY, size=9.5, bold=True, color="1A202C")
    font_regular = Font(name=FONT_FAMILY, size=9.5, color="2D3748")
    font_italic = Font(name=FONT_FAMILY, size=8.5, italic=True, color="4A5568")
    font_code = Font(name="Consolas", size=9.5, bold=True, color="0F172A")
    font_val_1 = Font(name="Consolas", size=10, bold=True, color="047857")
    font_val_0 = Font(name="Consolas", size=9, color="94A3B8")
    
    # Cores de Preenchimento (Fill)
    fill_navy = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
    fill_blue_hdr = PatternFill(start_color="2B6CB0", end_color="2B6CB0", fill_type="solid")
    fill_sec_hdr = PatternFill(start_color="EBF8FF", end_color="EBF8FF", fill_type="solid")
    fill_zebra_light = PatternFill(start_color="F7FAFC", end_color="F7FAFC", fill_type="solid")
    fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    fill_active_cell = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
    fill_inactive_cell = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    
    # Bordas
    bd_thin = Side(style='thin', color='CBD5E0')
    bd_thick_bottom = Side(style='medium', color='1A365D')
    border_cell = Border(left=bd_thin, right=bd_thin, top=bd_thin, bottom=bd_thin)
    border_hdr = Border(left=bd_thin, right=bd_thin, top=bd_thin, bottom=bd_thick_bottom)
    
    # Alinhamentos
    align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    align_right = Alignment(horizontal="right", vertical="center")

    # -------------------------------------------------------------------------
    # ABA 1: CHECKLIST DE AUDITORIA PASSO A PASSO
    # -------------------------------------------------------------------------
    ws1 = wb.active
    ws1.title = "Checklist_Estados_Saidas"
    ws1.views.sheetView[0].showGridLines = True
    
    # Cabeçalho Institucional
    ws1.merge_cells("A1:I1")
    c1 = ws1["A1"]
    c1.value = "CÉLULA DE MANUFATURA INTEGRADA IFSC — PROJETO INTEGRADOR 4 (PI 4)"
    c1.font = font_main_title
    c1.fill = fill_navy
    c1.alignment = align_center
    ws1.row_dimensions[1].height = 28
    
    ws1.merge_cells("A2:I2")
    c2 = ws1["A2"]
    c2.value = "Planilha de Auditoria Formal de Estados e Saídas Físicas do Código Ladder (Torno, Fresa e Robô ABB)"
    c2.font = font_sub_title
    c2.fill = fill_navy
    c2.alignment = align_center
    ws1.row_dimensions[2].height = 20
    
    # Metadados
    meta = [
        ("Responsável Técnico / Auditor:", "Vinicius (Engenharia Mecatrônica - IFSC)", "Data do Teste:", "_____/_____/2026"),
        ("Alvo do Comissionamento:", "PI4_teste.rungs / SCL TIA Portal", "Ambiente:", "Simulador / Studio Rungs / Bancada Física")
    ]
    for r_idx, (k1, v1, k2, v2) in enumerate(meta, start=3):
        ws1[f"A{r_idx}"] = k1
        ws1[f"A{r_idx}"].font = font_meta_b
        ws1.merge_cells(f"B{r_idx}:D{r_idx}")
        ws1[f"B{r_idx}"] = v1
        ws1[f"B{r_idx}"].font = font_meta_v
        
        ws1[f"E{r_idx}"] = k2
        ws1[f"E{r_idx}"].font = font_meta_b
        ws1.merge_cells(f"F{r_idx}:I{r_idx}")
        ws1[f"F{r_idx}"] = v2
        ws1[f"F{r_idx}"].font = font_meta_v
        ws1.row_dimensions[r_idx].height = 18

    # Linha em branco
    ws1.row_dimensions[5].height = 10
    
    # Cabeçalhos da Tabela Principal
    headers_ws1 = [
        ("Etapa / Processo", 22),
        ("Estado (Tag)", 13),
        ("Nome da Ação Física", 26),
        ("Descrição Operacional & Segurança", 34),
        ("Saídas Físicas Esperadas (Nível 1)", 36),
        ("Condição de Avanço / Transição", 32),
        ("Validação (Check)", 16),
        ("Status", 14),
        ("Observações de Bancada", 25)
    ]
    
    hdr_row = 6
    ws1.row_dimensions[hdr_row].height = 26
    for c_idx, (h_name, h_width) in enumerate(headers_ws1, start=1):
        cell = ws1.cell(row=hdr_row, column=c_idx, value=h_name)
        cell.font = font_col_hdr
        cell.fill = fill_blue_hdr
        cell.alignment = align_center
        cell.border = border_hdr
        col_letter = get_column_letter(c_idx)
        ws1.column_dimensions[col_letter].width = h_width

    # Congelar painel para manter cabeçalho visível
    ws1.freeze_panes = "A7"

    # Dados Completos de Auditoria
    audit_data = [
        # ETAPA 0
        ("ETAPA 0: PRONTIDÃO INICIAL", "M0", "Partida Solicitada / Peça na Entrada", 
         "Botão Start pressionado (T_Start=1) e peça detectada na bancada pelo sensor óptico.",
         "• Nenhuma saída de máquina ativa (0)\n• Out_Robo_Start_Q0_6 (M2) = 0 (Robô Livre M1=1)",
         "Robô Livre (M1=1) e Torno Livre (M3=1) -> Dispara M4_1"),
         
        # ETAPA 1
        ("ETAPA 1: TORNO MIRAC PC", "M4_1", "Torno: Abre Placa e Porta",
         "CLP comanda a abertura simultânea da porta de segurança e da castanha pneumática.",
         "• Out_Torno_AbrePorta = 1\n• Out_Torno_AbreCastanha = 1\n• Out_Robo_Start_Q0_6 = 1 (Robô Operando)",
         "Timer_Castanha_Abre (2s) estourado e Sensor_PortaTorno_Aberta = 1 (T0_1)"),
        ("ETAPA 1: TORNO MIRAC PC", "M4_2", "Torno: Robô Abastece Peça Bruta",
         "Robô entra no torno com tarugo bruto e posiciona entre as castanhas abertas.",
         "• Rotina1_Carga_Torno = 1\n• Palavra DSQC 652: Bit0=1, Bit1=0, Bit2=0 (Valor 1)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma posicionamento da peça via pulso DO10_1 (T0_2)"),
        ("ETAPA 1: TORNO MIRAC PC", "M4_3", "Torno: Fecha Placa e Porta",
         "Castanha fecha prendendo a peça; após robô recuar para Home (DO10_2), porta fecha.",
         "• Out_Torno_FechaCastanha = 1\n• Out_Torno_FechaPorta = 1 (com Robo_Em_Home)\n• Out_Robo_Start_Q0_6 = 1",
         "Timer_Castanha_Fecha (2s), Sensor_PortaTorno_Fechada = 1 e Robo_Em_Home = 1 (T1)"),
        ("ETAPA 1: TORNO MIRAC PC", "M5", "Torno: Usinagem CNC em Andamento",
         "Porta e castanhas travadas fechadas. LinuxCNC executa programa G-code via halui.",
         "• Out_Torno_FechaPorta = 1\n• Out_Torno_FechaCastanha = 1\n• Out_LinuxCNC_Torneamento_Start = 1\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "LinuxCNC emite pulso de fim de programa M30 (T2)"),
        ("ETAPA 1: TORNO MIRAC PC", "M6", "Torno: Concluído / Aguarda Descarga",
         "Torno encerra torneamento. Porta abre imediatamente. CASTANHA CONTINUA FECHADA!",
         "• Out_Torno_AbrePorta = 1 (Porta abre)\n• Out_Torno_AbreCastanha = 0 (SEGURANÇA: PEÇA PRESA)\n• Out_Robo_Start_Q0_6 = 0 (M1=1)",
         "Sensor_PortaTorno_Aberta = 1 (T3), Robô Livre (M1=1) e Visão 1 Livre (M7=1)"),
         
        # ETAPA 2
        ("ETAPA 2: DESCARGA TORNO -> VISÃO 1", "M8_1", "Torno Descarga: Robô Engata Garra",
         "Robô entra com porta aberta e fecha garra na peça usinada. CASTANHA PERMANECE FECHADA!",
         "• Out_Torno_AbreCastanha = 0 (CASTANHA FECHADA: Peça NÃO cai!)\n• Rotina2_Descarga_Torno = 1\n• DSQC 652: Bit0=0, Bit1=1, Bit2=0 (Valor 2)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma acoplamento da garra na peça via pulso DO10_1 (T3_1)"),
        ("ETAPA 2: DESCARGA TORNO -> VISÃO 1", "M8_2", "Torno Descarga: Placa Abre + Translada Visão 1",
         "Com a peça presa pelo robô, castanha abre e robô translada a peça até a Visão 1.",
         "• Out_Torno_AbreCastanha = 1 (AGORA SIM: Placa abre com peça segura)\n• Rotina2_Descarga_Torno = 1 (Palavra 010)\n• Out_Robo_Start_Q0_6 = 1",
         "Timer_Castanha_Descarga (2s) e Robô posiciona na mesa via DO10_1 (T3_2) -> Libera Torno P3!"),
        ("ETAPA 2: DESCARGA TORNO -> VISÃO 1", "M8_3", "Torno Descarga: Robô Solta Peça + Home",
         "Robô abre garra sobre o berço da Visão 1 e retorna para posição de segurança Home.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô concluindo percurso de retorno)",
         "Robô confirma chegada no Home via Robo_Em_Home_DO10_2 = 1 (T4)"),
        ("ETAPA 2: DESCARGA TORNO -> VISÃO 1", "M9", "Visão 1: Inspeção Dimensional OpenCV",
         "Câmera 1 mede o diâmetro da peça usinada no torno.",
         "• Out_OpenCV_Trigger_Insp1 = 1 (com robô em Home)\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "Câmera 1 emite pulso OpenCV_Torno_Aprovado_OK1 (T7) ou Reprovado_NOK1 (T5)"),
         
        # ETAPA 3A
        ("ETAPA 3A: REPROVADO TORNO -> SUCATA 1", "M10_1", "Sucata 1: Robô Coleta Refugo",
         "Robô se desloca até o berço da Visão 1 para recolher a peça reprovada no torno.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô Operando M2=1)",
         "Robô confirma pega do refugo via pulso DO10_1 (T5_1)"),
        ("ETAPA 3A: REPROVADO TORNO -> SUCATA 1", "M10_2", "Sucata 1: Translada para Calha de Descarte",
         "Robô leva o refugo sobre a calha da caixa de Sucata 1.",
         "• Rotina3_Descarte_Sucata1 = 1\n• DSQC 652: Bit0=1, Bit1=1, Bit2=0 (Valor 3)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma chegada sobre a calha via pulso DO10_1 (T5_2) -> Libera Insp 1 P7!"),
        ("ETAPA 3A: REPROVADO TORNO -> SUCATA 1", "M10_3", "Sucata 1: Solta Peça e Recua para Home",
         "Garra abre, refugo cai na caixa de sucata e robô recua para posição de segurança Home.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô recuando)",
         "Robô em Home confirmado via Robo_Em_Home_DO10_2 = 1 (T6)"),
        ("ETAPA 3A: REPROVADO TORNO -> SUCATA 1", "M11", "Sucata 1: Fim de Ciclo na Sucata",
         "Peça descartada. Estação de Visão 1 liberada. Ciclo finalizado.",
         "• Nenhuma saída ativa (0)\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "Ciclo encerrado na sucata do torno"),
         
        # ETAPA 3B
        ("ETAPA 3B: FRESADORA TRIAC (OK 1)", "M13_1", "Fresa: Abre Morsa e Porta",
         "CLP aciona abertura simultânea da porta de segurança e da morsa da fresadora.",
         "• Out_Fresa_AbrePorta = 1\n• Out_Fresa_AbreMorsa = 1\n• Out_Robo_Start_Q0_6 = 1 (Robô Operando)",
         "Timer_Morsa_Abre (2s) estourado e Sensor_PortaFresa_Aberta = 1 (T7_1)"),
        ("ETAPA 3B: FRESADORA TRIAC (OK 1)", "M13_2", "Fresa: Robô Abastece Morsa da Fresa",
         "Robô retira peça aprovada da Visão 1 e insere na morsa aberta da fresadora.",
         "• Rotina4_Carga_Fresa = 1\n• DSQC 652: Bit0=0, Bit1=0, Bit2=1 (Valor 4)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma peça posicionada na morsa via pulso DO10_1 (T7_2)"),
        ("ETAPA 3B: FRESADORA TRIAC (OK 1)", "M13_3", "Fresa: Trava Morsa e Fecha Porta",
         "Morsa fecha prendendo a peça; após robô em Home (DO10_2), porta da fresa fecha.",
         "• Out_Fresa_FechaMorsa = 1\n• Out_Fresa_FechaPorta = 1 (com Robo_Em_Home)\n• Out_Robo_Start_Q0_6 = 1",
         "Timer_Morsa_Fecha (2s), Sensor_PortaFresa_Fechada = 1 e Robo_Em_Home = 1 (T8)"),
        ("ETAPA 3B: FRESADORA TRIAC (OK 1)", "M14", "Fresa: Fresamento CNC dos 4 Furos",
         "Porta e morsa travadas fechadas. LinuxCNC executa rotina de furação via halui.",
         "• Out_Fresa_FechaPorta = 1\n• Out_Fresa_FechaMorsa = 1\n• Out_LinuxCNC_Fresamento_Start = 1\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "LinuxCNC da Fresa emite pulso de fim de programa M30 (T9)"),
        ("ETAPA 3B: FRESADORA TRIAC (OK 1)", "M15", "Fresa: Concluído / Aguarda Descarga",
         "Fresamento concluído. Porta abre imediatamente. MORSA CONTINUA FECHADA!",
         "• Out_Fresa_AbrePorta = 1 (Porta abre)\n• Out_Fresa_AbreMorsa = 0 (SEGURANÇA: PEÇA PRESA)\n• Out_Robo_Start_Q0_6 = 0 (M1=1)",
         "Sensor_PortaFresa_Aberta = 1 (T10), Robô Livre (M1=1) e Visão 2 Livre (M16=1)"),
         
        # ETAPA 4
        ("ETAPA 4: DESCARGA FRESA -> VISÃO 2", "M17_1", "Fresa Descarga: Robô Engata Garra",
         "Robô entra na fresa e abraça a peça usinada. MORSA PERMANECE FECHADA!",
         "• Out_Fresa_AbreMorsa = 0 (MORSA FECHADA: Peça NÃO cai!)\n• Rotina5_Descarga_Fresa = 1\n• DSQC 652: Bit0=1, Bit1=0, Bit2=1 (Valor 5)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma garra travada na peça via pulso DO10_1 (T10_1)"),
        ("ETAPA 4: DESCARGA FRESA -> VISÃO 2", "M17_2", "Fresa Descarga: Morsa Abre + Translada Visão 2",
         "Com a peça presa pelo robô, morsa abre e robô translada a peça até a Visão 2.",
         "• Out_Fresa_AbreMorsa = 1 (AGORA SIM: Morsa abre com peça segura)\n• Rotina5_Descarga_Fresa = 1 (Palavra 101)\n• Out_Robo_Start_Q0_6 = 1",
         "Timer_Morsa_Descarga (2s) e Robô posiciona na mesa via DO10_1 (T10_2) -> Libera Fresa P12!"),
        ("ETAPA 4: DESCARGA FRESA -> VISÃO 2", "M17_3", "Fresa Descarga: Robô Solta Peça + Home",
         "Robô solta peça na cabine de Visão 2 e retorna para posição de segurança Home.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô concluindo percurso)",
         "Robô em Home confirmado via Robo_Em_Home_DO10_2 = 1 (T11)"),
        ("ETAPA 4: DESCARGA FRESA -> VISÃO 2", "M18", "Visão 2: Inspeção Dimensional Final OpenCV",
         "Câmera 2 inspeciona os 4 furos e valida a conformidade dimensional final.",
         "• Out_OpenCV_Trigger_Insp2 = 1 (com robô em Home)\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "Câmera 2 emite pulso OpenCV_Final_Aprovado_OK2 (T12) ou Reprovado_NOK2 (T14)"),
         
        # ETAPA 5A
        ("ETAPA 5A: PALETE OK (APROVADO FINAL)", "M19_1", "Palete OK: Robô Coleta Peça Aprovada",
         "Robô engata a garra na peça conforme sobre a mesa da Visão 2.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô Operando M2=1)",
         "Robô confirma garra fechada via pulso DO10_1 (T12_1)"),
        ("ETAPA 5A: PALETE OK (APROVADO FINAL)", "M19_2", "Palete OK: Translada para o Palete Final",
         "Robô movimenta a peça conforme e posiciona sobre a grade do palete de aprovadas.",
         "• Rotina6_Entrega_Palete_OK = 1\n• DSQC 652: Bit0=0, Bit1=1, Bit2=1 (Valor 6)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma chegada sobre o palete via pulso DO10_1 (T12_2) -> Libera Visão 2 P16!"),
        ("ETAPA 5A: PALETE OK (APROVADO FINAL)", "M19_3", "Palete OK: Deposita Peça e Volta Home",
         "Garra abre assentando a peça no palete e robô recua para posição de segurança Home.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô recuando)",
         "Robô em Home confirmado via Robo_Em_Home_DO10_2 = 1 (T13)"),
        ("ETAPA 5A: PALETE OK (APROVADO FINAL)", "M20", "Palete OK: Fim de Ciclo com Sucesso (Peça Boa)",
         "Peça 100% aprovada e paletizada. Célula pronta para novo ciclo de manufatura.",
         "• Nenhuma saída de máquina ativa (0)\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "Ciclo 100% concluído com sucesso"),
         
        # ETAPA 5B
        ("ETAPA 5B: REPROVADO FRESA -> SUCATA 2", "M21_1", "Sucata 2: Robô Coleta Refugo da Fresa",
         "Robô engata a garra na peça reprovada sobre o berço da Visão 2.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô Operando M2=1)",
         "Robô confirma pega do refugo via pulso DO10_1 (T14_1)"),
        ("ETAPA 5B: REPROVADO FRESA -> SUCATA 2", "M21_2", "Sucata 2: Translada para Calha da Sucata 2",
         "Robô leva o refugo sobre a calha de descarte da Sucata 2 da fresadora.",
         "• Rotina7_Descarte_Sucata2 = 1\n• DSQC 652: Bit0=1, Bit1=1, Bit2=1 (Valor 7)\n• Out_Robo_Start_Q0_6 = 1",
         "Robô confirma posicionamento sobre a calha via pulso DO10_1 (T14_2) -> Libera Visão 2 P16!"),
        ("ETAPA 5B: REPROVADO FRESA -> SUCATA 2", "M21_3", "Sucata 2: Solta Refugo e Recua para Home",
         "Garra abre, refugo cai na caixa da Sucata 2 e robô recua para posição de segurança Home.",
         "• Out_Robo_Start_Q0_6 = 1 (Robô recuando)",
         "Robô em Home confirmado via Robo_Em_Home_DO10_2 = 1 (T15)"),
        ("ETAPA 5B: REPROVADO FRESA -> SUCATA 2", "M22", "Sucata 2: Fim de Ciclo com Refugo",
         "Peça defeituosa descartada. Célula liberada para novo ciclo.",
         "• Nenhuma saída ativa (0)\n• Out_Robo_Start_Q0_6 = 0 (Robô Livre M1=1)",
         "Ciclo encerrado na sucata da fresa")
    ]

    # Preenchendo as linhas da tabela
    for row_idx, item in enumerate(audit_data, start=7):
        etapa, tag, nome, desc, saidas, cond = item
        bg_fill = fill_zebra_light if (row_idx % 2 == 1) else fill_white
        ws1.row_dimensions[row_idx].height = 42

        vals = [etapa, tag, nome, desc, saidas, cond, False, "Pendente", ""]
        for col_idx, val in enumerate(vals, start=1):
            cell = ws1.cell(row=row_idx, column=col_idx, value=val)
            cell.border = border_cell
            cell.fill = bg_fill
            
            if col_idx == 1:
                cell.font = font_bold
                cell.alignment = align_center
            elif col_idx == 2:
                cell.font = font_tag
                cell.alignment = align_center
            elif col_idx == 3:
                cell.font = font_bold
                cell.alignment = align_left
            elif col_idx in (4, 5, 6):
                cell.font = font_regular
                cell.alignment = align_left
            elif col_idx == 7:
                # Checkbox Booleano (TRUE / FALSE) - Reconhecido nativamente pelo Google Sheets como Checkbox!
                cell.alignment = align_center
            elif col_idx == 8:
                cell.alignment = align_center
                cell.font = font_bold
            elif col_idx == 9:
                cell.alignment = align_left
                cell.font = font_italic

    # Adicionando Validação de Dados (Dropdown) para a coluna 'Status' (Coluna H)
    dv = DataValidation(type="list", formula1='"Pendente,Conforme 100%,Saída Ausente,Saída Indevida"', allow_blank=True)
    ws1.add_data_validation(dv)
    dv.add(f"H7:H{6 + len(audit_data)}")


    # -------------------------------------------------------------------------
    # ABA 2: MATRIZ CRUZADA DE SAÍDAS FÍSICAS X ESTADOS (VISUALIZAÇÃO RÁPIDA)
    # -------------------------------------------------------------------------
    ws2 = wb.create_sheet(title="Matriz_Saidas_x_Estados")
    ws2.views.sheetView[0].showGridLines = True
    
    # Cabeçalho da Aba 2
    ws2.merge_cells("A1:S1")
    c_m1 = ws2["A1"]
    c_m1.value = "MATRIZ CRUZADA: ESTADOS (M_x) vs SAÍDAS FÍSICAS DO CLP (%Q / ATUADORES)"
    c_m1.font = font_main_title
    c_m1.fill = fill_navy
    c_m1.alignment = align_center
    ws2.row_dimensions[1].height = 28
    
    ws2.merge_cells("A2:S2")
    c_m2 = ws2["A2"]
    c_m2.value = "Visão geral completa dos níveis lógicos ativos (1 = Energizado / 0 = Desenergizado) em cada passo"
    c_m2.font = font_sub_title
    c_m2.fill = fill_navy
    c_m2.alignment = align_center
    ws2.row_dimensions[2].height = 18

    # Colunas de Saídas da Matriz
    cols_matrix = [
        ("Estado", 10),
        ("Nome da Ação", 26),
        # Torno
        ("Torno: Abre Porta", 13),
        ("Torno: Fecha Porta", 13),
        ("Torno: Abre Placa", 13),
        ("Torno: Fecha Placa", 13),
        ("LinuxCNC Torno Start", 14),
        # Fresa
        ("Fresa: Abre Porta", 13),
        ("Fresa: Fecha Porta", 13),
        ("Fresa: Abre Morsa", 13),
        ("Fresa: Fecha Morsa", 13),
        ("LinuxCNC Fresa Start", 14),
        # Robô ABB DSQC 652
        ("Robô Rotina Ativa", 16),
        ("Bit0 (%Q0.2)", 11),
        ("Bit1 (%Q0.3)", 11),
        ("Bit2 (%Q0.4)", 11),
        ("Start (%Q0.6)", 11),
        # Visão
        ("OpenCV Insp 1", 12),
        ("OpenCV Insp 2", 12)
    ]
    
    ws2.row_dimensions[4].height = 26
    for c_idx, (col_name, col_width) in enumerate(cols_matrix, start=1):
        cell = ws2.cell(row=4, column=c_idx, value=col_name)
        cell.font = font_col_hdr
        cell.fill = fill_blue_hdr
        cell.alignment = align_center
        cell.border = border_hdr
        ws2.column_dimensions[get_column_letter(c_idx)].width = col_width
        
    ws2.freeze_panes = "C5"

    # Mapeamento Booleano Exato de cada Estado nas 17 colunas de saída
    matrix_rows = [
        # Estado, Nome, TornoAbrePorta, TornoFechaPorta, TornoAbrePlaca, TornoFechaPlaca, TornoCNC, FresaAbrePorta, FresaFechaPorta, FresaAbreMorsa, FresaFechaMorsa, FresaCNC, RotinaRobo, Bit0, Bit1, Bit2, RoboStart(M2), Insp1, Insp2
        ("M0", "Partida / Peça Entrada", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M4_1", "Torno: Abre Placa/Porta", 1,0,1,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M4_2", "Torno: Robô Abastece", 0,0,0,0,0, 0,0,0,0,0, "Rotina 1 (Carga)", 1,0,0,1, 0,0),
        ("M4_3", "Torno: Fecha Placa/Porta", 0,1,0,1,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M5", "Torno: Usinando CNC", 0,1,0,1,1, 0,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M6", "Torno: Pronto (Aguarda)", 1,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M8_1", "Torno Desc: Robô Engata Garra", 0,0,0,0,0, 0,0,0,0,0, "Rotina 2 (Descarga)", 0,1,0,1, 0,0),
        ("M8_2", "Torno Desc: Placa Abre+Move", 0,0,1,0,0, 0,0,0,0,0, "Rotina 2 (Descarga)", 0,1,0,1, 0,0),
        ("M8_3", "Torno Desc: Solta Peça+Home", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M9", "Visão 1: Inspeção OpenCV", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 1,0),
        ("M10_1", "Sucata 1: Robô Engata Refugo", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M10_2", "Sucata 1: Translada Descarte", 0,0,0,0,0, 0,0,0,0,0, "Rotina 3 (Sucata 1)", 1,1,0,1, 0,0),
        ("M10_3", "Sucata 1: Solta+Recua Home", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M11", "Sucata 1: Fim de Ciclo", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M13_1", "Fresa: Abre Morsa/Porta", 0,0,0,0,0, 1,0,1,0,0, "-", 0,0,0,1, 0,0),
        ("M13_2", "Fresa: Robô Abastece", 0,0,0,0,0, 0,0,0,0,0, "Rotina 4 (Carga)", 0,0,1,1, 0,0),
        ("M13_3", "Fresa: Fecha Morsa/Porta", 0,0,0,0,0, 0,1,0,1,0, "-", 0,0,0,1, 0,0),
        ("M14", "Fresa: Fresando CNC", 0,0,0,0,0, 0,1,0,1,1, "-", 0,0,0,0, 0,0),
        ("M15", "Fresa: Pronto (Aguarda)", 0,0,0,0,0, 1,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M17_1", "Fresa Desc: Robô Engata Garra", 0,0,0,0,0, 0,0,0,0,0, "Rotina 5 (Descarga)", 1,0,1,1, 0,0),
        ("M17_2", "Fresa Desc: Morsa Abre+Move", 0,0,0,0,0, 0,0,1,0,0, "Rotina 5 (Descarga)", 1,0,1,1, 0,0),
        ("M17_3", "Fresa Desc: Solta Peça+Home", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M18", "Visão 2: Inspeção OpenCV", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,1),
        ("M19_1", "Palete OK: Robô Engata Peça", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M19_2", "Palete OK: Translada Palete", 0,0,0,0,0, 0,0,0,0,0, "Rotina 6 (Paletizar)", 0,1,1,1, 0,0),
        ("M19_3", "Palete OK: Solta+Recua Home", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M20", "Palete OK: Fim de Ciclo", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,0),
        ("M21_1", "Sucata 2: Robô Engata Refugo", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M21_2", "Sucata 2: Translada Descarte", 0,0,0,0,0, 0,0,0,0,0, "Rotina 7 (Sucata 2)", 1,1,1,1, 0,0),
        ("M21_3", "Sucata 2: Solta+Recua Home", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,1, 0,0),
        ("M22", "Sucata 2: Fim de Ciclo", 0,0,0,0,0, 0,0,0,0,0, "-", 0,0,0,0, 0,0)
    ]

    for r_idx, row_data in enumerate(matrix_rows, start=5):
        ws2.row_dimensions[r_idx].height = 20
        bg_row = fill_zebra_light if (r_idx % 2 == 1) else fill_white
        for c_idx, val in enumerate(row_data, start=1):
            cell = ws2.cell(row=r_idx, column=c_idx, value=val)
            cell.border = border_cell
            
            if c_idx == 1:
                cell.font = font_tag
                cell.alignment = align_center
                cell.fill = bg_row
            elif c_idx == 2:
                cell.font = font_bold
                cell.alignment = align_left
                cell.fill = bg_row
            elif c_idx == 13: # Nome da Rotina
                cell.font = font_bold if val != "-" else font_italic
                cell.alignment = align_center
                cell.fill = bg_row
            else: # Níveis lógicos 0 ou 1
                cell.alignment = align_center
                if val == 1:
                    cell.font = font_val_1
                    cell.fill = fill_active_cell
                else:
                    cell.font = font_val_0
                    cell.fill = bg_row

    # -------------------------------------------------------------------------
    # SALVANDO O ARQUIVO LOCALMENTE E NO GOOGLE DRIVE
    # -------------------------------------------------------------------------
    out_xlsx_local = r"c:\Users\compu\Documents\Vinicius\SSH_linuxCNC\documentacao\Checklist_Auditoria_Estados_Saidas_Ladder.xlsx"
    wb.save(out_xlsx_local)
    print(f"[✔] Planilha XLSX gerada com sucesso em: {out_xlsx_local}")

    # Sincronizando com o Google Drive
    drive_candidates = [
        r"G:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao",
        r"D:\Meu Drive\Mecatrônica 1.0\10°Semestre\PI 4\PI da automação da manufatura\Antigravity\documentacao"
    ]
    for d in drive_candidates:
        if os.path.exists(os.path.dirname(d)):
            os.makedirs(d, exist_ok=True)
            dest = os.path.join(d, "Checklist_Auditoria_Estados_Saidas_Ladder.xlsx")
            shutil.copy2(out_xlsx_local, dest)
            print(f"[✔] Planilha XLSX sincronizada no Google Drive: {dest}")
            break

if __name__ == "__main__":
    create_audit_spreadsheet()
