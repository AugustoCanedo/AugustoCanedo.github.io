"""Analise de telemetria Formula SAE com dados simulados.

Gera o resumo Excel, o dataset Power BI e o grafico de preview a partir de telemetria_fsae_voltas.csv.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "telemetria_fsae_voltas.csv")
XLSX_RESUMO = os.path.join(BASE_DIR, "resumo_telemetria_fsae.xlsx")
XLSX_PBI = os.path.join(BASE_DIR, "telemetria_fsae_powerbi_dataset.xlsx")
PNG_PREVIEW = os.path.join(BASE_DIR, "preview_telemetria_fsae.png")


def carregar_dados(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["g_combinado"] = np.sqrt(df["g_lateral"] ** 2 + df["g_longitudinal"] ** 2)
    return df


def resumir_voltas(df: pd.DataFrame) -> pd.DataFrame:
    registros = []
    for volta, g in df.groupby("volta"):
        g = g.sort_values("distancia_m")
        dt_fim = 10.0 / (g["velocidade_kmh"].iloc[-1] / 3.6)
        t_total = g["tempo_volta_s"].iloc[-1] + dt_fim

        s1 = g.loc[g["setor"] == 1, "tempo_volta_s"].iloc[-1]
        s2 = g.loc[g["setor"] == 2, "tempo_volta_s"].iloc[-1] - s1
        s3 = t_total - g.loc[g["setor"] == 2, "tempo_volta_s"].iloc[-1]

        registros.append({
            "volta": int(volta),
            "tempo_s": round(t_total, 3),
            "setor_1_s": round(s1, 3),
            "setor_2_s": round(s2, 3),
            "setor_3_s": round(s3, 3),
            "vel_media_kmh": round(g["velocidade_kmh"].mean(), 2),
            "vel_max_kmh": round(g["velocidade_kmh"].max(), 2),
            "pico_g_lat": round(g["g_lateral"].abs().max(), 3),
            "pico_g_frenagem": round(g["g_longitudinal"].min(), 3),
            "pressao_freio_max_bar": round(g["pressao_freio_bar"].max(), 1),
            "temp_disco_max_c": round(g["temp_disco_freio_c"].max(), 1),
            "temp_agua_max_c": round(g["temp_arrefecimento_c"].max(), 1),
        })
    res = pd.DataFrame(registros)
    melhor = res["tempo_s"].min()
    res["delta_melhor_s"] = (res["tempo_s"] - melhor).round(3)
    return res


def analisar_zonas_frenagem(df: pd.DataFrame) -> pd.DataFrame:
    zonas = [
        ("Z1 - Hairpin 1", 180, 260),
        ("Z2 - Chicane", 520, 580),
        ("Z3 - Curva Final", 810, 880),
    ]
    linhas = []
    for nome, d_ini, d_fim in zonas:
        sub = df[(df["distancia_m"] >= d_ini) & (df["distancia_m"] <= d_fim)]
        fren = sub[sub["pressao_freio_bar"] >= 10.0]
        linhas.append({
            "zona": nome,
            "trecho_m": f"{d_ini}-{d_fim} m",
            "vel_entrada_med_kmh": round(sub[sub["distancia_m"] == d_ini]["velocidade_kmh"].mean(), 1),
            "vel_min_med_kmh": round(sub.groupby("volta")["velocidade_kmh"].min().mean(), 1),
            "pressao_media_bar": round(fren["pressao_freio_bar"].mean(), 1),
            "pressao_pico_bar": round(sub["pressao_freio_bar"].max(), 1),
            "desacel_media_g": round(fren["g_longitudinal"].mean(), 3),
            "temp_disco_pico_c": round(sub["temp_disco_freio_c"].max(), 1),
        })
    return pd.DataFrame(linhas)


def exportar_excel_resumo(res_voltas: pd.DataFrame, zonas_freio: pd.DataFrame, path: str) -> None:
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Analise de Telemetria FSAE - dados simulados"

    hdr_fill = PatternFill("solid", fgColor="1E293B")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    zebra_fill = PatternFill("solid", fgColor="F8FAFC")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws = wb.active
    ws.title = "Resumo_Voltas"
    headers = [
        "Volta", "Tempo (s)", "Delta vs Melhor (s)", "Setor 1 (s)", "Setor 2 (s)", "Setor 3 (s)",
        "Vel. Media (km/h)", "Vel. Max (km/h)", "Pico |G Lat|", "Pico G Frenagem",
        "Freio Max (bar)", "Temp. Disco Max (C)", "Temp. Agua Max (C)"
    ]
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(1, c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    n = len(res_voltas)
    end_row = n + 1
    for idx, r in res_voltas.iterrows():
        row_num = idx + 2
        ws.append([
            int(r["volta"]), float(r["tempo_s"]), f"=B{row_num}-MIN($B$2:$B${end_row})",
            float(r["setor_1_s"]), float(r["setor_2_s"]), float(r["setor_3_s"]),
            float(r["vel_media_kmh"]), float(r["vel_max_kmh"]), float(r["pico_g_lat"]),
            float(r["pico_g_frenagem"]), float(r["pressao_freio_max_bar"]),
            float(r["temp_disco_max_c"]), float(r["temp_agua_max_c"])
        ])
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row_num, c)
            cell.font = reg_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center")
            if idx % 2 == 1:
                cell.fill = zebra_fill
        ws.cell(row_num, 2).number_format = "0.000"
        ws.cell(row_num, 3).number_format = "+0.000;-0.000;0.000"
        for c in (4, 5, 6):
            ws.cell(row_num, c).number_format = "0.000"
        for c in (7, 8, 11, 12, 13):
            ws.cell(row_num, c).number_format = "0.0"
        for c in (9, 10):
            ws.cell(row_num, c).number_format = "0.00"

    sum_row = n + 3
    ws.cell(sum_row, 1, "Melhor / Media").font = bold_font
    ws.cell(sum_row, 2, f"=MIN(B2:B{end_row})").number_format = "0.000"
    ws.cell(sum_row, 3, f"=AVERAGE(C2:C{end_row})").number_format = "0.000"
    ws.cell(sum_row, 4, f"=MIN(D2:D{end_row})").number_format = "0.000"
    ws.cell(sum_row, 5, f"=MIN(E2:E{end_row})").number_format = "0.000"
    ws.cell(sum_row, 6, f"=MIN(F2:F{end_row})").number_format = "0.000"
    ws.cell(sum_row, 7, f"=AVERAGE(G2:G{end_row})").number_format = "0.0"
    ws.cell(sum_row, 8, f"=MAX(H2:H{end_row})").number_format = "0.0"
    ws.cell(sum_row, 9, f"=MAX(I2:I{end_row})").number_format = "0.00"
    ws.cell(sum_row, 10, f"=MIN(J2:J{end_row})").number_format = "0.00"
    ws.cell(sum_row, 11, f"=MAX(K2:K{end_row})").number_format = "0.0"
    ws.cell(sum_row, 12, f"=MAX(L2:L{end_row})").number_format = "0.0"
    ws.cell(sum_row, 13, f"=MAX(M2:M{end_row})").number_format = "0.0"
    for c in range(1, len(headers) + 1):
        cell = ws.cell(sum_row, c)
        cell.fill = sub_fill
        cell.font = bold_font
        cell.border = border
        cell.alignment = Alignment(horizontal="center")

    ws.cell(sum_row + 2, 1, "Volta Teorica Ideal (s)").font = bold_font
    ws.cell(sum_row + 2, 2, f"=D{sum_row}+E{sum_row}+F{sum_row}").number_format = "0.000"
    ws.cell(sum_row + 3, 1, "Desvio Padrao Voltas (s)").font = bold_font
    ws.cell(sum_row + 3, 2, f"=STDEV(B2:B{end_row})").number_format = "0.000"
    ws.cell(sum_row + 4, 1, "Consistencia Ritmo (%)").font = bold_font
    ws.cell(sum_row + 4, 2, f"=1-(B{sum_row+3}/AVERAGE(B2:B{end_row}))").number_format = "0.0%"

    ws2 = wb.create_sheet("Analise_Frenagem")
    h2 = ["Zona", "Trecho", "Vel. Entrada Media (km/h)", "Vel. Min Media (km/h)",
          "Delta V (km/h)", "Pressao Media (bar)", "Pressao Pico (bar)",
          "Desacel. Media (g)", "Temp. Disco Pico (C)"]
    ws2.append(h2)
    for c in range(1, len(h2) + 1):
        cell = ws2.cell(1, c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        cell.border = border
    for idx, r in zonas_freio.iterrows():
        rn = idx + 2
        ws2.append([
            r["zona"], r["trecho_m"], float(r["vel_entrada_med_kmh"]), float(r["vel_min_med_kmh"]),
            f"=C{rn}-D{rn}", float(r["pressao_media_bar"]), float(r["pressao_pico_bar"]),
            float(r["desacel_media_g"]), float(r["temp_disco_pico_c"])
        ])
        for c in range(1, len(h2) + 1):
            cell = ws2.cell(rn, c)
            cell.font = reg_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center")

    ws3 = wb.create_sheet("Limites_Termicos")
    h3 = ["Parametro", "Limite Alerta", "Limite Critico", "Valor Max Sessao", "Status"]
    ws3.append(h3)
    for c in range(1, len(h3) + 1):
        cell = ws3.cell(1, c)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")
        cell.border = border
    term_rows = [
        ("Temperatura Disco de Freio (C)", 380, 440, f"=MAX(Resumo_Voltas!L2:L{end_row})"),
        ("Temperatura Liquido Arrefecimento (C)", 96, 102, f"=MAX(Resumo_Voltas!M2:M{end_row})"),
        ("Pressao Hidraulica Freio (bar)", 60, 70, f"=MAX(Resumo_Voltas!K2:K{end_row})"),
    ]
    for idx, (param, alerta, crit, formula_max) in enumerate(term_rows, start=2):
        ws3.append([param, alerta, crit, formula_max, f'=IF(D{idx}>=C{idx},"CRITICO",IF(D{idx}>=B{idx},"ALERTA","OK"))'])
        for c in range(1, 6):
            cell = ws3.cell(idx, c)
            cell.font = reg_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center" if c > 1 else "left")

    ws4 = wb.create_sheet("Notas_Setup")
    ws4.append(["Item de Setup", "Configuracao Ensaio", "Observacao"])
    for c in range(1, 4):
        ws4.cell(1, c).fill = hdr_fill
        ws4.cell(1, c).font = hdr_font
    notas = [
        ("Pneus / Pressao Fria", "Hoosier 18x7.5-10 R25B | 12.5 psi (D) / 13.0 psi (T)", "Aderencia plena atingida a partir da volta 3."),
        ("Balanco de Freio", "58% Dianteiro / 42% Traseiro", "Sem travamento dianteiro no Hairpin 1; leve aquecimento apos volta 9."),
        ("Cambagem Estatica", "-2.2 deg (D) / -1.6 deg (T)", "Envelope G-G simetrico acima de 1.5g lateral."),
        ("Arrefecimento", "Radiador aluminio + ventoinha 88 C", f"Pico de {res_voltas['temp_agua_max_c'].max():.1f} C na volta 12 (faixa de alerta); avaliar defletor no sidepod."),
    ]
    for row in notas:
        ws4.append(list(row))

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 13), 42)
        sheet.views.sheetView[0].showGridLines = True

    wb.save(path)


def exportar_dataset_powerbi(df: pd.DataFrame, res_voltas: pd.DataFrame, path: str) -> None:
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Dataset Power BI - Telemetria FSAE"

    ws_dim = wb.active
    ws_dim.title = "Dim_Voltas"
    ws_dim.append(list(res_voltas.columns))
    for r in res_voltas.itertuples(index=False):
        ws_dim.append(list(r))

    ws_fato = wb.create_sheet("Fato_Telemetria")
    ws_fato.append(list(df.columns))
    for r in df.itertuples(index=False):
        ws_fato.append(list(r))

    wb.save(path)


def gerar_grafico(df: pd.DataFrame, res_voltas: pd.DataFrame, path: str) -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.9,
    })

    fig = plt.figure(figsize=(16, 9), dpi=120, facecolor="#0e131a")
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.25, 1.0], height_ratios=[1.0, 1.0],
                  wspace=0.22, hspace=0.30, left=0.06, right=0.96, top=0.89, bottom=0.08)

    melhor_volta = int(res_voltas.loc[res_voltas["tempo_s"].idxmin(), "volta"])
    pior_volta = int(res_voltas.loc[res_voltas["tempo_s"].idxmax(), "volta"])
    df_best = df[df["volta"] == melhor_volta]
    df_slow = df[df["volta"] == pior_volta]

    def style_ax(ax, title):
        ax.set_facecolor("#151c26")
        ax.set_title(title, color="#f1f5f9", fontsize=11.5, fontweight="bold", loc="left", pad=8)
        ax.tick_params(colors="#94a3b8", labelsize=9)
        ax.grid(True, color="#243041", linestyle="--", linewidth=0.6, alpha=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)

    ax1 = fig.add_subplot(gs[0, 0])
    style_ax(ax1, f"Perfil de Velocidade por Distancia  |  Volta {melhor_volta} (Melhor) vs Volta {pior_volta}")
    t_best = res_voltas.loc[res_voltas["volta"] == melhor_volta, "tempo_s"].values[0]
    t_slow = res_voltas.loc[res_voltas["volta"] == pior_volta, "tempo_s"].values[0]
    ax1.plot(df_best["distancia_m"], df_best["velocidade_kmh"], color="#22d3ee", lw=2.0, label=f"Volta {melhor_volta} ({t_best:.2f}s)")
    ax1.plot(df_slow["distancia_m"], df_slow["velocidade_kmh"], color="#64748b", lw=1.4, ls="--", label=f"Volta {pior_volta} ({t_slow:.2f}s)")
    ax1.fill_between(df_best["distancia_m"], df_best["velocidade_kmh"], df_slow["velocidade_kmh"],
                     where=df_best["velocidade_kmh"].to_numpy() >= df_slow["velocidade_kmh"].to_numpy(), color="#22d3ee", alpha=0.10)
    ax1.set_xlabel("Distancia (m)", color="#cbd5e1", fontsize=9.5)
    ax1.set_ylabel("Velocidade (km/h)", color="#cbd5e1", fontsize=9.5)
    ax1.legend(facecolor="#0e131a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8.5, loc="lower left")

    ax2 = fig.add_subplot(gs[0, 1])
    style_ax(ax2, "Envelope de Aderencia (Diagrama G-G — Todas as Voltas)")
    sc = ax2.scatter(df["g_lateral"], df["g_longitudinal"], c=df["velocidade_kmh"], cmap="plasma", s=10, alpha=0.65, edgecolors="none")
    theta = np.linspace(0, 2 * np.pi, 180)
    for r_g in (1.0, 1.5):
        ax2.plot(r_g * np.cos(theta), r_g * np.sin(theta), color="#475569", lw=0.8, ls=":")
    ax2.axhline(0, color="#475569", lw=0.8)
    ax2.axvline(0, color="#475569", lw=0.8)
    ax2.set_xlim(-1.9, 1.9)
    ax2.set_ylim(-1.85, 1.25)
    ax2.set_xlabel("Aceleracao Lateral (g)", color="#cbd5e1", fontsize=9.5)
    ax2.set_ylabel("Aceleracao Longitudinal (g)", color="#cbd5e1", fontsize=9.5)
    cbar = fig.colorbar(sc, ax=ax2, pad=0.02, fraction=0.045)
    cbar.set_label("km/h", color="#cbd5e1", fontsize=8.5)
    cbar.ax.tick_params(colors="#94a3b8", labelsize=8)

    ax3 = fig.add_subplot(gs[1, 0])
    style_ax(ax3, "Evolucao Termica do Disco de Freio e Pressao de Pico por Volta")
    ax3.bar(res_voltas["volta"], res_voltas["temp_disco_max_c"], color="#f59e0b", alpha=0.82, width=0.58, label="Temp. Max Disco (C)")
    ax3.axhline(380, color="#f43f5e", lw=1.2, ls="--", label="Limite Alerta Disco (380 C)")
    ax3.set_xlabel("Volta", color="#cbd5e1", fontsize=9.5)
    ax3.set_ylabel("Temperatura Disco (C)", color="#f59e0b", fontsize=9.5)
    ax3.set_xticks(res_voltas["volta"])
    ax3_r = ax3.twinx()
    ax3_r.plot(res_voltas["volta"], res_voltas["pressao_freio_max_bar"], color="#38bdf8", marker="o", ms=4.5, lw=1.8, label="Pressao Freio Pico (bar)")
    ax3_r.set_ylabel("Pressao Freio (bar)", color="#38bdf8", fontsize=9.5)
    ax3_r.tick_params(colors="#38bdf8", labelsize=8.5)
    ax3_r.spines["top"].set_visible(False)
    ax3_r.spines["right"].set_color("#334155")
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_r.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, facecolor="#0e131a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8, loc="upper left")

    ax4 = fig.add_subplot(gs[1, 1])
    style_ax(ax4, "Consistencia de Ritmo — Tempo por Volta (s)")
    cores = ["#10b981" if v == melhor_volta else "#3b82f6" for v in res_voltas["volta"]]
    ax4.plot(res_voltas["volta"], res_voltas["tempo_s"], color="#60a5fa", lw=1.6, zorder=2)
    ax4.scatter(res_voltas["volta"], res_voltas["tempo_s"], c=cores, s=46, zorder=3)
    media_t = res_voltas["tempo_s"].mean()
    ax4.axhline(media_t, color="#94a3b8", lw=1.0, ls="--", label=f"Media: {media_t:.2f} s")
    for _, r in res_voltas.iterrows():
        if int(r["volta"]) in (melhor_volta, 1, 12):
            ax4.annotate(f"{r['tempo_s']:.2f}s", (r["volta"], r["tempo_s"]),
                         textcoords="offset points", xytext=(0, 7), ha="center", color="#f8fafc", fontsize=8.5)
    ax4.set_xlabel("Volta", color="#cbd5e1", fontsize=9.5)
    ax4.set_ylabel("Tempo de Volta (s)", color="#cbd5e1", fontsize=9.5)
    ax4.set_xticks(res_voltas["volta"])
    ax4.legend(facecolor="#0e131a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8.5, loc="upper right")

    fig.suptitle("Telemetria e Dinamica Veicular — Formula SAE (dados simulados)",
                 color="#f8fafc", fontsize=15, fontweight="bold", x=0.06, ha="left", y=0.96)
    fig.text(0.06, 0.922,
             f"Sessao Endurance/Autocross (12 voltas | 1.050 m)  |  Melhor volta: {res_voltas['tempo_s'].min():.3f} s  |  "
             f"Pico |G lat|: {res_voltas['pico_g_lat'].max():.2f} g  |  Disco max: {res_voltas['temp_disco_max_c'].max():.1f} C",
             color="#94a3b8", fontsize=9.8)

    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    df = carregar_dados(CSV_PATH)
    res = resumir_voltas(df)
    zonas = analisar_zonas_frenagem(df)
    exportar_excel_resumo(res, zonas, XLSX_RESUMO)
    exportar_dataset_powerbi(df, res, XLSX_PBI)
    gerar_grafico(df, res, PNG_PREVIEW)

    consistencia = (1.0 - res["tempo_s"].std(ddof=1) / res["tempo_s"].mean()) * 100
    print(f"Melhor volta: V{int(res.loc[res['tempo_s'].idxmin(), 'volta'])} = {res['tempo_s'].min():.3f} s")
    print(f"Tempo medio: {res['tempo_s'].mean():.3f} s | Consistencia: {consistencia:.2f}%")
    print(f"Pico G lateral: {res['pico_g_lat'].max():.3f} g | Pico G frenagem: {res['pico_g_frenagem'].min():.3f} g")
    print(f"Temp max disco: {res['temp_disco_max_c'].max():.1f} C | Temp max agua: {res['temp_agua_max_c'].max():.1f} C")
