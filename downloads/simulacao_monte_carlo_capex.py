import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XLSX_OUT = os.path.join(BASE_DIR, "modelo_viabilidade_capex_opex.xlsx")
PNG_OUT = os.path.join(BASE_DIR, "preview_capex_monte_carlo.png")

# Estudo de Retrofit de Central de Agua Gelada (Chiller Mancal Magnetico vs Chiller Legado)
CAPEX_BASE = 1_380_000.0   # R$
CARGA_MEDIA_KW = 540.0     # kW termicos medios
COP_LEGADO = 3.10
COP_NOVO_BASE = 5.40
HORAS_ANO_BASE = 5_200.0   # h/ano (planta 16h/dia)
TARIFA_BASE = 0.82         # R$/kWh
MANUT_ECONOMIA_ANO = 48_000.0  # R$/ano (menos oleo, selos e corretivas)
TMA = 0.12                 # 12% a.a.
VIDA_UTIL = 10             # anos


def calcular_vpl_tir(capex, tarifa, horas, cop_novo, manut_save=MANUT_ECONOMIA_ANO, tma=TMA):
    kwh_legado = (CARGA_MEDIA_KW / COP_LEGADO) * horas
    kwh_novo = (CARGA_MEDIA_KW / cop_novo) * horas
    econ_energia = (kwh_legado - kwh_novo) * tarifa
    fc_anual = econ_energia + manut_save
    anos = np.arange(1, VIDA_UTIL + 1)
    vpl = -capex + np.sum(fc_anual / ((1.0 + tma) ** anos))

    # TIR por bissecao (robusto e sem dependencias extras)
    lo, hi = -0.20, 1.50
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        val = -capex + np.sum(fc_anual / ((1.0 + mid) ** anos))
        if val > 0:
            lo = mid
        else:
            hi = mid
    tir = 0.5 * (lo + hi)

    # Payback descontado
    acum = -capex
    pb = float("nan")
    for a in anos:
        vp = fc_anual / ((1.0 + tma) ** a)
        if acum + vp >= 0:
            pb = (a - 1) + (-acum / vp)
            break
        acum += vp
    return vpl, tir, pb, econ_energia, fc_anual


def rodar_monte_carlo(n_iter: int = 10_000):
    rng = np.random.default_rng(108)
    # Distribuicoes realistas de risco de engenharia e energia
    tarifa = rng.triangular(0.68, TARIFA_BASE, 1.04, n_iter)
    horas = rng.normal(HORAS_ANO_BASE, 480.0, n_iter).clip(3800, 6600)
    overrun = rng.triangular(-0.04, 0.03, 0.18, n_iter)
    capex = CAPEX_BASE * (1.0 + overrun)
    cop_novo = rng.triangular(4.85, COP_NOVO_BASE, 5.95, n_iter)

    kwh_legado = (CARGA_MEDIA_KW / COP_LEGADO) * horas
    kwh_novo = (CARGA_MEDIA_KW / cop_novo) * horas
    fc_anual = (kwh_legado - kwh_novo) * tarifa + MANUT_ECONOMIA_ANO

    fator_vp = np.sum(1.0 / ((1.0 + TMA) ** np.arange(1, VIDA_UTIL + 1)))
    vpls = -capex + fc_anual * fator_vp

    # Sensibilidade tornado (+/- 15% ou limites P10/P90 mantendo demais na base)
    vpl_base, tir_base, pb_base, econ_base, fc_base = calcular_vpl_tir(CAPEX_BASE, TARIFA_BASE, HORAS_ANO_BASE, COP_NOVO_BASE)
    tornado = []
    vars_sens = [
        ("Tarifa Energia (R$/kWh)", lambda x: calcular_vpl_tir(CAPEX_BASE, x, HORAS_ANO_BASE, COP_NOVO_BASE)[0], 0.70, 0.98),
        ("Horas Operacao / Ano", lambda x: calcular_vpl_tir(CAPEX_BASE, TARIFA_BASE, x, COP_NOVO_BASE)[0], 4500, 5900),
        ("Desvio de Capex (%)", lambda x: calcular_vpl_tir(CAPEX_BASE * (1 + x), TARIFA_BASE, HORAS_ANO_BASE, COP_NOVO_BASE)[0], 0.15, -0.04),
        ("COP Chiller Novo", lambda x: calcular_vpl_tir(CAPEX_BASE, TARIFA_BASE, HORAS_ANO_BASE, x)[0], 4.90, 5.85),
    ]
    for nome, fn, v_low, v_high in vars_sens:
        tornado.append((nome, fn(v_low), fn(v_high)))
    tornado.sort(key=lambda t: abs(t[2] - t[1]), reverse=False)

    return vpls, tornado, (vpl_base, tir_base, pb_base, econ_base, fc_base)


