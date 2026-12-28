import math
import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_OUT = os.path.join(BASE_DIR, "medicoes_eixo_cnc.csv")
XLSX_OUT = os.path.join(BASE_DIR, "relatorio_cep_qualidade.xlsx")
PNG_OUT = os.path.join(BASE_DIR, "preview_cep_manufatura.png")

NOMINAL = 50.000
LSL = 49.950
USL = 50.050
# Constantes CEP para n = 5 amostras por subgrupo
A2 = 0.577
D3 = 0.000
D4 = 2.114
D2 = 2.326


def gerar_medicoes() -> pd.DataFrame:
    rng = np.random.default_rng(2026)
    rows = []
    maquinas = ["CNC-01", "CNC-02"]
    turnos = ["Turno A", "Turno B"]
    for sg in range(1, 26):
        maq = maquinas[0] if sg <= 13 else maquinas[1]
        turno = turnos[(sg - 1) % 2]
        # Leve desgaste de pastilha no subgrupo 18 e 23 (mantendo processo estavel na maior parte)
        drift = 0.019 if sg == 18 else (0.014 if sg == 23 else 0.002 * math.sin(sg / 3.0))
        amostras = rng.normal(NOMINAL + drift, 0.0105, 5)
        for idx, val in enumerate(amostras, start=1):
            rows.append({
                "subgrupo": sg,
                "amostra": idx,
                "maquina_cnc": maq,
                "turno": turno,
                "diametro_mm": round(float(val), 4),
            })
    df = pd.DataFrame(rows)
    df.to_csv(CSV_OUT, index=False)
    return df


def calcular_cep(df: pd.DataFrame):
    grp = df.groupby(["subgrupo", "maquina_cnc", "turno"])["diametro_mm"].agg(
        x_barra="mean",
        x_min="min",
        x_max="max",
    ).reset_index()
    grp["amplitude_r"] = grp["x_max"] - grp["x_min"]

    x_dupla = grp["x_barra"].mean()
    r_barra = grp["amplitude_r"].mean()
    ucl_x = x_dupla + A2 * r_barra
    lcl_x = x_dupla - A2 * r_barra
    ucl_r = D4 * r_barra
    lcl_r = D3 * r_barra

    sigma_within = r_barra / D2
    sigma_overall = df["diametro_mm"].std(ddof=1)

    cp = (USL - LSL) / (6.0 * sigma_within)
    cpk = min((USL - x_dupla) / (3.0 * sigma_within), (x_dupla - LSL) / (3.0 * sigma_within))
    pp = (USL - LSL) / (6.0 * sigma_overall)
    ppk = min((USL - x_dupla) / (3.0 * sigma_overall), (x_dupla - LSL) / (3.0 * sigma_overall))

    # Regras de Western Electric (Regra 1: fora de 3 sigma; Regra 4: 8 pontos consecutivos do mesmo lado)
    violacoes = []
    lado_seq = 0
    ult_lado = 0
    for _, r in grp.iterrows():
        v = []
        if r["x_barra"] > ucl_x or r["x_barra"] < lcl_x:
            v.append("R1 (>3s)")
        lado = 1 if r["x_barra"] >= x_dupla else -1
        lado_seq = lado_seq + 1 if lado == ult_lado else 1
        ult_lado = lado
        if lado_seq >= 8:
            v.append("R4 (8 seq)")
        if r["amplitude_r"] > ucl_r:
            v.append("R-Chart (>UCL)")
        violacoes.append(", ".join(v) if v else "OK")
    grp["status_cep"] = violacoes

    fora_spec = int(((df["diametro_mm"] < LSL) | (df["diametro_mm"] > USL)).sum())
    # PPM teorico (distribuicao normal)
    z_u = (USL - x_dupla) / sigma_overall
    z_l = (x_dupla - LSL) / sigma_overall
    p_def = 0.5 * math.erfc(z_u / math.sqrt(2)) + 0.5 * math.erfc(z_l / math.sqrt(2))
    ppm_est = p_def * 1e6

    stats = {
        "x_dupla": x_dupla, "r_barra": r_barra, "ucl_x": ucl_x, "lcl_x": lcl_x,
        "ucl_r": ucl_r, "lcl_r": lcl_r, "sigma_w": sigma_within, "sigma_o": sigma_overall,
        "cp": cp, "cpk": cpk, "pp": pp, "ppk": ppk, "fora_spec": fora_spec, "ppm_est": ppm_est,
    }
    return grp, stats


