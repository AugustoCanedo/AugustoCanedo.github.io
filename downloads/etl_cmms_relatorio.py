import os
import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMA_SQL = os.path.join(BASE_DIR, "01_schema_cmms.sql")
SEED_SQL = os.path.join(BASE_DIR, "02_seed_cmms.sql")
XLSX_PBI = os.path.join(BASE_DIR, "cmms_dataset_powerbi.xlsx")
PNG_OUT = os.path.join(BASE_DIR, "preview_cmms_pecas.png")


def carregar_sqlite() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    with open(SCHEMA_SQL, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    with open(SEED_SQL, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    return conn


def executar_analises(conn: sqlite3.Connection):
    q_abc = """
    WITH gasto_peca AS (
        SELECT p.codigo_peca, p.descricao, p.categoria, p.classe_xyz,
               p.estoque_atual, p.ponto_pedido, p.consumo_mensal_medio, p.custo_unitario_brl,
               f.lead_time_medio_dias,
               COALESCE(SUM(c.custo_total_brl), 0) AS gasto_anual_brl,
               COALESCE(SUM(c.quantidade), 0) AS qtd_consumida
        FROM pecas_criticas p
        JOIN fornecedores f ON f.id_fornecedor = p.id_fornecedor
        LEFT JOIN consumo_pecas c ON c.codigo_peca = p.codigo_peca
        GROUP BY p.codigo_peca
    ),
    pareto AS (
        SELECT *,
               SUM(gasto_anual_brl) OVER (ORDER BY gasto_anual_brl DESC) * 1.0 / SUM(gasto_anual_brl) OVER () AS pct_acum
        FROM gasto_peca
    )
    SELECT *,
           ROUND((estoque_atual * 30.0) / NULLIF(consumo_mensal_medio, 0), 1) AS cobertura_dias,
           CASE WHEN pct_acum <= 0.80 THEN 'A' WHEN pct_acum <= 0.95 THEN 'B' ELSE 'C' END AS classe_abc
    FROM pareto
    ORDER BY gasto_anual_brl DESC;
    """
    df_abc = pd.read_sql_query(q_abc, conn)

    # Nota: o ETL local usa SQLite (julianday); o script MySQL usa DATEDIFF().
    # classe_xyz e lida como atributo de cadastro de pecas_criticas.
    q_backlog = """
    SELECT os.id_os, os.id_ativo, a.criticidade, os.tipo_os, os.prioridade, os.status_os,
           os.data_abertura,
           CAST(julianday('2026-12-28') - julianday(os.data_abertura) AS INT) AS dias_aberto
    FROM ordens_servico os
    JOIN ativos a ON a.id_ativo = os.id_ativo
    WHERE os.status_os <> 'Concluída'
    ORDER BY dias_aberto DESC;
    """
    df_backlog = pd.read_sql_query(q_backlog, conn)

    q_ativos = """
    SELECT a.id_ativo, a.nome_ativo, a.area_planta, a.criticidade, a.horas_operacao_ano,
           COUNT(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN 1 END) AS falhas_corr,
           ROUND(SUM(CASE WHEN os.tipo_os = 'Corretiva' AND os.status_os = 'Concluída' THEN os.horas_parada ELSE 0 END), 1) AS horas_parada,
           ROUND(SUM(os.custo_mao_obra_brl) + COALESCE(SUM(cp.custo_pecas), 0), 2) AS custo_total_brl
    FROM ativos a
    LEFT JOIN ordens_servico os ON os.id_ativo = a.id_ativo
    LEFT JOIN (SELECT id_os, SUM(custo_total_brl) AS custo_pecas FROM consumo_pecas GROUP BY id_os) cp ON cp.id_os = os.id_os
    GROUP BY a.id_ativo
    ORDER BY custo_total_brl DESC;
    """
    df_ativos = pd.read_sql_query(q_ativos, conn)
    df_os = pd.read_sql_query("SELECT * FROM ordens_servico", conn)
    df_cons = pd.read_sql_query("SELECT * FROM consumo_pecas", conn)
    return df_abc, df_backlog, df_ativos, df_os, df_cons


def exportar_excel(df_abc, df_backlog, df_ativos, df_os, df_cons, path):
    wb = Workbook()
    wb.properties.creator = "Augusto Rodrigues Canedo"
    wb.properties.lastModifiedBy = "Augusto Rodrigues Canedo"
    wb.properties.title = "CMMS - Ordens de Serviço e Peças Críticas"

    hdr_fill = PatternFill("solid", fgColor="1E293B")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    reg_font = Font(name="Calibri", size=10, color="0F172A")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Aba 1: Analise_ABC_Estoque (com fórmulas Excel reais)
    ws = wb.active
    ws.title = "Analise_ABC_Estoque"
    h1 = ["Codigo", "Descricao", "Classe XYZ", "Estoque Atual", "Ponto Pedido",
          "Consumo Mensal", "Lead Time (d)", "Cobertura (d)", "Status Estoque",
          "Gasto Anual (R$)", "% Acumulado", "Classe ABC"]
    ws.append(h1)
    for c in range(1, len(h1) + 1):
        ws.cell(1, c).fill = hdr_fill
        ws.cell(1, c).font = hdr_font
        ws.cell(1, c).alignment = Alignment(horizontal="center", wrap_text=True)
        ws.cell(1, c).border = border

    n = len(df_abc)
    end_r = n + 1
    for idx, r in df_abc.iterrows():
        rn = idx + 2
        ws.append([
            r["codigo_peca"], r["descricao"], r["classe_xyz"], int(r["estoque_atual"]),
            int(r["ponto_pedido"]), float(r["consumo_mensal_medio"]), int(r["lead_time_medio_dias"]),
            f"=IF(F{rn}>0,(D{rn}*30)/F{rn},0)",
            f'=IF(D{rn}=0,"RUPTURA",IF(H{rn}<G{rn},"CRÍTICO",IF(D{rn}<=E{rn},"REPOR","OK")))',
            float(r["gasto_anual_brl"]),
            f"=SUM($J$2:J{rn})/SUM($J$2:$J${end_r})",
            f'=IF(K{rn}<=0.8,"A",IF(K{rn}<=0.95,"B","C"))'
        ])
        for c in range(1, len(h1) + 1):
            ws.cell(rn, c).font = reg_font
            ws.cell(rn, c).border = border
        ws.cell(rn, 8).number_format = "0.0"
        ws.cell(rn, 10).number_format = "#,##0.00"
        ws.cell(rn, 11).number_format = "0.0%"

    # Demais abas para modelo Power BI
    for nome_aba, df_t in [
        ("Dim_Ativos", df_ativos),
        ("Fato_Ordens_Servico", df_os),
        ("Fato_Consumo_Pecas", df_cons),
        ("Backlog_Aberto", df_backlog),
    ]:
        w = wb.create_sheet(nome_aba)
        w.append(list(df_t.columns))
        for c in range(1, len(df_t.columns) + 1):
            w.cell(1, c).fill = hdr_fill
            w.cell(1, c).font = hdr_font
        for row in df_t.itertuples(index=False):
            w.append(list(row))

    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = min(max(max_len + 3, 12), 40)

    wb.save(path)


def numero_br(valor, casas=1, milhares=False):
    if milhares:
        texto = f"{valor:,.{casas}f}"
    else:
        texto = f"{valor:.{casas}f}"
    return texto.translate(str.maketrans({",": ".", ".": ","}))


def gerar_grafico(df_abc: pd.DataFrame, df_backlog: pd.DataFrame, path: str) -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8.6), dpi=120, facecolor="#141923",
                                   gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.25})
    fig.subplots_adjust(left=0.06, right=0.95, top=0.84, bottom=0.17)

    # Painel 1: Pareto ABC de gasto anual em peças
    ax1.set_facecolor("#1b2230")
    x = np.arange(len(df_abc))
    cores_abc = [{"A": "#f97316", "B": "#eab308", "C": "#64748b"}[c] for c in df_abc["classe_abc"]]
    ax1.bar(x, df_abc["gasto_anual_brl"] / 1000.0, color=cores_abc, width=0.64, zorder=2)
    ax1.set_xticks(x)
    ax1.set_xticklabels(df_abc["codigo_peca"], rotation=45, ha="right", color="#cbd5e1", fontsize=8.5)
    ax1.set_ylabel("Gasto Anual (R$ mil)", color="#f97316", fontsize=9.8)
    ax1.tick_params(axis="y", colors="#94a3b8", labelsize=9)
    ax1.grid(axis="y", color="#293448", linestyle="--", linewidth=0.7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color("#334155")
    ax1.spines["bottom"].set_color("#334155")
    ax1.set_title("Curva ABC de Gasto Anual em Peças Sobressalentes", color="#f8fafc", fontsize=11.8, fontweight="bold", loc="left", pad=10)

    ax1_r = ax1.twinx()
    ax1_r.plot(x, df_abc["pct_acum"] * 100.0, color="#38bdf8", marker="o", ms=4.5, lw=2.0, zorder=3)
    ax1_r.axhline(80, color="#f43f5e", lw=1.0, ls="--", alpha=0.85)
    ax1_r.set_ylabel("% Acumulado", color="#38bdf8", fontsize=9.8)
    ax1_r.set_ylim(0, 108)
    ax1_r.tick_params(colors="#38bdf8", labelsize=8.5)
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["right"].set_color("#334155")

    # Painel 2: Matriz de Risco de Ruptura (Lead Time vs Cobertura em Dias)
    ax2.set_facecolor("#1b2230")
    risco_cor = []
    for _, r in df_abc.iterrows():
        if r["estoque_atual"] == 0 or r["cobertura_dias"] < r["lead_time_medio_dias"]:
            risco_cor.append("#ef4444")
        elif r["estoque_atual"] <= r["ponto_pedido"]:
            risco_cor.append("#f59e0b")
        else:
            risco_cor.append("#22c55e")

    sizes = np.clip(df_abc["gasto_anual_brl"] / 45.0, 50, 420)
    ax2.scatter(df_abc["lead_time_medio_dias"], df_abc["cobertura_dias"], s=sizes, c=risco_cor, alpha=0.88, edgecolors="#0f172a", lw=0.8, zorder=3)
    lim = max(df_abc["lead_time_medio_dias"].max(), 55)
    ax2.plot([0, lim], [0, lim], color="#f43f5e", lw=1.3, ls="--", label="Linha Crítica (Cobertura = Lead Time)")
    ax2.fill_between([0, lim], [0, 0], [0, lim], color="#ef4444", alpha=0.08)

    for _, r in df_abc.iterrows():
        if r["cobertura_dias"] <= r["lead_time_medio_dias"] * 1.15 or r["gasto_anual_brl"] >= 10000:
            dy = -12 if r["codigo_peca"] == "PC-105" else (9 if r["codigo_peca"] == "PC-104" else 4)
            ax2.annotate(r["codigo_peca"], (r["lead_time_medio_dias"], r["cobertura_dias"]),
                         textcoords="offset points", xytext=(7, dy), color="#e2e8f0", fontsize=8.3)

    ax2.set_xlim(8, 48)
    ax2.set_ylim(-5, min(df_abc["cobertura_dias"].max() + 18, 160))
    ax2.set_xlabel("Lead Time do Fornecedor (dias)", color="#cbd5e1", fontsize=9.8)
    ax2.set_ylabel("Cobertura de Estoque Atual (dias)", color="#cbd5e1", fontsize=9.8)
    ax2.tick_params(colors="#94a3b8", labelsize=9)
    ax2.grid(True, color="#293448", linestyle="--", linewidth=0.7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color("#334155")
    ax2.spines["bottom"].set_color("#334155")
    ax2.set_title("Matriz de Risco de Ruptura (Tamanho = Gasto Anual)", color="#f8fafc", fontsize=11.8, fontweight="bold", loc="left", pad=10)
    ax2.legend(facecolor="#141923", edgecolor="#334155", labelcolor="#e2e8f0", fontsize=8.5, loc="upper left")

    gasto_tot = df_abc["gasto_anual_brl"].sum()
    n_crit = int((df_abc["cobertura_dias"] < df_abc["lead_time_medio_dias"]).sum())
    n_bkl30 = int((df_backlog["dias_aberto"] > 30).sum())
    fig.suptitle("CMMS Industrial — Ordens de Serviço e Gestão de Peças Críticas",
                 color="#f8fafc", fontsize=14.8, fontweight="bold", x=0.06, ha="left", y=0.95)
    fig.text(0.06, 0.903,
             f"Gasto anual em peças: R$ {numero_br(gasto_tot, 2, milhares=True)}  |  Itens abaixo do lead time: {n_crit}  |  "
             f"Backlog aberto: {len(df_backlog)} OS ({n_bkl30} acima de 30 dias)",
             color="#94a3b8", fontsize=9.8)

    ax1.yaxis.set_major_formatter(FuncFormatter(lambda valor, _: numero_br(valor, 1)))
    fig.savefig(path, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    conn = carregar_sqlite()
    df_abc, df_backlog, df_ativos, df_os, df_cons = executar_analises(conn)
    exportar_excel(df_abc, df_backlog, df_ativos, df_os, df_cons, XLSX_PBI)
    gerar_grafico(df_abc, df_backlog, PNG_OUT)

    n_crit = int((df_abc["cobertura_dias"] < df_abc["lead_time_medio_dias"]).sum())
    n_pp = int((df_abc["estoque_atual"] <= df_abc["ponto_pedido"]).sum())
    n_bkl30 = int((df_backlog["dias_aberto"] > 30).sum())
    print(f"Gasto anual peças: R$ {df_abc['gasto_anual_brl'].sum():,.2f}")
    print(f"Itens classe A: {int((df_abc['classe_abc']=='A').sum())} | Abaixo lead time: {n_crit} | Em ponto pedido: {n_pp}")
    print(f"Backlog aberto: {len(df_backlog)} OS | Backlog >30d: {n_bkl30}")
    print(f"Custo total manutenção (MO + peças): R$ {df_ativos['custo_total_brl'].sum():,.2f}")
