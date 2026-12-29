import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "rnc_obras_dataset.csv")
PNG_OUT = os.path.join(BASE_DIR, "preview_inspecoes_rnc.png")


def criar_dataset() -> pd.DataFrame:
    rng = np.random.default_rng(77)
    obras = ["Hospital Sul", "Torre Corporativa RJ", "Centro Logístico DUQ", "Laboratório Universitário"]
    disciplinas = ["AVAC", "PCI", "Hidrossanitário", "Elétrica"]
    prob_disc = [0.38, 0.31, 0.19, 0.12]
    severidades = ["Crítica", "Alta", "Média", "Baixa"]
    prob_sev = [0.18, 0.34, 0.33, 0.15]
    sla_dias = {"Crítica": 2, "Alta": 5, "Média": 10, "Baixa": 15}
    empreiteiras = ["ClimaTech Instalações", "FireSafe Engenharia", "HidroSul Montagens", "AlfaMEP Obras"]

    rows = []
    base_date = pd.Timestamp("2026-04-01")
    for i in range(1, 65):
        disc = str(rng.choice(disciplinas, p=prob_disc))
        sev = str(rng.choice(severidades, p=prob_sev))
        if disc == "AVAC":
            emp = str(rng.choice(["ClimaTech Instalações", "AlfaMEP Obras"], p=[0.65, 0.35]))
        elif disc == "PCI":
            emp = str(rng.choice(["FireSafe Engenharia", "AlfaMEP Obras"], p=[0.70, 0.30]))
        else:
            emp = str(rng.choice(["HidroSul Montagens", "AlfaMEP Obras"], p=[0.60, 0.40]))

        d_ab = base_date + pd.Timedelta(days=int(rng.integers(0, 260)))
        prazo = d_ab + pd.Timedelta(days=sla_dias[sev])

        # 12 RNCs mais recentes em aberto
        if i > 52:
            d_ab = pd.Timestamp("2026-12-28") - pd.Timedelta(days=int(rng.integers(2, 24)))
            prazo = d_ab + pd.Timedelta(days=sla_dias[sev])
            status = str(rng.choice(["Aberta", "Em Correção"]))
            d_enc = ""
        else:
            status = "Encerrada"
            # Empreiteira HidroSul e AlfaMEP atrasam mais
            fator = {"ClimaTech Instalações": 0.85, "FireSafe Engenharia": 0.95,
                     "AlfaMEP Obras": 1.18, "HidroSul Montagens": 1.32}[emp]
            dias_real = max(1, int(round(sla_dias[sev] * fator * rng.uniform(0.65, 1.35))))
            d_enc = (d_ab + pd.Timedelta(days=dias_real)).strftime("%Y-%m-%d")

        reinc = int(rng.random() < (0.28 if disc in ("AVAC", "PCI") else 0.16))
        rows.append({
            "codigo_rnc": f"RNC-2026-{i:03d}",
            "obra": str(rng.choice(obras)),
            "disciplina": disc,
            "severidade": sev,
            "empreiteira": emp,
            "status": status,
            "data_abertura": d_ab.strftime("%Y-%m-%d"),
            "prazo_sla": prazo.strftime("%Y-%m-%d"),
            "data_encerramento": d_enc if d_enc else None,
            "reincidente": reinc,
        })

    df = pd.DataFrame(rows)
    df.to_csv(CSV_PATH, index=False)
    return df


def numero_br(valor, casas=1, milhares=False):
    if milhares:
        texto = f"{valor:,.{casas}f}"
    else:
        texto = f"{valor:.{casas}f}"
    return texto.translate(str.maketrans({",": ".", ".": ","}))


