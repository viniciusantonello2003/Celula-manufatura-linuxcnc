# -*- coding: utf-8 -*-
"""
Gerador de Planilhas de Mapeamento Completo do Bloco Global MB_DB [DB2]
(TIA Portal - CLP Mestre Siemens S7-1200) para Anexos e Relatório Final de PI 4.
"""

import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUTPUT_XLSX = os.path.join("documentacao", "Mapeamento_Registradores_MB_DB.xlsx")

# Estilos padrão
FONT_TITLE = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
FONT_SUBTITLE = Font(name="Calibri", size=11, bold=True, color="1F4E78")
FONT_HEADER = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_CELL = Font(name="Calibri", size=10, color="000000")
FONT_CODE = Font(name="Consolas", size=9.5, bold=False, color="1F2937")
FONT_CODE_BOLD = Font(name="Consolas", size=9.5, bold=True, color="0F172A")

FILL_TITLE = PatternFill("solid", fgColor="1F4E78")
FILL_HEADER = PatternFill("solid", fgColor="2F5597")
FILL_SUBHEADER = PatternFill("solid", fgColor="D9E1F2")
FILL_ZEBRA = PatternFill("solid", fgColor="F2F5F9")
FILL_WHITE = PatternFill("solid", fgColor="FFFFFF")
FILL_RESERVED = PatternFill("solid", fgColor="F9FAFB")

THIN_SIDE = Side(style="thin", color="BFBFBF")
BORDER_ALL = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)

ALIGN_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def add_banner(ws, row, title, max_col):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=max_col)
    cell = ws.cell(row=row, column=1, value=title)
    cell.font = FONT_TITLE
    cell.fill = FILL_TITLE
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 26
    return row + 1


def add_section_title(ws, row, title, max_col):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=max_col)
    cell = ws.cell(row=row, column=1, value=title)
    cell.font = FONT_SUBTITLE
    cell.fill = FILL_SUBHEADER
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22
    return row + 1


