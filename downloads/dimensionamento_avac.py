import math
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XLSX_OUT = os.path.join(BASE_DIR, "planilha_dimensionamento_avac.xlsx")
PNG_OUT = os.path.join(BASE_DIR, "preview_dimensionamento_avac.png")

RHO_AR = 1.185       # kg/m3
CP_AR = 1.006        # kJ/(kg.K)
DT_INSUFL = 9.5      # K (24 C ambiente - 14.5 C insuflamento)
RHO_AGUA = 999.7     # kg/m3
CP_AGUA = 4.186      # kJ/(kg.K)
DT_AGUA = 5.0        # K (7 C ida / 12 C retorno)
NU_AGUA = 1.307e-6   # m2/s (10 C)
G = 9.81


def colebrook_white(re: float, eps_d: float) -> float:
    if re < 2300:
        return 64.0 / max(re, 1.0)
    f = 0.02
    for _ in range(40):
        rhs = -2.0 * math.log10(eps_d / 3.7 + 2.51 / (re * math.sqrt(f)))
        f_new = 1.0 / (rhs ** 2)
        if abs(f_new - f) < 1e-8:
            return f_new
        f = f_new
    return f


def diam_eq_huebscher(a_mm: float, b_mm: float) -> float:
    return 1.30 * ((a_mm * b_mm) ** 0.625) / ((a_mm + b_mm) ** 0.25)


def calcular_zonas() -> pd.DataFrame:
    # Edifício comercial no Rio de Janeiro (35 C TBS / 25.5 C TBU - ABNT NBR 16401-1:2024)
    zonas = [
        ("Z01 - Recepção e Lobby", 185, 28, 8900, 2220, 2600, 2100, 1820, 7400, 6200),
        ("Z02 - Open Space Norte", 420, 52, 18400, 4620, 9360, 3900, 3120, 11800, 9800),
        ("Z03 - Open Space Sul", 390, 48, 12900, 4290, 8640, 3600, 2880, 10900, 9050),
        ("Z04 - Salas de Reunião", 145, 32, 5400, 1740, 2400, 2400, 1920, 7250, 6020),
        ("Z05 - Diretoria e Salas", 160, 14, 6800, 1760, 2800, 1050, 840, 3800, 3150),
        ("Z06 - Sala Técnica / TI", 55, 2, 1650, 660, 12500, 150, 120, 950, 780),
        ("Z07 - Auditório", 210, 75, 6200, 2520, 3200, 5625, 4500, 15600, 12950),
    ]
    rows = []
    for nome, area, pessoas, q_env, q_ilum, q_eq, q_oc_s, q_oc_l, q_ae_s, q_ae_l in zonas:
        q_sens_w = q_env + q_ilum + q_eq + q_oc_s + q_ae_s
        q_lat_w = q_oc_l + q_ae_l
        q_tot_kw = (q_sens_w + q_lat_w) / 1000.0
        q_tr = q_tot_kw / 3.517
        q_sens_amb_kw = (q_env + q_ilum + q_eq + q_oc_s) / 1000.0
        vazao_m3h = (q_sens_amb_kw / (RHO_AR * CP_AR * DT_INSUFL)) * 3600.0
        vazao_agua_ls = q_tot_kw / (RHO_AGUA * CP_AGUA * DT_AGUA / 1000.0)
        rows.append({
            "zona": nome, "area_m2": area, "pessoas": pessoas,
            "q_env_w": q_env, "q_ilum_w": q_ilum, "q_eq_w": q_eq,
            "q_oc_sens_w": q_oc_s, "q_oc_lat_w": q_oc_l,
            "q_ae_sens_w": q_ae_s, "q_ae_lat_w": q_ae_l,
            "q_sens_kw": round(q_sens_w / 1000.0, 2),
            "q_lat_kw": round(q_lat_w / 1000.0, 2),
            "q_total_kw": round(q_tot_kw, 2),
            "q_tr": round(q_tr, 2),
            "vazao_ar_m3h": round(vazao_m3h, 0),
            "vazao_agua_ls": round(vazao_agua_ls, 3),
        })
    return pd.DataFrame(rows)