def exportar_excel(vpls: np.ndarray, base_metrics: tuple, path: str) -> None:
    vpl_b, tir_b, pb_b, econ_b, fc_b = base_metrics
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Viabilidade Economica Capex/Opex - Retrofit Chiller"

    hdr_fill = PatternFill("solid", fgColor="0F172A")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Aba 1: Fluxo_Caixa_Base (formulas Excel reais)
    ws = wb.active
    ws.title = "Fluxo_Caixa_Base"
    ws.append(["Premissa", "Valor", "Unidade"])
    for c in range(1, 4):
        ws.cell(1, c).fill = hdr_fill
        ws.cell(1, c).font = hdr_font
    premissas = [
        ("Capex Retrofit Chiller", CAPEX_BASE, "R$"),
        ("Carga Termica Media", CARGA_MEDIA_KW, "kW"),
        ("COP Planta Legada", COP_LEGADO, "kWt/kWe"),
        ("COP Chiller Mancal Magnetico", COP_NOVO_BASE, "kWt/kWe"),
        ("Horas de Operacao Anual", HORAS_ANO_BASE, "h/ano"),
        ("Tarifa Energia Eletrica", TARIFA_BASE, "R$/kWh"),
        ("Economia Anual Manutencao", MANUT_ECONOMIA_ANO, "R$/ano"),
        ("TMA (Taxa Minima Atratividade)", TMA, "% a.a."),
    ]
    for idx, (p, v, u) in enumerate(premissas, start=2):
        ws.append([p, v, u])
        ws.cell(idx, 1).font = reg_font
        ws.cell(idx, 2).font = bold_font
        ws.cell(idx, 3).font = reg_font
        ws.cell(idx, 2).number_format = "0.0%" if u == "% a.a." else ("#,##0.00" if v < 100 else "#,##0")
        for c in range(1, 4):
            ws.cell(idx, c).border = border

    # Tabela de Fluxo de Caixa (linha 12 em diante)
    r0 = 12
    h_fc = ["Ano", "Investimento (R$)", "Economia Energia (R$)", "Economia Manut. (R$)",
            "Fluxo Liquido (R$)", "VP Fluxo (R$)", "VP Acumulado (R$)"]
    for c, h in enumerate(h_fc, start=1):
        cell = ws.cell(r0, c, h)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")
        cell.border = border

    # Ano 0
    ws.cell(r0 + 1, 1, 0)
    ws.cell(r0 + 1, 2, "=-B2")
    ws.cell(r0 + 1, 3, 0)
    ws.cell(r0 + 1, 4, 0)
    ws.cell(r0 + 1, 5, f"=SUM(B{r0+1}:D{r0+1})")
    ws.cell(r0 + 1, 6, f"=E{r0+1}")
    ws.cell(r0 + 1, 7, f"=F{r0+1}")

    for ano in range(1, VIDA_UTIL + 1):
        rn = r0 + 1 + ano
        ws.cell(rn, 1, ano)
        ws.cell(rn, 2, 0)
        ws.cell(rn, 3, "=(($B$3/$B$4)-($B$3/$B$5))*$B$6*$B$7")
        ws.cell(rn, 4, "=$B$8")
        ws.cell(rn, 5, f"=SUM(B{rn}:D{rn})")
        ws.cell(rn, 6, f"=E{rn}/((1+$B$9)^A{rn})")
        ws.cell(rn, 7, f"=G{rn-1}+F{rn}")

    for rn in range(r0 + 1, r0 + 2 + VIDA_UTIL):
        for c in range(1, 8):
            ws.cell(rn, c).font = reg_font
            ws.cell(rn, c).border = border
            if c >= 2:
                ws.cell(rn, c).number_format = "#,##0.00"

    # Indicadores com formulas nativas Excel (NPV e IRR)
    rk = r0 + VIDA_UTIL + 3
    ws.cell(rk, 1, "VPL (NPV) Base (R$)").font = bold_font
    ws.cell(rk, 2, f"=NPV(B9,E{r0+2}:E{r0+1+VIDA_UTIL})+E{r0+1}").number_format = "R$ #,##0.00"
    ws.cell(rk, 2).fill = sub_fill
    ws.cell(rk, 2).font = bold_font
    ws.cell(rk + 1, 1, "TIR (IRR) Base").font = bold_font
    ws.cell(rk + 1, 2, f"=IRR(E{r0+1}:E{r0+1+VIDA_UTIL})").number_format = "0.0%"
    ws.cell(rk + 1, 2).fill = sub_fill
    ws.cell(rk + 1, 2).font = bold_font
    ws.cell(rk + 2, 1, "Payback Descontado (anos)").font = bold_font
    ws.cell(rk + 2, 2, '=(COUNTIF(G13:G23,"<0")-1)+(-INDEX(G13:G23,COUNTIF(G13:G23,"<0"))/INDEX(F13:F23,COUNTIF(G13:G23,"<0")+1))').number_format = "0.00"

    # Aba 2: Cenarios_e_MonteCarlo
    ws2 = wb.create_sheet("Cenarios_e_MonteCarlo")
    ws2.append(["Cenario", "Capex (R$)", "Tarifa (R$/kWh)", "Horas/Ano", "COP Novo", "VPL (R$)", "TIR (%)"])
    for c in range(1, 8):
        ws2.cell(1, c).fill = hdr_fill
        ws2.cell(1, c).font = hdr_font
    cenarios = [
        ("Pessimista", CAPEX_BASE * 1.15, 0.70, 4500, 4.90),
        ("Base", CAPEX_BASE, TARIFA_BASE, HORAS_ANO_BASE, COP_NOVO_BASE),
        ("Otimista", CAPEX_BASE * 0.96, 0.98, 5900, 5.85),
    ]
    for idx, (nome, cx, tar, hr, cop) in enumerate(cenarios, start=2):
        v, t, _, _, _ = calcular_vpl_tir(cx, tar, hr, cop)
        ws2.append([nome, cx, tar, hr, cop, round(v, 2), round(t, 4)])
        ws2.cell(idx, 2).number_format = "#,##0"
        ws2.cell(idx, 3).number_format = "0.00"
        ws2.cell(idx, 6).number_format = "#,##0.00"
        ws2.cell(idx, 7).number_format = "0.0%"

    ws2.append([])
    ws2.append(["Resumo Simulacao Monte Carlo (10.000 iteracoes)", "Valor"])
    ws2.cell(7, 1).font = bold_font
    ws2.cell(7, 2).font = bold_font
    mc_rows = [
        ("VPL Medio (R$)", float(np.mean(vpls))),
        ("VPL P10 (R$)", float(np.percentile(vpls, 10))),
        ("VPL P50 / Mediana (R$)", float(np.percentile(vpls, 50))),
        ("VPL P90 (R$)", float(np.percentile(vpls, 90))),
        ("Probabilidade VPL > 0", float(np.mean(vpls > 0))),
    ]
    for idx, (k, val) in enumerate(mc_rows, start=8):
        ws2.append([k, val])
        ws2.cell(idx, 2).number_format = "0.0%" if "Prob" in k else "#,##0.00"

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 13), 38)

    wb.save(path)