def exportar_excel(df: pd.DataFrame, grp: pd.DataFrame, stats: dict, path: str) -> None:
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Controle Estatistico de Processo (CEP) - Eixo CNC O50mm"

    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    kpi_fill = PatternFill("solid", fgColor="EFF6FF")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Aba 1: Subgrupos_CEP (25 subgrupos com 5 amostras lado a lado + formulas reais)
    ws = wb.active
    ws.title = "Subgrupos_CEP"
    headers = ["Subgrupo", "Maquina", "Turno", "X1", "X2", "X3", "X4", "X5", "X-barra", "Amplitude R", "Status"]
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        ws.cell(1, c).fill = hdr_fill
        ws.cell(1, c).font = hdr_font
        ws.cell(1, c).alignment = Alignment(horizontal="center")
        ws.cell(1, c).border = border

    piv = df.pivot(index=["subgrupo", "maquina_cnc", "turno"], columns="amostra", values="diametro_mm").reset_index()
    for idx, r in piv.iterrows():
        rn = idx + 2
        ws.append([
            int(r["subgrupo"]), r["maquina_cnc"], r["turno"],
            float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]),
            f"=AVERAGE(D{rn}:H{rn})",
            f"=MAX(D{rn}:H{rn})-MIN(D{rn}:H{rn})",
            f'=IF(OR(I{rn}>Resumo_Capabilidade!$B$8,I{rn}<Resumo_Capabilidade!$B$9,J{rn}>Resumo_Capabilidade!$B$10),"FORA CONTROLE","OK")'
        ])
        for c in range(1, len(headers) + 1):
            ws.cell(rn, c).font = reg_font
            ws.cell(rn, c).border = border
        for c in range(4, 11):
            ws.cell(rn, c).number_format = "0.0000"

    # Aba 2: Resumo_Capabilidade (tudo em formula)
    ws2 = wb.create_sheet("Resumo_Capabilidade")
    ws2.append(["Parametro CEP", "Valor", "Observacao"])
    for c in range(1, 4):
        ws2.cell(1, c).fill = hdr_fill
        ws2.cell(1, c).font = hdr_font
    linhas_kpi = [
        ("Nominal (mm)", NOMINAL, "Cota de projeto eixo precisao"),
        ("LSL (mm)", LSL, "Limite Inferior Especificacao"),
        ("USL (mm)", USL, "Limite Superior Especificacao"),
        ("Media Global X-barra-barra (mm)", "=AVERAGE(Subgrupos_CEP!I2:I26)", "Centro do processo"),
        ("Amplitude Media R-barra (mm)", "=AVERAGE(Subgrupos_CEP!J2:J26)", "Dispersao media subgrupos (n=5)"),
        ("Sigma Within (R-barra / d2)", "=B6/2.326", "d2 = 2.326 para n = 5"),
        ("UCL Carta X-barra (mm)", "=B5+0.577*B6", "A2 = 0.577"),
        ("LCL Carta X-barra (mm)", "=B5-0.577*B6", "A2 = 0.577"),
        ("UCL Carta R (mm)", "=2.114*B6", "D4 = 2.114"),
        ("Cp (Potencial)", "=(B4-B3)/(6*B7)", "Meta industrial >= 1.33"),
        ("Cpk (Efetivo)", "=MIN((B4-B5)/(3*B7),(B5-B3)/(3*B7))", "Meta industrial >= 1.33"),
        ("Sigma Overall (mm)", "=STDEV.S(Subgrupos_CEP!D2:H26)", "Desvio padrao global (125 amostras)"),
        ("Pp", "=(B4-B3)/(6*B13)", "Performance potencial"),
        ("Ppk", "=MIN((B4-B5)/(3*B13),(B5-B3)/(3*B13))", "Performance efetiva"),
    ]
    for idx, (nome, val, obs) in enumerate(linhas_kpi, start=2):
        ws2.append([nome, val, obs])
        ws2.cell(idx, 1).font = bold_font if nome.startswith(("Cp", "Pp")) else reg_font
        ws2.cell(idx, 2).font = bold_font if nome.startswith(("Cp", "Pp")) else reg_font
        ws2.cell(idx, 2).number_format = "0.00" if nome.startswith(("Cp", "Pp")) else "0.0000"
        if nome.startswith(("Cp", "Pp")):
            ws2.cell(idx, 1).fill = kpi_fill
            ws2.cell(idx, 2).fill = kpi_fill
        for c in range(1, 4):
            ws2.cell(idx, c).border = border

    # Aba 3: Fato_Medicoes_PBI
    ws3 = wb.create_sheet("Fato_Medicoes_PBI")
    ws3.append(list(df.columns))
    for c in range(1, len(df.columns) + 1):
        ws3.cell(1, c).fill = hdr_fill
        ws3.cell(1, c).font = hdr_font
    for r in df.itertuples(index=False):
        ws3.append(list(r))

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 11), 38)

    wb.save(path)