def dimensionar_duto_perda_constante(q_m3h: float, dp_alvo_pa_m: float = 0.60,
                                     v_max_ms: float = 7.5, alt_max_mm: int = 600):
    """Dimensiona duto retangular comercial (múltiplos de 50 mm) pelo método da perda
    de carga constante (ASHRAE Handbook—Fundamentals 2025 / ABNT NBR 16401-1:2024), combinando Colebrook-White e Huebscher."""
    q_m3s = q_m3h / 3600.0
    # 1) Diâmetro circular equivalente necessário para dP/L = dp_alvo (bisseção)
    lo, hi = 0.10, 2.50
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        v = q_m3s / (math.pi * mid ** 2 / 4.0)
        re = v * mid / 1.56e-5
        f = colebrook_white(re, 0.00015 / mid)
        dp = f * (1.0 / mid) * (RHO_AR * v ** 2) / 2.0
        if dp > dp_alvo_pa_m:
            lo = mid
        else:
            hi = mid
    deq_req_mm = 0.5 * (lo + hi) * 1000.0

    # 2) Seleção de seção retangular comercial (múltiplos de 50 mm, razão de aspecto <= 3.5)
    melhor = None
    for alt in range(200, alt_max_mm + 1, 50):
        for larg in range(alt, int(alt * 3.5) + 1, 50):
            deq = diam_eq_huebscher(larg, alt)
            area = (larg / 1000.0) * (alt / 1000.0)
            vel = q_m3s / area
            deq_m = deq / 1000.0
            re = vel * deq_m / 1.56e-5
            f = colebrook_white(re, 0.00015 / deq_m)
            dp = f * (1.0 / deq_m) * (RHO_AR * vel ** 2) / 2.0
            if vel <= v_max_ms and dp <= dp_alvo_pa_m * 1.12 and deq >= deq_req_mm * 0.96:
                score = abs(dp - dp_alvo_pa_m) + 0.00015 * (larg * alt / 1e4)
                if melhor is None or score < melhor[0]:
                    melhor = (score, larg, alt, deq, vel, dp)
    _, larg, alt, deq, vel, dp = melhor
    return larg, alt, deq, vel, dp


def calcular_dutos(df_z: pd.DataFrame) -> pd.DataFrame:
    # Divisão de vazão justificada pelas zonas atendidas (T1 + T2 + T6 = 100% da vazão total):
    #   T1 (Ala Norte / Escritórios): Z02 + Z04 + Z05
    #   T2 (Ala Sul / Público):       Z01 + Z03 + Z07
    #   T6 (Dedicado TI):             Z06
    q_t1 = float(df_z.loc[[1, 3, 4], "vazao_ar_m3h"].sum())
    q_t2 = float(df_z.loc[[0, 2, 6], "vazao_ar_m3h"].sum())
    trechos_spec = [
        ("T1 - Tronco Ala Norte (Z02+Z04+Z05)", q_t1, 18.0, 7.5, 600),
        ("T2 - Tronco Ala Sul (Z01+Z03+Z07)", q_t2, 20.0, 7.5, 600),
        ("T3 - Ramal Open Space Norte (Z02)", float(df_z.loc[1, "vazao_ar_m3h"]), 24.0, 6.5, 500),
        ("T4 - Ramal Open Space Sul (Z03)", float(df_z.loc[2, "vazao_ar_m3h"]), 22.0, 6.5, 500),
        ("T5 - Ramal Auditório (Z07)", float(df_z.loc[6, "vazao_ar_m3h"]), 19.0, 5.5, 450),
        ("T6 - Ramal Sala Técnica / TI (Z06)", float(df_z.loc[5, "vazao_ar_m3h"]), 12.0, 5.5, 400),
    ]
    rows = []
    for nome, q_m3h, comp, v_lim, h_max in trechos_spec:
        larg, alt, deq_mm, vel, dp_m = dimensionar_duto_perda_constante(
            q_m3h, dp_alvo_pa_m=0.60, v_max_ms=v_lim, alt_max_mm=h_max
        )
        dp_tot = dp_m * comp
        rows.append({
            "trecho": nome, "vazao_m3h": round(q_m3h, 0), "largura_mm": larg, "altura_mm": alt,
            "comp_m": comp, "diam_eq_mm": round(deq_mm, 1), "vel_ms": round(vel, 2),
            "dp_pa_m": round(dp_m, 2), "dp_trecho_pa": round(dp_tot, 1)
        })
    return pd.DataFrame(rows)