def add_table(ws, start_row, headers, rows, center_cols=None, code_cols=None):
    center_cols = set(center_cols or [])
    code_cols = set(code_cols or [])

    # Cabeçalho
    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_ALL
    ws.row_dimensions[start_row].height = 24

    r_idx = start_row + 1
    for i, row_data in enumerate(rows):
        is_reserved = any(
            isinstance(v, str) and ("Reservad" in v or "Livre" in v)
            for v in row_data
        )
        fill = FILL_RESERVED if is_reserved else (FILL_ZEBRA if i % 2 == 1 else FILL_WHITE)
        max_lines = 1
        for c_idx, val in enumerate(row_data, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            if c_idx in code_cols:
                cell.font = FONT_CODE_BOLD if c_idx == 1 else FONT_CODE
            else:
                cell.font = FONT_CELL
            cell.fill = fill
            cell.border = BORDER_ALL
            cell.alignment = ALIGN_CENTER if c_idx in center_cols else ALIGN_LEFT
            if isinstance(val, str):
                lines = max(1, val.count("\n") + 1 + len(val) // 55)
                if lines > max_lines:
                    max_lines = lines
        ws.row_dimensions[r_idx].height = max(19, min(60, max_lines * 14 + 4))
        r_idx += 1

    return r_idx + 1


def auto_fit_columns(ws, col_widths):
    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.views.sheetView[0].showGridLines = True


def build_workbook():
    wb = openpyxl.Workbook()

    # =========================================================================
    # ABA 1: RESUMO MB_DB [DB2]
    # =========================================================================
    ws1 = wb.active
    ws1.title = "Resumo_MB_DB"
    r = add_banner(ws1, 1, "BLOCO GLOBAL DE DADOS MODBUS TCP — MB_DB [DB2] (CLP SIEMENS S7-1200)", 8)
    r = add_section_title(ws1, r + 1, "Visão Geral das Variáveis Estáticas do DB2 (Projeto TIA Portal: PI 9 Vinicius)", 8)
    r = add_table(
        ws1,
        r,
        ["Variável no MB_DB", "Tipo de Dados", "Offset (DB2)", "Direção", "IP : Porta Remota", "End. Modbus / Len", "CONNECT_ID", "Subsistema / Descrição"],
        [
            ["ABB_INPUTS", "Array[0..12] of Bool", "0.0", "Leitura (Robô/Twido -> CLP)", "172.16.145.150 : 502", "Addr 1 / Len 9..13", "1", "CLP Twido / Robô ABB: Entradas digitais %I0.0..%I0.12 (retornos DO10_9..DO10_11 da placa DSQC 652)."],
            ["ABB_OUTPUTS", "Array[0..15] of Bool", "2.0", "Escrita (CLP -> Robô/Twido)", "172.16.145.150 : 502", "Addr 1 / Len 16", "1 / 2", "CLP Twido / Robô ABB: Saídas digitais %Q0.0..%Q0.15 (seleção binária de rotinas, permissão de soltura e strobe DI10_9..DI10_13)."],
            ["HR_MIRAC", "Array[0..11] of Int", "4.0", "Leitura (Mirac -> CLP)", "172.16.145.141 : 1502", "40001 / Len 12", "2 / 3", "Torno CNC Denford Mirac (LinuxCNC): Holding Registers de status operacional, RPM, ferramenta, coordenadas X/Z, sensores físicos e eco."],
            ["HR_MIRAC_WRITE", "Array[0..11] of Int", "28.0", "Escrita (CLP -> Mirac)", "172.16.145.141 : 1502", "40011 (HR10) / Len 1", "2 / 4", "Torno CNC Denford Mirac (LinuxCNC): Palavra de comando (bitmask) para Cycle Start, Pause, Abort, Porta, Castanha, Reset E-Stop e Machine On."],
            ["HR_INSP", "Array[0..1] of Int", "52.0", "Leitura (Visão -> CLP)", "172.16.144.187 : 1502", "40001 / Len 2", "5", "Sistema de Visão Computacional (OpenCV/Python): Estado da máquina de estados de inspeção (HR_INSP[0]) e veredito OK/NOK (HR_INSP[1])."],
            ["HR_TRIAC", "Array[0..11] of Int", "56.0", "Leitura (Triac -> CLP)", "172.16.145.201 : 5020", "40001 / Len 8", "7", "Fresadora CNC Denford Triac (LinuxCNC): Holding Registers de status W1, RPM real, spindle, carrossel, eco W5, ferramenta alvo, setpoint e E-Stop."],
            ["HR_TRIAC_WRITE", "Array[0..11] of Int", "80.0", "Escrita (CLP -> Triac)", "172.16.145.201 : 5020", "40006 (HR5) / Len 1", "8", "Fresadora CNC Denford Triac (LinuxCNC): Palavra de comando (bitmask) para porta, morsa pneumática, limpeza, troca de ferramenta e AUTO_RUN."],
        ],
        center_cols=[2, 3, 4, 5, 6, 7],
        code_cols=[1, 2, 3, 5, 6],
    )
    auto_fit_columns(ws1, {1: 20, 2: 22, 3: 13, 4: 26, 5: 22, 6: 22, 7: 13, 8: 62})

    # =========================================================================
    # ABA 2: ROBÔ ABB (ABB_INPUTS & ABB_OUTPUTS)
    # =========================================================================
    ws2 = wb.create_sheet("Robo_ABB")
    r = add_banner(ws2, 1, "ROBÔ ABB IRB 140 / CLP TWIDO — ABB_INPUTS [0..12] E ABB_OUTPUTS [0..15]", 6)

    r = add_section_title(ws2, r + 1, "1. ABB_INPUTS : Array[0..12] of Bool (Offset 0.0) — Leitura do Robô ABB via CLP Twido", 6)
    r = add_table(
        ws2,
        r,
        ["Índice / Endereço DB2", "Entrada CLP Twido", "Saída DSQC 652 (ABB)", "Tag no Ladder (TIA Portal)", "Estado Ativo (1)", "Função na Célula de Manufatura"],
        [
            ["ABB_INPUTS[0] (DBX0.0)", "%I0.0", "DO10_9", "— (Reserva / Auxiliar)", "Nível 24V em DO10_9", "Entrada digital 0 do Twido ligada ao primeiro pino do segundo bloco da placa DSQC 652 (reserva operacional)."],
            ["ABB_INPUTS[1] (DBX0.1)", "%I0.1", "DO10_10", "Robo_Handshake_DO10_1 (%M11.5)", "Pulso 0,5 s ao fim da rotina", "Sinal de Handshake (Fim de Ciclo): confirma ao CLP Mestre que o robô concluiu a trajetória solicitada."],
            ["ABB_INPUTS[2] (DBX0.2)", "%I0.2", "DO10_11", "Robo_Em_Home_DO10_2 (%M11.6)", "1 = Robô em pHome", "Sinal de Intertravamento de Posição Segura: confirma que o braço está fora das máquinas, liberando portas e câmeras."],
            ["ABB_INPUTS[3..12] (DBX0.3..1.4)", "%I0.3 .. %I0.12", "Não conectadas", "— (Reservado)", "—", "Bits reservados no array de leitura do CLP Twido para futuras expansões de sensores ou retornos do robô."],
        ],
        center_cols=[2, 3, 5],
        code_cols=[1, 2, 3, 4],
    )

    r = add_section_title(ws2, r, "2. ABB_OUTPUTS : Array[0..15] of Bool (Offset 2.0) — Escrita de Comandos para o Robô ABB via CLP Twido", 6)
    r = add_table(
        ws2,
        r,
        ["Índice / Endereço DB2", "Saída CLP Twido", "Entrada DSQC 652 (ABB)", "Tag no Ladder (TIA Portal)", "Peso / Tipo", "Função na Célula de Manufatura"],
        [
            ["ABB_OUTPUTS[0] (DBX2.0)", "%Q0.0", "Não conectada", "— (Reserva)", "—", "Bit 0 reservado (não utilizado no acionamento atual)."],
            ["ABB_OUTPUTS[1] (DBX2.1)", "%Q0.1", "Não conectada", "— (Reserva)", "—", "Bit 1 reservado (não utilizado após adoção da multiplexação binária)."],
            ["ABB_OUTPUTS[2] (DBX2.2)", "%Q0.2", "DI10_9", "Out_Robo_Bit0_Q0_2 (%M14.4)", "Bit 0 (Peso 1 = 2^0)", "Bit menos significativo (LSB) da palavra binária de seleção da rotina RAPID (1 a 7)."],
            ["ABB_OUTPUTS[3] (DBX2.3)", "%Q0.3", "DI10_10", "Out_Robo_Bit1_Q0_3 (%M14.5)", "Bit 1 (Peso 2 = 2^1)", "Bit intermediário da palavra binária de seleção da rotina RAPID (1 a 7)."],
            ["ABB_OUTPUTS[4] (DBX2.4)", "%Q0.4", "DI10_11", "Out_Robo_Bit2_Q0_4 (%M14.6)", "Bit 2 (Peso 4 = 2^2)", "Bit mais significativo (MSB) da palavra binária de seleção da rotina RAPID (1 a 7)."],
            ["ABB_OUTPUTS[5] (DBX2.5)", "%Q0.5", "DI10_12", "Out_Robo_Bit3_Q0_5 (%M14.7)", "Strobe de Permissão", "Permissão de soltura/tração da garra (WaitDI DI10_12, 1): liberado após fim dos timers TON de castanha/morsa."],
            ["ABB_OUTPUTS[6] (DBX2.6)", "%Q0.6", "DI10_13", "Out_Robo_Start_Q0_6 (%M15.0)", "Start / Strobe", "Habilitação e disparo de execução da rotina selecionada pelos bits [2..4] (mantido ativo enquanto M2 = 1)."],
            ["ABB_OUTPUTS[7..15] (DBX2.7..3.7)", "%Q0.7 .. %Q0.15", "Não conectadas", "— (Reservado)", "—", "Saídas digitais reservas do CLP Twido para expansões futuras."],
        ],
        center_cols=[2, 3, 5],
        code_cols=[1, 2, 3, 4],
    )

    r = add_section_title(ws2, r, "3. Tabela da Verdade — Decodificação Binária das Rotinas no Controlador ABB IRC5 (RAPID)", 6)
    r = add_table(
        ws2,
        r,
        ["Código (nRotina)", "ABB_OUTPUTS[4] (DI10_11)", "ABB_OUTPUTS[3] (DI10_10)", "ABB_OUTPUTS[2] (DI10_9)", "Rotina RAPID Executada", "Trajetória / Estados na Rede de Petri"],
        [
            ["1 (001)", "0", "0", "1", "rRotina1_CargaTorno", "Alimentador de entrada -> Placa do Torno Mirac (P0 -> P4)."],
            ["2 (010)", "0", "1", "0", "rRotina2_TornoParaInsp1", "Placa do Torno Mirac -> Bancada de Inspeção 1 OpenCV (P6 -> P8 -> P9)."],
            ["3 (011)", "0", "1", "1", "rRotina3_DescarteSucata1", "Bancada de Inspeção 1 -> Caixa de Sucata 1 (NOK Torno: P9 -> P10 -> P11)."],
            ["4 (100)", "1", "0", "0", "rRotina4_CargaFresa", "Bancada de Inspeção 1 -> Morsa da Fresadora Triac (OK Torno: P9 -> P13)."],
            ["5 (101)", "1", "0", "1", "rRotina5_FresaParaInsp2", "Morsa da Fresadora Triac -> Bancada de Inspeção 2 OpenCV (P15 -> P17 -> P18)."],
            ["6 (110)", "1", "1", "0", "rRotina6_PaletizarFinal", "Bancada de Inspeção 2 -> Palete de Peças Aprovadas (OK Final: P18 -> P19 -> P20)."],
            ["7 (111)", "1", "1", "1", "rRotina7_DescarteSucata2", "Bancada de Inspeção 2 -> Caixa de Sucata 2 (NOK Fresa: P18 -> P21 -> P22)."],
        ],
        center_cols=[1, 2, 3, 4],
        code_cols=[1, 5],
    )
    auto_fit_columns(ws2, {1: 28, 2: 20, 3: 22, 4: 30, 5: 28, 6: 62})

    # =========================================================================
    # ABA 3: TORNO MIRAC (HR_MIRAC & HR_MIRAC_WRITE)
    # =========================================================================
    ws3 = wb.create_sheet("Torno_Mirac")
    r = add_banner(ws3, 1, "TORNO CNC DENFORD MIRAC PC (LINUXCNC) — HR_MIRAC [0..11] E HR_MIRAC_WRITE [0..11]", 6)

    r = add_section_title(ws3, r + 1, "1. HR_MIRAC : Array[0..11] of Int (Offset 4.0) — Leitura do Torno Mirac (172.16.145.141:1502)", 6)
    r = add_table(
        ws3,
        r,
        ["Índice no MB_DB", "End. Modbus", "Variável (Python)", "Tipo / Escala", "Sinal HAL / Origem", "Descrição Funcional"],
        [
            ["HR_MIRAC[0]", "40001 (HR0)", "status_word", "Int / Bitmask (16 bits)", "HAL + halui", "Palavra de estado operacional do LinuxCNC (E-Stop, execução, spindle, pausa, modo auto). Ver detalhamento de bits abaixo."],
            ["HR_MIRAC[1]", "40002 (HR1)", "rpm_cmd", "Int / Decimal (RPM)", "spindle-cmd-rpm-abs", "Velocidade de rotação comandada para o fuso no programa G-code (ex: S300, S1200)."],
            ["HR_MIRAC[2]", "40003 (HR2)", "rpm_real", "Int / Decimal (RPM)", "spindle-rpm-real", "Velocidade real medida no eixo-árvore pelo encoder óptico do torno."],
            ["HR_MIRAC[3]", "40004 (HR3)", "ferramenta_atual", "Int / Decimal (1..8)", "ferramenta-atual", "Número da posição indexada atualmente na torre porta-ferramentas."],
            ["HR_MIRAC[4]", "40005 (HR4)", "linha_programa", "Int / Decimal", "motion.program-line", "Número da linha do código G em execução no interpretador RS274NGC."],
            ["HR_MIRAC[5]", "40006 (HR5)", "pos_x * 100", "Int / Centésimos mm", "xpos-fb * 100", "Coordenada atual do eixo X multiplicada por 100 (ex: 2540 = 25,40 mm)."],
            ["HR_MIRAC[6]", "40007 (HR6)", "pos_z * 100", "Int / Centésimos mm", "zpos-fb * 100", "Coordenada atual do eixo Z multiplicada por 100 (ex: -1520 = -15,20 mm)."],
            ["HR_MIRAC[7]", "40008 (HR7)", "sensors_word", "Int / Bitmask (16 bits)", "HAL (sensores)", "Palavra de sensores físicos da cabine, placa pneumática e torre. Ver detalhamento de bits abaixo."],
            ["HR_MIRAC[8]", "40009 (HR8)", "last_echo", "Int / Decimal", "Memória servidor", "Eco de confirmação (Handshake): devolve o último código de comando recebido e processado em HR10."],
            ["HR_MIRAC[9..11]", "40010..40012", "— (Reservado)", "Int (fixo 0)", "—", "Registradores livres reservados no buffer de leitura para expansões futuras."],
        ],
        center_cols=[2, 4],
        code_cols=[1, 2, 3, 5],
    )

    r = add_section_title(ws3, r, "2. Detalhamento Bit a Bit — HR_MIRAC[0] (status_word / 40001)", 6)
    r = add_table(
        ws3,
        r,
        ["Bit (Slice TIA)", "Peso Decimal", "Sinal HAL / LinuxCNC", "Significado quando = 1 (TRUE)", "Significado quando = 0 (FALSE)", "Uso no Ladder (TIA Portal)"],
        [
            ["HR_MIRAC[0].%X0", "1", "estop-out", "Emergência OK / Desarmada (máquina energizada).", "Emergência acionada (botão cogumelo pressionado).", "Intertravamento de segurança do torno."],
            ["HR_MIRAC[0].%X1", "2", "halui.program.is-running", "Programa G-code em execução.", "Máquina em repouso / Fim de programa (M30).", "Combinado com selo Torno_em_execucao (%M21.3) para detectar M30."],
            ["HR_MIRAC[0].%X2", "4", "spindle-on", "Fuso (placa) girando.", "Fuso parado.", "Bloqueio de segurança para confirmar parada antes do M30."],
            ["HR_MIRAC[0].%X3", "8", "halui.program.is-paused", "Programa G-code pausado.", "Execução normal (não pausada).", "Diagnóstico / supervisão de pausa."],
            ["HR_MIRAC[0].%X4", "16", "halui.mode.is-auto", "Modo Automático (AUTO) ativo.", "Modo Manual (JOG) ou MDI ativo.", "Diagnóstico de prontidão para Cycle Start."],
            ["HR_MIRAC[0].%X5..%X15", "32..32768", "— (Reservado)", "—", "Sempre 0", "Bits não utilizados no protocolo atual."],
        ],
        center_cols=[2],
        code_cols=[1, 3],
    )

    r = add_section_title(ws3, r, "3. Detalhamento Bit a Bit — HR_MIRAC[7] (sensors_word / 40008)", 6)
    r = add_table(
        ws3,
        r,
        ["Bit (Slice TIA)", "Peso Decimal", "Sinal HAL / LinuxCNC", "Sensor Físico na Máquina", "Condição quando = 1 (TRUE)", "Uso na Célula / Segurança"],
        [
            ["HR_MIRAC[7].%X0", "1", "porta-aberta", "Fim de curso indutivo porta recuada", "Porta pneumática 100% aberta.", "Libera entrada do robô ABB no torno."],
            ["HR_MIRAC[7].%X1", "2", "porta-fechada", "Fim de curso indutivo porta avançada", "Porta pneumática 100% fechada.", "Permite início do torneamento (Cycle Start)."],
            ["HR_MIRAC[7].%X2", "4", "castanha-aberta", "Pressostato / fim de curso placa solta", "Castanhas abertas (peça solta).", "Feedback de abertura da placa."],
            ["HR_MIRAC[7].%X3", "8", "castanha-fechada", "Pressostato / fim de curso placa travada", "Castanhas fechadas (peça presa).", "Feedback de fixação da placa."],
            ["HR_MIRAC[7].%X4", "16", "clp-ok", "Watchdog CLP interno do torno", "Comunicação interna CLP torno ativa.", "Monitoramento de saúde do hardware."],
            ["HR_MIRAC[7].%X5", "32", "ferramenta-encaixada", "Sensor indutivo de trava da torre", "Torre de ferramentas indexada e travada.", "Garante segurança mecânica antes de usinar."],
            ["HR_MIRAC[7].%X6..%X15", "64..32768", "— (Reservado)", "—", "Sempre 0", "Bits reservados não utilizados."],
        ],
        center_cols=[2],
        code_cols=[1, 3],
    )

    r = add_section_title(ws3, r, "4. HR_MIRAC_WRITE : Array[0..11] of Int (Offset 28.0) — Escrita de Comandos (HR10 / 40011)", 6)
    r = add_table(
        ws3,
        r,
        ["Bit (Slice TIA)", "Peso Decimal", "Ação no Servidor Python", "Mapeamento HAL / LinuxCNC", "Descrição da Ação no Torno Mirac", "Tag / Origem no Ladder"],
        [
            ["HR_MIRAC_WRITE[0].%X0", "1", "exec_linuxcnc_cmd('run')", "MODE_AUTO + AUTO_RUN", "Cycle Start: inicia execução do G-code carregado.", "Out_LinuxCNC_Torneamento_Start (%M13.6) via pulso TP"],
            ["HR_MIRAC_WRITE[0].%X1", "2", "exec_linuxcnc_cmd('pause')", "AUTO_PAUSE", "Pausa a usinagem (congela avanço X/Z).", "Botão de pausa / supervisão"],
            ["HR_MIRAC_WRITE[0].%X2", "4", "exec_linuxcnc_cmd('resume')", "AUTO_RESUME", "Retoma a usinagem após pausa.", "Rearme / retomada de ciclo"],
            ["HR_MIRAC_WRITE[0].%X3", "8", "exec_linuxcnc_cmd('abort')", "abort()", "Aborta o programa G-code e para o fuso.", "Condição de emergência / abort"],
            ["HR_MIRAC_WRITE[0].%X4", "16", "send_plc_hardware_cmd(2)", "wsum.0.offset = 2 (0,3 s)", "Abre a porta pneumática do torno.", "Out_Torno_AbrePorta (%M13.2)"],
            ["HR_MIRAC_WRITE[0].%X5", "32", "send_plc_hardware_cmd(4)", "wsum.0.offset = 4 (0,3 s)", "Fecha a porta pneumática do torno.", "Out_Torno_FechaPorta (%M13.3)"],
            ["HR_MIRAC_WRITE[0].%X6", "64", "send_plc_hardware_cmd(8)", "wsum.0.offset = 8 (0,3 s)", "Abre as castanhas da placa pneumática.", "Out_Torno_AbreCastanha"],
            ["HR_MIRAC_WRITE[0].%X7", "128", "send_plc_hardware_cmd(16)", "wsum.0.offset = 16 (0,3 s)", "Fecha as castanhas da placa pneumática.", "Out_Torno_FechaCastanha"],
            ["HR_MIRAC_WRITE[0].%X8", "256", "exec_linuxcnc_cmd('estop_reset')", "STATE_ESTOP_RESET", "Rearma o circuito de emergência (E-Stop) no LinuxCNC.", "Reset / Rearme geral"],
            ["HR_MIRAC_WRITE[0].%X9", "512", "exec_linuxcnc_cmd('machine_on')", "STATE_ON", "Liga os acionamentos / servos da máquina (F2).", "Inicialização / Rearme"],
            ["HR_MIRAC_WRITE[0].%X10..%X15", "1024..32768", "— (Reservado)", "—", "Bits reservados (não utilizados).", "—"],
            ["HR_MIRAC_WRITE[1..11]", "—", "— (Buffer reservado)", "—", "Demais posições do array no DB2 (não transmitidas quando MB_DATA_LEN = 1).", "—"],
        ],
        center_cols=[2],
        code_cols=[1, 3, 4],
    )
    auto_fit_columns(ws3, {1: 24, 2: 16, 3: 28, 4: 28, 5: 44, 6: 42})

    # =========================================================================
    # ABA 4: FRESADORA TRIAC (HR_TRIAC & HR_TRIAC_WRITE)
    # =========================================================================
    ws4 = wb.create_sheet("Fresadora_Triac")
    r = add_banner(ws4, 1, "FRESADORA CNC DENFORD TRIAC (LINUXCNC) — HR_TRIAC [0..11] E HR_TRIAC_WRITE [0..11]", 6)

    r = add_section_title(ws4, r + 1, "1. HR_TRIAC : Array[0..11] of Int (Offset 56.0) — Leitura da Triac (172.16.145.201:5020)", 6)
    r = add_table(
        ws4,
        r,
        ["Índice no MB_DB", "End. Modbus", "Variável (Python / Triac)", "Tipo / Escala", "Origem na Triac", "Descrição Funcional"],
        [
            ["HR_TRIAC[0]", "40001 (HR 1)", "Status Geral W1", "Int / Bitmask (16 bits)", "HAL (custom_modbus.hal)", "Palavra de 16 bits com sensores físicos da fresadora e bit de programa em execução. Ver detalhamento abaixo."],
            ["HR_TRIAC[1]", "40002 (HR 2)", "RPM Real Medido", "Int / Decimal (RPM)", "Tacômetro / HAL", "Rotação real medida no fuso da fresadora."],
            ["HR_TRIAC[2]", "40003 (HR 3)", "Estado do Spindle", "Int (0 ou 1)", "linuxcnc.stat", "Informa se o fuso está ligado (1) ou desligado (0)."],
            ["HR_TRIAC[3]", "40004 (HR 4)", "Ferramenta no Carrossel (W4)", "Int (1..8)", "HAL", "Número da ferramenta atualmente posicionada no carrossel."],
            ["HR_TRIAC[4]", "40005 (HR 5)", "Eco de Comando (W5)", "Int / Bitmask", "wsum.0.offset", "Valor do comando atualmente em execução no somador pneumático."],
            ["HR_TRIAC[5]", "40006 (HR 6)", "Ferramenta Alvo (W6)", "Int (1..8)", "Memória servidor", "Ferramenta selecionada para a próxima troca automática."],
            ["HR_TRIAC[6]", "40007 (HR 7)", "Setpoint de Rotação (RPM)", "Int / Decimal (RPM)", "Memória servidor", "Velocidade alvo configurada para o fuso (ex: 1000, 2500, 3500 RPM)."],
            ["HR_TRIAC[7]", "40008 (HR 8)", "Segurança / E-Stop (W8)", "Int (0 ou 1)", "iocontrol.0.user-enable-out", "Estado da emergência: 0 = Circuito de Emergência OK; 1 = Emergência atuada."],
            ["HR_TRIAC[8..11]", "40009..40012", "— (Reservado)", "Int (fixo 0)", "—", "Posições livres no array do DB2 (não lidas quando MB_DATA_LEN = 8)."],
        ],
        center_cols=[2, 4],
        code_cols=[1, 2, 3, 5],
    )

    r = add_section_title(ws4, r, "2. Detalhamento Bit a Bit — HR_TRIAC[0] (Status Geral W1 / 40001)", 6)
    r = add_table(
        ws4,
        r,
        ["Bit (Slice TIA)", "Peso Decimal", "Tag / Sinal HAL", "Significado Físico na Triac (quando = 1)", "Condição quando = 0", "Uso no Ladder (TIA Portal)"],
        [
            ["HR_TRIAC[0].%X0", "1", "sts-port-aberta", "Porta da fresadora aberta.", "Porta não está aberta.", "Libera entrada do robô ABB na fresadora."],
            ["HR_TRIAC[0].%X1", "2", "sts-porta-fechada", "Porta da fresadora fechada.", "Porta aberta / intermediária.", "Intertravamento de segurança para usinar."],
            ["HR_TRIAC[0].%X2", "4", "sts-morca-abert", "Morsa pneumática aberta.", "Morsa fechada / intermediária.", "Feedback de abertura da morsa."],
            ["HR_TRIAC[0].%X3", "8", "sts-morca-fechada", "Morsa pneumática fechada.", "Morsa aberta / intermediária.", "Feedback de fixação da peça na morsa."],
            ["HR_TRIAC[0].%X4", "16", "sts-carrossel-homed", "Carrossel de ferramentas referenciado.", "Carrossel não referenciado.", "Diagnóstico do trocador de ferramentas."],
            ["HR_TRIAC[0].%X5", "32", "sts-carrossel-pronto", "Carrossel pronto / posicionado.", "Carrossel em transição.", "Prontidão do trocador."],
            ["HR_TRIAC[0].%X6", "64", "sts-carrossel-mov", "Carrossel em movimento de giro.", "Carrossel parado.", "Intertravamento de movimento do carrossel."],
            ["HR_TRIAC[0].%X7", "128", "sts-maquina-pronta", "Máquina pronta para operar.", "Máquina não pronta / alarme.", "Prontidão geral da Triac."],
            ["HR_TRIAC[0].%X8", "256", "sts-sensor-ferramenta", "Sensor de presença de ferramenta acionado.", "Sem ferramenta detectada.", "Monitoramento do spindle."],
            ["HR_TRIAC[0].%X9", "512", "sts-trocador-ocupado", "Trocador automático de ferramentas em ciclo.", "Trocador ocioso.", "Evita comandos concorrentes."],
            ["HR_TRIAC[0].%X10", "1024", "sts-falha-geral", "Alarme / falha geral ativa.", "Sem falha geral.", "Supervisão de alarmes."],
            ["HR_TRIAC[0].%X11", "2048", "sts-iniciar-processo", "Sinalização de início de ciclo (legado).", "Inativo.", "Compatibilidade legado."],
            ["HR_TRIAC[0].%X12", "4096", "prog_running", "Usinagem em andamento (G-code rodando).", "Programa parado ou M30 concluído.", "Selo Fresadora_Em_Execucao (%M21.6) na Network 10."],
            ["HR_TRIAC[0].%X13..%X15", "8192..32768", "— (Reservado)", "—", "Sempre 0", "Bits reservados não utilizados."],
        ],
        center_cols=[2],
        code_cols=[1, 3],
    )

    r = add_section_title(ws4, r, "3. HR_TRIAC_WRITE : Array[0..11] of Int (Offset 80.0) — Escrita de Comandos (HR 5 / 40006)", 6)
    r = add_table(
        ws4,
        r,
        ["Bit (Slice TIA)", "Peso Decimal", "Ação Executada na Triac", "Duração Automática do Pulso", "Mecanismo no Servidor Python", "Observação / Tag no Ladder"],
        [
            ["HR_TRIAC_WRITE[0].%X0", "1", "Abrir Porta", "2,0 s", "wsum.0.offset + pulse_lock", "Out_Fresa_AbrePorta (porta com desabilitação física na bancada)."],
            ["HR_TRIAC_WRITE[0].%X1", "2", "Fechar Porta", "2,0 s", "wsum.0.offset + pulse_lock", "Out_Fresa_FechaPorta."],
            ["HR_TRIAC_WRITE[0].%X2", "4", "Abrir Morsa Pneumática", "4,5 s", "wsum.0.offset + pulse_lock", "Out_Fresa_AbreMorsa (validado fisicamente em bancada)."],
            ["HR_TRIAC_WRITE[0].%X3", "8", "Fechar Morsa Pneumática", "4,5 s", "wsum.0.offset + pulse_lock", "Out_Fresa_FechaMorsa (validado fisicamente em bancada)."],
            ["HR_TRIAC_WRITE[0].%X4", "16", "Limpeza Pneumática (Ar)", "1,5 s", "wsum.0.offset + pulse_lock", "Jato de ar para limpeza de cavacos."],
            ["HR_TRIAC_WRITE[0].%X5", "32", "Troca de Ferramenta", "1,5 s", "wsum.0.offset + pulse_lock", "Aciona troca para a ferramenta configurada em HR 6."],
            ["HR_TRIAC_WRITE[0].%X6", "64", "Referenciar Carrossel (Home)", "1,5 s", "wsum.0.offset + pulse_lock", "Referenciamento do trocador automático."],
            ["HR_TRIAC_WRITE[0].%X7", "128", "Reset de Falhas", "1,0 s", "wsum.0.offset + pulse_lock", "Limpa falhas ativas do sistema."],
            ["HR_TRIAC_WRITE[0].%X8", "256", "Start Usinagem G-Code (AUTO_RUN)", "Pulso (TP no CLP)", "linuxcnc.command (MODE_AUTO + AUTO_RUN)", "Out_LinuxCNC_Fresamento_Start via pulso TP (evita disparo contínuo)."],
            ["HR_TRIAC_WRITE[0].%X9..%X15", "512..32768", "— (Reservado)", "—", "—", "Bits reservados (não utilizados)."],
            ["HR_TRIAC_WRITE[1..11]", "—", "— (Buffer reservado)", "—", "—", "Demais posições do array no DB2 (não transmitidas quando MB_DATA_LEN = 1)."],
        ],
        center_cols=[2, 4],
        code_cols=[1, 5],
    )
    auto_fit_columns(ws4, {1: 24, 2: 16, 3: 30, 4: 26, 5: 36, 6: 46})

    # =========================================================================
    # ABA 5: VISÃO COMPUTACIONAL / INSPEÇÃO (HR_INSP & COILS)
    # =========================================================================
    ws5 = wb.create_sheet("Visao_Inspecao")
    r = add_banner(ws5, 1, "SISTEMA DE VISÃO COMPUTACIONAL (OPENCV) — HR_INSP [0..1] E COILS DE COMANDO", 6)

    r = add_section_title(ws5, r + 1, "1. HR_INSP : Array[0..1] of Int (Offset 52.0) — Leitura da Bancada de Inspeção (172.16.144.187:1502)", 6)
    r = add_table(
        ws5,
        r,
        ["Índice no MB_DB", "End. Modbus", "Variável (Python)", "Valores Possíveis", "Significado de Cada Valor", "Uso no Ladder (TIA Portal)"],
        [
            ["HR_INSP[0]", "40001 (HR0)", "estado (FlowState)", "1, 2, 3, 4, 5, 6, 99", "1 = AGUARDANDO_TORNO\n2 = INSPECIONANDO_TORNO\n3 = RESULTADO_TORNO\n4 = AGUARDANDO_FRESA\n5 = INSPECIONANDO_FRESA\n6 = RESULTADO_FRESA\n99 = FALHA", "Monitoramento do estado atual da estação de visão computacional."],
            ["HR_INSP[1]", "40002 (HR1)", "resultado", "0, 1, 2", "0 = Sem resultado / Em espera\n1 = Peça Aprovada (OK)\n2 = Peça Reprovada (NOK)", "Em M9 (Inspeção 1): 1 -> OK1 (%M11.7 -> M13_1); 2 -> NOK1 (%M12.0 -> M10).\nEm M18 (Inspeção 2): 1 -> OK2 (%M12.1 -> M21); 2 -> NOK2 (%M12.2 -> M19)."],
        ],
        center_cols=[2, 4],
        code_cols=[1, 2, 3],
    )

    r = add_section_title(ws5, r, "2. Complemento: Coils de Comando Escritas pelo CLP para o Sistema de Visão (Network 6 / Addr 1 / Len 4)", 6)
    r = add_table(
        ws5,
        r,
        ["Endereço Coil", "Nome no Servidor Python", "Direção", "Gatilho no Ladder (TIA Portal)", "Condição de Disparo", "Função na Estação de Visão"],
        [
            ["Coil 0 (Addr 1)", "inspecao_torno", "CLP -> Python", "Out_OpenCV_Trigger_Insp1 (%M15.1)", "M9 AND Robo_Em_Home_DO10_2", "Dispara captura e inspeção dimensional lateral (pós-torno)."],
            ["Coil 1 (Addr 2)", "peca_removida", "CLP -> Python", "Out_OpenCV_Peca_Removida (%M21.1)", "M10 OR M13_1 OR M19 OR M21", "Informa à visão que o robô retirou a peça da bancada de inspeção."],
            ["Coil 2 (Addr 3)", "inspecao_fresa", "CLP -> Python", "Out_OpenCV_Trigger_Insp2 (%M15.2)", "M18 AND Robo_Em_Home_DO10_2", "Dispara captura e inspeção superior dos 4 furos (pós-fresa)."],
            ["Coil 3 (Addr 4)", "reset_falha", "CLP -> Python", "Botao_Reset_Rearme", "Rearme do circuito de segurança", "Reseta eventual estado FALHA (99) na máquina de estados da visão."],
        ],
        center_cols=[1, 3],
        code_cols=[1, 2, 4, 5],
    )
    auto_fit_columns(ws5, {1: 20, 2: 24, 3: 20, 4: 34, 5: 42, 6: 54})

    os.makedirs(os.path.dirname(OUTPUT_XLSX), exist_ok=True)
    wb.save(OUTPUT_XLSX)
    print(f"Planilha gerada com sucesso em: {OUTPUT_XLSX}")


if __name__ == "__main__":
    build_workbook()