def gerar_grafico(df: pd.DataFrame, grp: pd.DataFrame, stats: dict, path: str) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(16, 8.8), dpi=120, facecolor="#ffffff")
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.35, 1.0], height_ratios=[1.05, 0.95],
                  wspace=0.22, hspace=0.34, left=0.07, right=0.96, top=0.86, bottom=0.09)

    # Carta X-barra
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("#fafbfd")
    ax1.plot(grp["subgrupo"], grp["x_barra"], color="#1d4ed8", lw=1.6, marker="o", ms=4.8, zorder=3)
    fora_x = grp[(grp["x_barra"] > stats["ucl_x"]) | (grp["x_barra"] < stats["lcl_x"])]
    if len(fora_x):
        ax1.scatter(fora_x["subgrupo"], fora_x["x_barra"], color="#dc2626", s=70, zorder=4, label="Fora de Controle (R1)")
    ax1.axhline(stats["x_dupla"], color="#15803d", lw=1.3, label=f"LC = {stats['x_dupla']:.4f}")
    ax1.axhline(stats["ucl_x"], color="#dc2626", lw=1.2, ls="--", label=f"UCL = {stats['ucl_x']:.4f}")
    ax1.axhline(stats["lcl_x"], color="#dc2626", lw=1.2, ls="--", label=f"LCL = {stats['lcl_x']:.4f}")
    ax1.set_title("Carta de Controle X-barra (Media dos Subgrupos, n = 5)", fontsize=11.2, fontweight="bold", color="#0f172a", loc="left", pad=6)
    ax1.set_ylabel("Diametro Medio (mm)", fontsize=9.5, color="#334155")
    ax1.grid(True, color="#e2e8f0", linestyle=":")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(fontsize=8.2, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", loc="upper left", ncol=2)

    # Carta R
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.set_facecolor("#fafbfd")
    ax2.plot(grp["subgrupo"], grp["amplitude_r"], color="#0f766e", lw=1.6, marker="s", ms=4.4, zorder=3)
    ax2.axhline(stats["r_barra"], color="#15803d", lw=1.3, label=f"R-barra = {stats['r_barra']:.4f}")
    ax2.axhline(stats["ucl_r"], color="#dc2626", lw=1.2, ls="--", label=f"UCL R = {stats['ucl_r']:.4f}")
    ax2.axhline(0, color="#64748b", lw=0.9, ls=":")
    ax2.set_title("Carta de Controle R (Amplitude dos Subgrupos)", fontsize=11.2, fontweight="bold", color="#0f172a", loc="left", pad=6)
    ax2.set_xlabel("Subgrupo (Lotes CNC-01: 1-13 | CNC-02: 14-25)", fontsize=9.5, color="#334155")
    ax2.set_ylabel("Amplitude R (mm)", fontsize=9.5, color="#334155")
    ax2.grid(True, color="#e2e8f0", linestyle=":")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(fontsize=8.4, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", loc="upper right")

    # Histograma de Capabilidade (coluna direita inteira)
    ax3 = fig.add_subplot(gs[:, 1])
    ax3.set_facecolor("#fafbfd")
    vals = df["diametro_mm"].to_numpy()
    ax3.hist(vals, bins=16, density=True, color="#93c5fd", edgecolor="#1e3a8a", alpha=0.78, label="Amostras (N = 125)")
    xg = np.linspace(LSL - 0.012, USL + 0.012, 240)
    pdf = (1.0 / (stats["sigma_o"] * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((xg - stats["x_dupla"]) / stats["sigma_o"]) ** 2)
    ax3.plot(xg, pdf, color="#1e3a8a", lw=2.2, label="Curva Normal Ajustada")
    ax3.axvline(LSL, color="#dc2626", lw=1.8, ls="--", label=f"LSL = {LSL:.3f} mm")
    ax3.axvline(USL, color="#dc2626", lw=1.8, ls="--", label=f"USL = {USL:.3f} mm")
    ax3.axvline(NOMINAL, color="#15803d", lw=1.2, ls=":", label=f"Nominal = {NOMINAL:.3f} mm")

    box_txt = (
        f"Cp  = {stats['cp']:.2f}\n"
        f"Cpk = {stats['cpk']:.2f}\n"
        f"Pp  = {stats['pp']:.2f}\n"
        f"Ppk = {stats['ppk']:.2f}\n"
        f"PPM = {stats['ppm_est']:.0f}"
    )
    ax3.text(0.04, 0.96, box_txt, transform=ax3.transAxes, va="top", ha="left",
             fontsize=9.5, family="monospace", color="#0f172a",
             bbox=dict(boxstyle="round,pad=0.5", facecolor="#ffffff", edgecolor="#94a3b8"))
    ax3.set_title("Analise de Capabilidade Dimensional", fontsize=11.5, fontweight="bold", color="#0f172a", loc="left", pad=8)
    ax3.set_xlabel("Diametro Medido (mm)", fontsize=9.8, color="#334155")
    ax3.set_ylabel("Densidade", fontsize=9.8, color="#334155")
    ax3.grid(True, color="#e2e8f0", linestyle=":")
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.legend(fontsize=8.3, frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", loc="upper right")

    n_viol = int((grp["status_cep"] != "OK").sum())
    fig.suptitle("Controle Estatistico de Processo (CEP) — Torneamento CNC Eixo O 50,00 +/- 0,05 mm",
                 fontsize=14.4, fontweight="bold", color="#0f172a", x=0.07, ha="left", y=0.955)
    fig.text(0.07, 0.908,
             f"25 subgrupos x 5 amostras (N = 125)  |  Cp = {stats['cp']:.2f}  |  Cpk = {stats['cpk']:.2f}  |  "
             f"Alertas Western Electric: {n_viol} subgrupo(s)  |  Fora de especificacao: {stats['fora_spec']}",
             fontsize=9.8, color="#475569")

    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    df = gerar_medicoes()
    grp, stats = calcular_cep(df)
    exportar_excel(df, grp, stats, XLSX_OUT)
    gerar_grafico(df, grp, stats, PNG_OUT)
    print(f"X-dupla: {stats['x_dupla']:.4f} mm | R-barra: {stats['r_barra']:.4f} mm")
    print(f"Cp: {stats['cp']:.2f} | Cpk: {stats['cpk']:.2f} | Pp: {stats['pp']:.2f} | Ppk: {stats['ppk']:.2f}")
    print(f"PPM estimado: {stats['ppm_est']:.0f} | Fora spec: {stats['fora_spec']} | Subgrupos com alerta: {int((grp['status_cep'] != 'OK').sum())}")