def calcular_agua_gelada(df_z: pd.DataFrame) -> pd.DataFrame:
    q_tot_ls = float(df_z["vazao_agua_ls"].sum())
    trechos = [
        ("CAG-01 - Barrilete Chiller/Bomba", q_tot_ls, 102.3, 14.0, 6.2),
        ("CAG-02 - Prumada Principal Ida/Volta", q_tot_ls, 102.3, 46.0, 4.8),
        ("CAG-03 - Ramal Pavimento Tipo", q_tot_ls * 0.65, 77.9, 32.0, 3.6),
        ("CAG-04 - Sub-ramal Fancoil Crítico", float(df_z.loc[1, "vazao_agua_ls"]), 52.5, 22.0, 5.4),
    ]
    rows = []
    for nome, q_ls, d_mm, comp_m, k_loc in trechos:
        q_m3s = q_ls / 1000.0
        d_m = d_mm / 1000.0
        area = math.pi * (d_m ** 2) / 4.0
        vel = q_m3s / area
        re = vel * d_m / NU_AGUA
        f = colebrook_white(re, 0.000046 / d_m)
        hf_dist = f * (comp_m / d_m) * (vel ** 2) / (2 * G)
        hf_loc = k_loc * (vel ** 2) / (2 * G)
        rows.append({
            "trecho": nome, "vazao_ls": round(q_ls, 3), "dn_int_mm": d_mm, "comp_m": comp_m,
            "k_singular": k_loc, "vel_ms": round(vel, 2), "reynolds": int(round(re)),
            "f_colebrook": round(f, 5), "hf_dist_mca": round(hf_dist, 3),
            "hf_loc_mca": round(hf_loc, 3), "hf_total_mca": round(hf_dist + hf_loc, 3),
        })
    return pd.DataFrame(rows)