def validar_sql_e_plotar(df: pd.DataFrame) -> None:
    conn = sqlite3.connect(":memory:")
    df.to_sql("rnc_obras", conn, index=False)

    df_disc = pd.read_sql_query("""
        SELECT disciplina, COUNT(*) AS total_rncs,
               SUM(reincidente) AS reincidentes,
               ROUND(SUM(reincidente) * 100.0 / COUNT(*), 1) AS pct_reinc
        FROM rnc_obras GROUP BY disciplina ORDER BY total_rncs DESC
    """, conn)

    df_emp = pd.read_sql_query("""
        SELECT empreiteira, COUNT(*) AS encerradas,
               ROUND(AVG(julianday(data_encerramento) - julianday(data_abertura)), 1) AS tempo_medio_d,
               ROUND(SUM(CASE WHEN data_encerramento <= prazo_sla THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS sla_pct
        FROM rnc_obras WHERE status = 'Encerrada'
        GROUP BY empreiteira ORDER BY sla_pct ASC
    """, conn)

    df_open = pd.read_sql_query("""
        SELECT codigo_rnc, disciplina, severidade,
               CAST(julianday('2026-12-28') - julianday(data_abertura) AS INT) AS dias_aberto,
               CASE WHEN date('2026-12-28') > prazo_sla THEN 'VENCIDA' ELSE 'NO PRAZO' END AS sit
        FROM rnc_obras WHERE status <> 'Encerrada' ORDER BY dias_aberto DESC
    """, conn)

    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(16, 8.8), dpi=120, facecolor="#f4f6f8")
    gs = GridSpec(2, 2, figure=fig, height_ratios=[0.32, 1.0], width_ratios=[1.05, 1.0],
                  wspace=0.25, hspace=0.34, left=0.07, right=0.95, top=0.87, bottom=0.10)

    # Faixa superior: Fluxo de arquitetura Power Apps -> Power Automate -> SQL
    ax_arch = fig.add_subplot(gs[0, :])
    ax_arch.set_facecolor("#ffffff")
    ax_arch.axis("off")
    etapas = [
        ("1. Campo (Power Apps)", "Checklist AVAC/PCI + Foto\nValidação obrigatória", "#1e3a5f"),
        ("2. Roteamento (Automate)", "Switch Severidade\nSLA 48h / 5d / 10d / 15d", "#0f766e"),
        ("3. Evidência & Log (M365)", "Relatório PDF automático\nLog em lista SharePoint", "#334155"),
        ("4. Escalonamento SLA", "Alerta automático gerência\nse RNC vencer prazo", "#c2410c"),
    ]
    for i, (tit, sub, cor) in enumerate(etapas):
        x0 = 0.02 + i * 0.252
        rect = plt.Rectangle((x0, 0.12), 0.21, 0.76, facecolor=cor, edgecolor="none", transform=ax_arch.transAxes, zorder=2)
        ax_arch.add_patch(rect)
        ax_arch.text(x0 + 0.105, 0.62, tit, transform=ax_arch.transAxes, ha="center", va="center", color="#ffffff", fontsize=10.2, fontweight="bold", zorder=3)
        ax_arch.text(x0 + 0.105, 0.31, sub, transform=ax_arch.transAxes, ha="center", va="center", color="#e2e8f0", fontsize=8.6, zorder=3)
        if i < 3:
            ax_arch.annotate("", xy=(x0 + 0.247, 0.50), xytext=(x0 + 0.215, 0.50),
                             xycoords=ax_arch.transAxes, textcoords=ax_arch.transAxes,
                             arrowprops=dict(arrowstyle="->", color="#475569", lw=2.0))

    # Painel inferior esquerdo: Volume e Reincidência por Disciplina
    ax1 = fig.add_subplot(gs[1, 0])
    ax1.set_facecolor("#ffffff")
    x = np.arange(len(df_disc))
    ax1.bar(x - 0.18, df_disc["total_rncs"], width=0.35, color="#334155", label="Total RNCs")
    ax1.bar(x + 0.18, df_disc["reincidentes"], width=0.35, color="#c2410c", label="Reincidentes")
    for i, r in df_disc.iterrows():
        ax1.text(i - 0.18, r["total_rncs"] + 0.5, str(int(r["total_rncs"])), ha="center", fontsize=9, fontweight="bold", color="#1e293b")
        ax1.text(i + 0.18, r["reincidentes"] + 0.5, f"{int(r['reincidentes'])} ({numero_br(r['pct_reinc'], 0)}%)", ha="center", fontsize=8.5, color="#c2410c", fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(df_disc["disciplina"], fontsize=9.5, color="#1e293b")
    ax1.set_ylabel("Quantidade de RNCs", fontsize=9.8, color="#334155")
    ax1.set_ylim(0, df_disc["total_rncs"].max() * 1.25)
    ax1.set_title("Volume e Reincidência de RNCs por Disciplina", fontsize=11.5, fontweight="bold", color="#0f172a", loc="left", pad=8)
    ax1.grid(axis="y", color="#e2e8f0", linestyle="--")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.8)

    # Painel inferior direito: Aderência ao SLA e Tempo Médio por Empreiteira
    ax2 = fig.add_subplot(gs[1, 1])
    ax2.set_facecolor("#ffffff")
    y = np.arange(len(df_emp))
    cores_sla = ["#15803d" if v >= 75 else ("#d97706" if v >= 55 else "#dc2626") for v in df_emp["sla_pct"]]
    ax2.barh(y, df_emp["sla_pct"], color=cores_sla, height=0.52)
    ax2.axvline(80, color="#475569", lw=1.2, ls="--", label="Meta SLA (80%)")
    for i, r in df_emp.iterrows():
        rotulo = f"{numero_br(r['sla_pct'])}%  (média {numero_br(r['tempo_medio_d'])} d)"
        if r["sla_pct"] >= 90:
            ax2.text(r["sla_pct"] - 1.5, i, rotulo, ha="right", va="center",
                     fontsize=8.8, color="#ffffff", fontweight="bold", zorder=4,
                     bbox={"facecolor": cores_sla[i], "edgecolor": "none", "pad": 1.5})
        else:
            ax2.text(r["sla_pct"] + 1.5, i, rotulo,
                     va="center", fontsize=8.8, color="#0f172a", fontweight="bold")
    ax2.set_yticks(y)
    ax2.set_yticklabels(df_emp["empreiteira"], fontsize=9.2, color="#1e293b")
    ax2.set_xlim(0, 118)
    ax2.set_xlabel("Aderência ao SLA de Encerramento (%)", fontsize=9.8, color="#334155")
    ax2.set_title("Desempenho de Encerramento por Empreiteira", fontsize=11.5, fontweight="bold", color="#0f172a", loc="left", pad=8)
    ax2.grid(axis="x", color="#e2e8f0", linestyle="--")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="#ffffff", edgecolor="#cbd5e1", fontsize=8.8, loc="lower right")

    vencidas = int((df_open["sit"] == "VENCIDA").sum())
    sla_geral = (df_emp["sla_pct"] * df_emp["encerradas"]).sum() / df_emp["encerradas"].sum()
    fig.suptitle("Portal de Inspeções de Campo e RNCs de Obras (AVAC / PCI)",
                 fontsize=14.8, fontweight="bold", color="#0f172a", x=0.07, ha="left", y=0.955)
    fig.text(0.07, 0.908,
             f"Base: {len(df)} RNCs em 4 obras  |  Aderência SLA geral: {numero_br(sla_geral)}%  |  "
             f"RNCs abertas: {len(df_open)} ({vencidas} vencidas)",
             fontsize=9.8, color="#475569")

    fig.savefig(PNG_OUT, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)

    print(f"Total RNCs: {len(df)} | Encerradas: {int(df_emp['encerradas'].sum())} | Abertas: {len(df_open)} (Vencidas: {vencidas})")
    print(f"Aderência SLA geral: {sla_geral:.1f}% | Disciplina líder: {df_disc.iloc[0]['disciplina']} ({int(df_disc.iloc[0]['total_rncs'])} RNCs)")


if __name__ == "__main__":
    df = criar_dataset()
    validar_sql_e_plotar(df)
