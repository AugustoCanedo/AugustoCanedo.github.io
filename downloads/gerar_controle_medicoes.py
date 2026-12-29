import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XLSX_OUT = os.path.join(BASE_DIR, "controle_medicoes_compras.xlsx")
PNG_OUT = os.path.join(BASE_DIR, "preview_compras_medicoes.png")


def montar_dados():
    contratos = [
        ("CT-01", "Instalacao AVAC - Chiller e Rede AG", "ClimaTech", 680000.0, 512000.0, 541000.0),
        ("CT-02", "Rede de Hidrantes e Casa Bombas PCI", "FireSafe", 420000.0, 315000.0, 308500.0),
        ("CT-03", "Dutos de Insuflamento e Difusao", "ArForte", 295000.0, 238000.0, 256800.0),
        ("CT-04", "Automacao BMS e Valvulas Controle", "AutoPred", 210000.0, 145000.0, 142000.0),
        ("CT-05", "Isolamento Termico e Acustico", "TermoIsol", 145000.0, 110000.0, 117900.0),
        ("CT-06", "Comissionamento e Balanceamento TAB", "EngeTest", 95000.0, 48000.0, 46500.0),
    ]
    df_ct = pd.DataFrame(contratos, columns=["contrato", "escopo", "fornecedor", "valor_contratual", "previsto_acum", "medido_acum"])

    rcs = [
        ("RC-2601", "CT-01", "Valvulas 2 Vias Motorizadas", 8400.0, 9100.0, 8950.0, 1.4),
        ("RC-2602", "CT-02", "Bomba Jockey 3 CV + Quadro", 18200.0, 19800.0, 17650.0, 3.2),
        ("RC-2603", "CT-03", "Damper Corta-Fogo Motorizado", 14900.0, 13800.0, 15200.0, 2.8),
        ("RC-2604", "CT-01", "Chiller Parafuso 120 TR (Lote 2)", 186000.0, 194500.0, 181500.0, 6.4),
        ("RC-2605", "CT-04", "Controladoras DDC BACnet", 34500.0, 32900.0, 35800.0, 3.9),
        ("RC-2606", "CT-05", "Manta Elastomerica 19 mm", 7200.0, 6850.0, 7450.0, 1.1),
        ("RC-2607", "CT-02", "Sprinklers Pendentes K80 (600 un)", 24600.0, 26100.0, 23900.0, 3.5),
        ("RC-2608", "CT-01", "Bombas Agua Gelada 25 CV (par)", 68500.0, 64200.0, 71000.0, 5.8),
        ("RC-2609", "CT-06", "Balometro e Anemometro Calibrado", 9300.0, 9800.0, 9100.0, 1.6),
    ]
    df_rc = pd.DataFrame(rcs, columns=["codigo_rc", "contrato", "item", "cot1", "cot2", "cot3", "lead_time_aprov_d"])
    df_rc["menor_cot"] = df_rc[["cot1", "cot2", "cot3"]].min(axis=1)
    df_rc["alcada"] = np.where(df_rc["menor_cot"] <= 10000, "Coordenador (<=10k)",
                      np.where(df_rc["menor_cot"] <= 50000, "Gerente (10k-50k)", "Diretoria (>50k)"))

    meses = ["Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    prev_m = np.array([115, 160, 195, 220, 210, 185, 155, 128], dtype=float)
    med_m = np.array([110, 168, 204, 229, 216, 194, 159, 132.7], dtype=float)
    df_curva = pd.DataFrame({
        "mes": meses,
        "prev_acum_k": np.cumsum(prev_m),
        "med_acum_k": np.cumsum(med_m),
    })
    return df_ct, df_rc, df_curva


def exportar_excel(df_ct: pd.DataFrame, df_rc: pd.DataFrame, path: str) -> None:
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "Controle de Compras, Cotacoes e Medicoes de Engenharia"

    hdr_fill = PatternFill("solid", fgColor="1E293B")
    tot_fill = PatternFill("solid", fgColor="E2E8F0")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    bold_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Aba 1: Boletim_Medicoes
    ws1 = wb.active
    ws1.title = "Boletim_Medicoes"
    h1 = ["Contrato", "Escopo", "Fornecedor", "Previsto Acum (R$)", "Medido Acum (R$)",
          "Valor Contratual (R$)", "Desvio %", "Saldo Contratual (R$)", "Avanco Fisico-Fin (%)", "Alerta"]
    ws1.append(h1)
    for c in range(1, len(h1) + 1):
        ws1.cell(1, c).fill = hdr_fill
        ws1.cell(1, c).font = hdr_font
        ws1.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws1.cell(1, c).border = border

    n = len(df_ct)
    for idx, r in df_ct.iterrows():
        rn = idx + 2
        ws1.append([
            r["contrato"], r["escopo"], r["fornecedor"],
            float(r["previsto_acum"]), float(r["medido_acum"]), float(r["valor_contratual"]),
            f"=(E{rn}-D{rn})/D{rn}",
            f"=F{rn}-E{rn}",
            f"=E{rn}/F{rn}",
            f'=IF(G{rn}>0.05,"DESVIO >5%","OK")'
        ])
        for c in range(1, len(h1) + 1):
            ws1.cell(rn, c).font = reg_font
            ws1.cell(rn, c).border = border
        for c in (4, 5, 6, 8):
            ws1.cell(rn, c).number_format = "#,##0.00"
        ws1.cell(rn, 7).number_format = "+0.0%;-0.0%;0.0%"
        ws1.cell(rn, 9).number_format = "0.0%"

    tr = n + 2
    ws1.cell(tr, 1, "TOTAL")
    for c in (4, 5, 6, 8):
        col = get_column_letter(c)
        ws1.cell(tr, c, f"=SUM({col}2:{col}{n+1})").number_format = "#,##0.00"
    ws1.cell(tr, 7, f"=(E{tr}-D{tr})/D{tr}").number_format = "+0.0%;-0.0%;0.0%"
    ws1.cell(tr, 9, f"=E{tr}/F{tr}").number_format = "0.0%"
    for c in range(1, len(h1) + 1):
        ws1.cell(tr, c).fill = tot_fill
        ws1.cell(tr, c).font = bold_font
        ws1.cell(tr, c).border = border

    # Aba 2: Mapa_Cotacoes_RC
    ws2 = wb.create_sheet("Mapa_Cotacoes_RC")
    h2 = ["Codigo RC", "Contrato", "Item", "Cotacao 1 (R$)", "Cotacao 2 (R$)", "Cotacao 3 (R$)",
          "Menor Cotacao (R$)", "Saving vs Media (R$)", "Status Alcada", "Lead Time Aprov (d)"]
    ws2.append(h2)
    for c in range(1, len(h2) + 1):
        ws2.cell(1, c).fill = hdr_fill
        ws2.cell(1, c).font = hdr_font
        ws2.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws2.cell(1, c).border = border
    for idx, r in df_rc.iterrows():
        rn = idx + 2
        ws2.append([
            r["codigo_rc"], r["contrato"], r["item"],
            float(r["cot1"]), float(r["cot2"]), float(r["cot3"]),
            f"=MIN(D{rn}:F{rn})",
            f"=AVERAGE(D{rn}:F{rn})-G{rn}",
            f'=IF(G{rn}<=10000,"Coordenador",IF(G{rn}<=50000,"Gerente","Diretoria"))',
            float(r["lead_time_aprov_d"])
        ])
        for c in range(1, len(h2) + 1):
            ws2.cell(rn, c).font = reg_font
            ws2.cell(rn, c).border = border
        for c in (4, 5, 6, 7, 8):
            ws2.cell(rn, c).number_format = "#,##0.00"
        ws2.cell(rn, 10).number_format = "0.0"

    # Aba 3: Registro_RCs com tabela Excel estruturada TbRequisicoes (destino do fluxo Power Automate)
    ws3 = wb.create_sheet("Registro_RCs")
    h3 = ["CodigoRC", "Contrato", "Item", "ValorAprovacao", "Alcada", "StatusAprovacao", "DataRegistro"]
    ws3.append(h3)
    for c in range(1, len(h3) + 1):
        ws3.cell(1, c).fill = hdr_fill
        ws3.cell(1, c).font = hdr_font
        ws3.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws3.cell(1, c).border = border
    for idx, r in df_rc.iterrows():
        rn = idx + 2
        menor = min(float(r["cot1"]), float(r["cot2"]), float(r["cot3"]))
        alcada = "Coordenador" if menor <= 10000 else ("Gerente" if menor <= 50000 else "Diretoria")
        ws3.append([
            r["codigo_rc"], r["contrato"], r["item"], menor, alcada, "Aprovada", "2026-12-15"
        ])
        for c in range(1, len(h3) + 1):
            ws3.cell(rn, c).font = reg_font
            ws3.cell(rn, c).border = border
        ws3.cell(rn, 4).number_format = "#,##0.00"
    tab = Table(displayName="TbRequisicoes", ref=f"A1:G{len(df_rc) + 1}")
    tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws3.add_table(tab)

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 12), 40)

    wb.save(path)