def exportar_excel(df_z: pd.DataFrame, df_d: pd.DataFrame, df_h: pd.DataFrame, path: str) -> None:
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Dimensionamento Térmico e Hidráulico AVAC - ABNT NBR 16401-1:2024"

    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    tot_fill = PatternFill("solid", fgColor="DBEAFE")
    alt_fill = PatternFill("solid", fgColor="F8FAFC")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws1 = wb.active
    ws1.title = "Carga_Termica"
    h1 = [
        "Zona", "Área (m2)", "Ocupantes", "Envolvente (W)", "Iluminação (W)", "Equipamentos (W)",
        "Ocup. Sens (W)", "Ocup. Lat (W)", "Ar Ext. Sens (W)", "Ar Ext. Lat (W)",
        "Carga Sensível (kW)", "Carga Latente (kW)", "Carga Total (kW)", "Carga (TR)",
        "W/m2", "Vazão Ar (m3/h)", "Vazão Água Gelada (L/s)"
    ]
    ws1.append(h1)
    for c in range(1, len(h1) + 1):
        cell = ws1.cell(1, c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = border

    nz = len(df_z)
    for idx, r in df_z.iterrows():
        rn = idx + 2
        ws1.append([
            r["zona"], r["area_m2"], r["pessoas"], r["q_env_w"], r["q_ilum_w"], r["q_eq_w"],
            r["q_oc_sens_w"], r["q_oc_lat_w"], r["q_ae_sens_w"], r["q_ae_lat_w"],
            f"=(D{rn}+E{rn}+F{rn}+G{rn}+I{rn})/1000",
            f"=(H{rn}+J{rn})/1000",
            f"=K{rn}+L{rn}",
            f"=M{rn}/3.517",
            f"=(M{rn}*1000)/B{rn}",
            f"=((D{rn}+E{rn}+F{rn}+G{rn})/1000)/(1.185*1.006*9.5)*3600",
            f"=M{rn}/(0.9997*4.186*5)"
        ])
        for c in range(1, len(h1) + 1):
            cell = ws1.cell(rn, c)
            cell.font = reg_font
            cell.border = border
            cell.alignment = Alignment(horizontal="left" if c == 1 else "right")
            if idx % 2 == 1:
                cell.fill = alt_fill
        for c in (11, 12, 13, 14):
            ws1.cell(rn, c).number_format = "0.00"
        ws1.cell(rn, 15).number_format = "0.0"
        ws1.cell(rn, 16).number_format = "#,##0"
        ws1.cell(rn, 17).number_format = "0.000"

    tr_row = nz + 2
    ws1.cell(tr_row, 1, "TOTAL EDIFICAÇÃO")
    for c in range(2, 18):
        col_l = get_column_letter(c)
        if c == 15:
            ws1.cell(tr_row, c, f"=(M{tr_row}*1000)/B{tr_row}")
            ws1.cell(tr_row, c).number_format = "0.0"
        else:
            ws1.cell(tr_row, c, f"=SUM({col_l}2:{col_l}{nz+1})")
            if c in (11, 12, 13, 14):
                ws1.cell(tr_row, c).number_format = "0.00"
            elif c == 16:
                ws1.cell(tr_row, c).number_format = "#,##0"
            elif c == 17:
                ws1.cell(tr_row, c).number_format = "0.000"
    for c in range(1, 18):
        cell = ws1.cell(tr_row, c)
        cell.fill = tot_fill
        cell.font = bold_font
        cell.border = border

    ws2 = wb.create_sheet("Rede_Dutos")
    h2 = ["Trecho", "Vazão (m3/h)", "Largura (mm)", "Altura (mm)", "Comp. (m)",
          "Diam. Eq. Huebscher (mm)", "Velocidade (m/s)", "dP unit. (Pa/m)", "dP Trecho (Pa)"]
    ws2.append(h2)
    for c in range(1, len(h2) + 1):
        ws2.cell(1, c).fill = hdr_fill
        ws2.cell(1, c).font = hdr_font
        ws2.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws2.cell(1, c).border = border
    for idx, r in df_d.iterrows():
        rn = idx + 2
        ws2.append([
            r["trecho"], r["vazao_m3h"], r["largura_mm"], r["altura_mm"], r["comp_m"],
            f"=1.3*((C{rn}*D{rn})^0.625)/((C{rn}+D{rn})^0.25)",
            f"=(B{rn}/3600)/((C{rn}/1000)*(D{rn}/1000))",
            r["dp_pa_m"], f"=H{rn}*E{rn}"
        ])
        for c in range(1, len(h2) + 1):
            cell = ws2.cell(rn, c)
            cell.font = reg_font
            cell.border = border
        ws2.cell(rn, 6).number_format = "0.0"
        ws2.cell(rn, 7).number_format = "0.00"
        ws2.cell(rn, 9).number_format = "0.0"

    ws3 = wb.create_sheet("Rede_Agua_Gelada")
    h3 = ["Trecho", "Vazão (L/s)", "DN Int (mm)", "Comp. (m)", "Soma K",
          "Velocidade (m/s)", "Reynolds", "f (Colebrook)", "hf Dist. (m.c.a.)",
          "hf Loc. (m.c.a.)", "hf Total (m.c.a.)"]
    ws3.append(h3)
    for c in range(1, len(h3) + 1):
        ws3.cell(1, c).fill = hdr_fill
        ws3.cell(1, c).font = hdr_font
        ws3.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws3.cell(1, c).border = border
    nh = len(df_h)
    for idx, r in df_h.iterrows():
        rn = idx + 2
        ws3.append([
            r["trecho"], r["vazao_ls"], r["dn_int_mm"], r["comp_m"], r["k_singular"],
            f"=(B{rn}/1000)/(PI()*((C{rn}/1000)^2)/4)",
            f"=F{rn}*(C{rn}/1000)/0.000001307",
            r["f_colebrook"],
            f"=H{rn}*(D{rn}/(C{rn}/1000))*(F{rn}^2)/(2*9.81)",
            f"=E{rn}*(F{rn}^2)/(2*9.81)",
            f"=I{rn}+J{rn}"
        ])
        for c in range(1, len(h3) + 1):
            ws3.cell(rn, c).font = reg_font
            ws3.cell(rn, c).border = border
        ws3.cell(rn, 6).number_format = "0.00"
        ws3.cell(rn, 7).number_format = "#,##0"
        ws3.cell(rn, 8).number_format = "0.00000"
        for c in (9, 10, 11):
            ws3.cell(rn, c).number_format = "0.000"

    eq_row = nh + 3
    ws3.cell(eq_row, 1, "Perda de Carga Tubulação Crítica (m.c.a.)").font = bold_font
    ws3.cell(eq_row, 11, f"=SUM(K2:K{nh+1})").number_format = "0.00"
    ws3.cell(eq_row + 1, 1, "Evaporador Chiller + Serpentina + Válvula (m.c.a.)").font = reg_font
    ws3.cell(eq_row + 1, 11, 11.40).number_format = "0.00"
    ws3.cell(eq_row + 2, 1, "AMT de Projeto com Margem 10% (m.c.a.)").font = bold_font
    ws3.cell(eq_row + 2, 11, f"=(K{eq_row}+K{eq_row+1})*1.10").number_format = "0.00"
    ws3.cell(eq_row + 2, 11).fill = tot_fill
    ws3.cell(eq_row + 2, 11).font = bold_font

    ws4 = wb.create_sheet("Selecao_Equipamentos")
    ws4.append(["Equipamento", "Especificação Selecionada", "Capacidade / Ponto de Trabalho", "Observação"])
    for c in range(1, 5):
        ws4.cell(1, c).fill = hdr_fill
        ws4.cell(1, c).font = hdr_font
    ws4.append(["Chiller Condensação a Ar", "2x Chiller Parafuso Inverter (2x60%)", "=Carga_Termica!N9*1.10", "TR totais com margem de segurança 10%"])
    ws4.append(["Bombas Água Gelada (BAG)", "2x Bomba Centrífuga Monobloco (1 op + 1 res)", "=Carga_Termica!Q9", "Vazão nominal em L/s com inversor de frequência"])
    ws4.append(["Altura Manométrica Bomba", "Ponto de operação no circuito crítico", "=Rede_Agua_Gelada!K9", "AMT em m.c.a. incluindo equipamentos e margem"])
    ws4.append(["Climatizadores / Fancoils", "7 climatizadores zonais com válvula 2 vias proporcional", "=Carga_Termica!P9", "Vazão total de insuflamento em m3/h"])

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 12), 44)

    wb.save(path)