def gerar_grafico(vpls: np.ndarray, tornado: list, base_metrics: tuple, path: str) -> None:
    vpl_b, tir_b, pb_b, econ_b, _ = base_metrics
    p10, p50, p90 = np.percentile(vpls, [10, 50, 90])
    prob_pos = np.mean(vpls > 0) * 100.0

    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8.6), dpi=120, facecolor="#0f172a",
                                   gridspec_kw={"width_ratios": [1.28, 1.0], "wspace": 0.28})
    fig.subplots_adjust(left=0.06, right=0.96, top=0.84, bottom=0.11)

    # Painel 1: Histograma de VPL (10.000 iteracoes)
    ax1.set_facecolor("#162033")
    vpl_k = vpls / 1000.0
    counts, bins, patches = ax1.hist(vpl_k, bins=42, edgecolor="#0f172a", alpha=0.88)
    for b, p in zip(bins[:-1], patches):
        p.set_facecolor("#10b981" if b >= 0 else "#f43f5e")
    ax1.axvline(0, color="#f8fafc", lw=1.4, ls="-", label="Breakeven (VPL = 0)")
    ax1.axvline(p10 / 1000.0, color="#f59e0b", lw=1.5, ls="--", label=f"P10 = R$ {p10/1000:,.0f}k")
    ax1.axvline(p50 / 1000.0, color="#38bdf8", lw=1.8, ls="-", label=f"P50 = R$ {p50/1000:,.0f}k")
    ax1.axvline(p90 / 1000.0, color="#a78bfa", lw=1.5, ls="--", label=f"P90 = R$ {p90/1000:,.0f}k")
    ax1.set_xlabel("Valor Presente Liquido — VPL (R$ mil)", color="#cbd5e1", fontsize=10)
    ax1.set_ylabel("Frequencia (10.000 iteracoes)", color="#cbd5e1", fontsize=10)
    ax1.tick_params(colors="#94a3b8", labelsize=9)
    ax1.set_title("Distribuicao Monte Carlo de VPL (TMA = 12% a.a. | 10 anos)", color="#f8fafc", fontsize=11.6, fontweight="bold", loc="left", pad=10)
    ax1.grid(axis="y", color="#243247", linestyle="--")
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)
    ax1.spines["left"].set_color("#334155")
    ax1.spines["bottom"].set_color("#334155")
    ax1.legend(facecolor="#0f172a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8.6, loc="upper right")

    # Painel 2: Grafico Tornado de Sensibilidade
    ax2.set_facecolor("#162033")
    y = np.arange(len(tornado))
    nomes = [t[0] for t in tornado]
    lows = [(t[1] - vpl_b) / 1000.0 for t in tornado]
    highs = [(t[2] - vpl_b) / 1000.0 for t in tornado]
    ax2.barh(y, lows, color="#f43f5e", height=0.52, alpha=0.88, label="Cenario Desfavoravel")
    ax2.barh(y, highs, color="#10b981", height=0.52, alpha=0.88, label="Cenario Favoravel")
    ax2.axvline(0, color="#e2e8f0", lw=1.2)
    for i, (lo, hi) in enumerate(zip(lows, highs)):
        ax2.text(lo - 10, i, f"{lo:+.0f}k", va="center", ha="right", color="#fda4af", fontsize=8.6, fontweight="bold")
        ax2.text(hi + 10, i, f"{hi:+.0f}k", va="center", ha="left", color="#6ee7b7", fontsize=8.6, fontweight="bold")
    ax2.set_yticks(y)
    ax2.set_yticklabels(nomes, color="#e2e8f0", fontsize=9.2)
    ax2.set_xlabel("Impacto no VPL vs Caso Base (R$ mil)", color="#cbd5e1", fontsize=10)
    ax2.tick_params(axis="x", colors="#94a3b8", labelsize=9)
    lim_x = max(abs(min(lows)), abs(max(highs))) * 1.30
    ax2.set_xlim(-lim_x, lim_x)
    ax2.set_title("Analise de Sensibilidade (Tornado) sobre o VPL", color="#f8fafc", fontsize=11.6, fontweight="bold", loc="left", pad=10)
    ax2.grid(axis="x", color="#243247", linestyle="--")
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    ax2.spines["left"].set_color("#334155")
    ax2.spines["bottom"].set_color("#334155")
    ax2.legend(facecolor="#0f172a", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8.6, loc="lower right")

    fig.suptitle("Viabilidade Economica Capex/Opex e Monte Carlo — Retrofit de Central de Agua Gelada",
                 color="#f8fafc", fontsize=14.6, fontweight="bold", x=0.06, ha="left", y=0.95)
    fig.text(0.06, 0.903,
             f"Capex: R$ {CAPEX_BASE:,.0f}  |  VPL Base: R$ {vpl_b:,.0f}  |  TIR: {tir_b*100:.1f}%  |  "
             f"Payback Desc.: {pb_b:.1f} anos  |  Prob(VPL > 0): {prob_pos:.1f}%",
             color="#94a3b8", fontsize=9.8, parse_math=False)

    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    vpls, tornado, base_m = rodar_monte_carlo(10_000)
    exportar_excel(vpls, base_m, XLSX_OUT)
    gerar_grafico(vpls, tornado, base_m, PNG_OUT)
    vpl_b, tir_b, pb_b, econ_b, fc_b = base_m
    p10, p50, p90 = np.percentile(vpls, [10, 50, 90])
    print(f"VPL Base: R$ {vpl_b:,.2f} | TIR Base: {tir_b*100:.2f}% | Payback Desc: {pb_b:.2f} anos")
    print(f"Economia anual energia: R$ {econ_b:,.2f} | Fluxo anual: R$ {fc_b:,.2f}")
    print(f"Monte Carlo -> P10: R$ {p10:,.0f} | P50: R$ {p50:,.0f} | P90: R$ {p90:,.0f} | Prob(VPL>0): {np.mean(vpls>0)*100:.2f}%")