def gerar_grafico(df_ct: pd.DataFrame, df_rc: pd.DataFrame, df_curva: pd.DataFrame, path: str) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8.6), dpi=120, facecolor="#fbfcfd",
                                   gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.24})
    fig.subplots_adjust(left=0.07, right=0.95, top=0.84, bottom=0.12)

    # Painel 1: Curva S - Previsto vs Medido Acumulado
    ax1.set_facecolor("#ffffff")
    x = np.arange(len(df_curva))
    ax1.plot(x, df_curva["prev_acum_k"], color="#475569", lw=2.2, ls="--", marker="s", ms=5, label="Previsto Acumulado (R$ mil)")
    ax1.plot(x, df_curva["med_acum_k"], color="#1e293b", lw=2.5, marker="o", ms=5.5, label="Medido Acumulado (R$ mil)")
    ax1.fill_between(x, df_curva["prev_acum_k"], df_curva["med_acum_k"],
                     where=df_curva["med_acum_k"] > df_curva["prev_acum_k"], color="#b45309", alpha=0.16, label="Desvio Acima do Previsto")
    ax1.axhline(df_ct["valor_contratual"].sum() / 1000.0, color="#0f766e", lw=1.2, ls=":", label=f"Teto Contratual (R$ {df_ct['valor_contratual'].sum()/1000:.0f}k)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(df_curva["mes"], fontsize=9.5, color="#1e293b")
    ax1.set_ylabel("Valor Acumulado (R$ mil)", fontsize=10, color="#334155")
    ax1.set_title("Curva de Medicoes Acumuladas — Previsto vs Realizado", fontsize=11.8, fontweight="bold", color="#0f172a", loc="left", pad=10)
    ax1.grid(True, color="#e2e8f0", linestyle="--")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.6, loc="upper left")

    # Painel 2: Lead time medio de aprovacao por alcada (Power Automate)
    ax2.set_facecolor("#ffffff")
    ordem = ["Coordenador (<=10k)", "Gerente (10k-50k)", "Diretoria (>50k)"]
    grp = df_rc.groupby("alcada")["lead_time_aprov_d"].agg(["mean", "count"]).reindex(ordem)
    cores = ["#0f766e", "#1e3a5f", "#b45309"]
    bars = ax2.bar(np.arange(len(ordem)), grp["mean"], color=cores, width=0.52)
    metas = [2.0, 4.0, 7.0]
    ax2.plot(np.arange(len(ordem)), metas, color="#dc2626", marker="_", ms=22, lw=0, mew=2.4, label="Meta SLA da Alcada (dias)")
    for i, (m, cnt) in enumerate(zip(grp["mean"], grp["count"])):
        ax2.text(i, m + 0.22, f"{m:.1f} d\n({int(cnt)} RCs)", ha="center", va="bottom", fontsize=9, fontweight="bold", color="#0f172a")
    ax2.set_xticks(np.arange(len(ordem)))
    ax2.set_xticklabels(ordem, fontsize=9.2, color="#1e293b")
    ax2.set_ylim(0, 8.2)
    ax2.set_ylabel("Lead Time Medio de Aprovacao (dias uteis)", fontsize=10, color="#334155")
    ax2.set_title("Tempo Medio de Aprovacao de Compras por Alcada", fontsize=11.8, fontweight="bold", color="#0f172a", loc="left", pad=10)
    ax2.grid(axis="y", color="#e2e8f0", linestyle="--")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.8, loc="upper left")

    tot_ct = df_ct["valor_contratual"].sum()
    tot_med = df_ct["medido_acum"].sum()
    desvio_g = (tot_med - df_ct["previsto_acum"].sum()) / df_ct["previsto_acum"].sum() * 100
    saving = (df_rc[["cot1", "cot2", "cot3"]].mean(axis=1) - df_rc["menor_cot"]).sum()
    fig.suptitle("Gestao de Compras, Cotacoes e Medicoes de Contratos de Engenharia",
                 fontsize=14.6, fontweight="bold", color="#0f172a", x=0.07, ha="left", y=0.955)
    fig.text(0.07, 0.908,
             f"Carteira: R$ {tot_ct:,.0f}  |  Medido acumulado: R$ {tot_med:,.0f} ({desvio_g:+.1f}% vs previsto)  |  "
             f"Saving em 3 cotacoes: R$ {saving:,.0f}",
             fontsize=9.8, color="#475569")

    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    df_ct, df_rc, df_curva = montar_dados()
    exportar_excel(df_ct, df_rc, XLSX_OUT)
    gerar_grafico(df_ct, df_rc, df_curva, PNG_OUT)

    desvios_gt5 = int((((df_ct["medido_acum"] - df_ct["previsto_acum"]) / df_ct["previsto_acum"]) > 0.05).sum())
    saving = (df_rc[["cot1", "cot2", "cot3"]].mean(axis=1) - df_rc["menor_cot"]).sum()
    print(f"Carteira contratual: R$ {df_ct['valor_contratual'].sum():,.2f} | Medido: R$ {df_ct['medido_acum'].sum():,.2f}")
    print(f"Contratos com desvio >5%: {desvios_gt5} | Saving cotacoes: R$ {saving:,.2f}")