def numero_br(valor, casas=1, milhares=False):
    if milhares:
        texto = f"{valor:,.{casas}f}"
    else:
        texto = f"{valor:.{casas}f}"
    return texto.translate(str.maketrans({",": ".", ".": ","}))


def gerar_grafico(df_z: pd.DataFrame, df_h: pd.DataFrame, path: str) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8.6), dpi=120, facecolor="#f8fafc",
                                   gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.24})
    fig.subplots_adjust(left=0.14, right=0.95, top=0.84, bottom=0.11)

    df_plot = df_z.sort_values("q_total_kw", ascending=True)
    y = np.arange(len(df_plot))
    ax1.set_facecolor("#ffffff")
    ax1.barh(y, df_plot["q_sens_kw"], color="#1e3a5f", height=0.58, label="Carga Sensível (kW)")
    ax1.barh(y, df_plot["q_lat_kw"], left=df_plot["q_sens_kw"], color="#0d9488", height=0.58, label="Carga Latente (kW)")
    for i, (_, r) in enumerate(df_plot.iterrows()):
        ax1.text(r["q_total_kw"] + 0.9, i, f"{numero_br(r['q_total_kw'])} kW ({numero_br(r['q_tr'])} TR)",
                 va="center", fontsize=8.8, color="#0f172a", fontweight="bold")
    ax1.set_yticks(y)
    ax1.set_yticklabels(df_plot["zona"], fontsize=9.2, color="#1e293b")
    ax1.set_xlabel("Carga Térmica (kW)", fontsize=10, color="#334155")
    ax1.set_title("Distribuição de Carga Térmica por Zona", fontsize=12, fontweight="bold", color="#0f172a", loc="left", pad=10)
    ax1.set_xlim(0, df_plot["q_total_kw"].max() * 1.28)
    ax1.grid(axis="x", color="#e2e8f0", linestyle="--", linewidth=0.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=9, loc="lower right")

    q_nom = float(df_z["vazao_agua_ls"].sum())
    hf_tub = float(df_h["hf_total_mca"].sum())
    amt_proj = (hf_tub + 11.40) * 1.10
    k_sys = amt_proj / (q_nom ** 2)

    q_grid = np.linspace(0, q_nom * 1.45, 200)
    h_sys = k_sys * (q_grid ** 2)

    h0 = amt_proj * 1.32
    a_pump = (h0 - amt_proj) / (q_nom ** 2)
    h_pump_60 = np.clip(h0 - a_pump * (q_grid ** 2), 0, None)
    ratio = 0.80
    h_pump_48 = np.clip(h0 * (ratio ** 2) - a_pump * (q_grid ** 2), 0, None)

    ax2.set_facecolor("#ffffff")
    ax2.plot(q_grid, h_sys, color="#b45309", lw=2.3, label="Curva do Sistema (Darcy-Weisbach)")
    ax2.plot(q_grid, h_pump_60, color="#1d4ed8", lw=2.3, label="Curva Bomba 60 Hz (Nominal)")
    ax2.plot(q_grid, h_pump_48, color="#60a5fa", lw=1.7, ls="--", label="Curva Bomba 48 Hz (Inversor)")
    ax2.scatter([q_nom], [amt_proj], color="#dc2626", s=70, zorder=5, label=f"Ponto de Trabalho ({numero_br(q_nom, 2)} L/s | {numero_br(amt_proj)} m.c.a.)")
    ax2.axvline(q_nom, color="#94a3b8", lw=0.9, ls=":")
    ax2.axhline(amt_proj, color="#94a3b8", lw=0.9, ls=":")
    ax2.set_xlim(0, q_nom * 1.40)
    ax2.set_ylim(0, h0 * 1.12)
    ax2.set_xlabel("Vazão de Água Gelada (L/s)", fontsize=10, color="#334155")
    ax2.set_ylabel("Altura Manométrica Total — AMT (m.c.a.)", fontsize=10, color="#334155")
    ax2.set_title("Curva do Sistema vs Bomba de Água Gelada (7/12 °C)", fontsize=12, fontweight="bold", color="#0f172a", loc="left", pad=10)
    ax2.grid(True, color="#e2e8f0", linestyle="--", linewidth=0.8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.8, loc="upper right")

    tot_kw = df_z["q_total_kw"].sum()
    tot_tr = df_z["q_tr"].sum()
    tot_ar = df_z["vazao_ar_m3h"].sum()
    fig.suptitle("Dimensionamento de Dutos e Circuitos de Água Gelada (AVAC) — ASHRAE Handbook—Fundamentals 2025 / ABNT NBR 16401-1:2024 e 16401-3:2008",
                 fontsize=12.5, fontweight="bold", color="#0f172a", x=0.04, ha="left", y=0.955)
    fig.text(0.04, 0.908,
             f"Área climatizada: {numero_br(int(df_z['area_m2'].sum()), 0, milhares=True)} m²  |  Carga total: {numero_br(tot_kw)} kW ({numero_br(tot_tr)} TR)  |  "
             f"Insuflamento: {numero_br(tot_ar, 0, milhares=True)} m³/h  |  CAG: {numero_br(q_nom, 2)} L/s @ {numero_br(amt_proj)} m.c.a.",
             fontsize=9.8, color="#475569")

    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    df_z = calcular_zonas()
    df_d = calcular_dutos(df_z)
    df_h = calcular_agua_gelada(df_z)
    exportar_excel(df_z, df_d, df_h, XLSX_OUT)
    gerar_grafico(df_z, df_h, PNG_OUT)

    amt = (df_h["hf_total_mca"].sum() + 11.40) * 1.10
    print(f"Carga total: {df_z['q_total_kw'].sum():.2f} kW ({df_z['q_tr'].sum():.2f} TR)")
    print(f"Vazão ar total: {df_z['vazao_ar_m3h'].sum():.0f} m3/h")
    print(f"Vazão água gelada: {df_z['vazao_agua_ls'].sum():.3f} L/s | AMT projeto: {amt:.2f} m.c.a.")
    print(f"Perda carga crítica tubulação: {df_h['hf_total_mca'].sum():.2f} m.c.a.")
