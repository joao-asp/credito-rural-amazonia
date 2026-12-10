"""Análise descritiva, tabelas-resumo e gráficos PNG da base analítica 2013–2023.

Reprodução: ../docs/nota_analitica.md · Validação da base: ../docs/profiling/base-analitica-2013-2023.md
"""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import gettempdir

from src.aquisicao import write_atomic

REGRAS_EXPOSICAO = (
    "exposto_3a_1km2",
    "exposto_3a_10km2",
    "exposto_ano_t_1km2",
    "exposto_ano_t_10km2",
)


def _fmt_money(valor):
    return f"{valor:.2f}"


def _fmt_pct(num, den):
    if not den:
        return "0.00"
    return f"{(num / den * Decimal('100')):.2f}"


def _fmt_km2(valor):
    return f"{valor:.4f}"


def _gravar_csv(caminho, colunas, linhas):
    conteudo = StringIO(newline="")
    writer = csv.writer(conteudo, lineterminator="\n")
    writer.writerow(colunas)
    writer.writerows(linhas)
    write_atomic(caminho, conteudo.getvalue().encode("utf-8"))


def calcular_analise(
    base_mun_ano_path,
    base_recortes_path,
    cobertura_path,
    saida_dir,
):
    """Calcula tabelas descritivas 2013–2023 em Decimal e grava CSVs/JSON em saida_dir."""
    saida_dir.mkdir(parents=True, exist_ok=True)

    # 1. Cobertura anual (Brasil e 9 UFs)
    cob = {}
    with cobertura_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            ano = int(row["ano"])
            escopo = row["escopo"]
            tot = Decimal(row["valor_universo_brl"])
            sem_comp = Decimal(row["valor_sem_complemento_brl"])
            cob[(ano, escopo)] = {
                "valor_universo_brl": tot,
                "valor_sem_complemento_brl": sem_comp,
                "pct_sem_complemento": _fmt_pct(sem_comp, tot),
            }

    # 2. Evolução anual e Top 10 municípios a partir de base_municipio_ano.csv
    por_ano = defaultdict(lambda: {
        "ordens": 0,
        "contratos_soma_mun": 0,
        "muns_com_credito": 0,
        "val_772": Decimal("0"),
        "val_751": Decimal("0"),
        "muns_exp": {r: 0 for r in REGRAS_EXPOSICAO},
        "exp_772": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
        "exp_751": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
    })
    por_mun = defaultdict(lambda: {
        "municipio": "",
        "uf": "",
        "inclusao_parcial": 0,
        "ordens": 0,
        "contratos_soma_anual": 0,
        "valor_brl": Decimal("0"),
        "exp_val": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
        "exp_anos": {r: 0 for r in REGRAS_EXPOSICAO},
        "desmatamento_acum_km2": Decimal("0"),
    })
    sub_2020_2023 = {
        "val_772": Decimal("0"),
        "val_751": Decimal("0"),
        "exp_772": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
        "exp_751": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
    }

    total_mun_ano = Decimal("0")
    total_751 = Decimal("0")
    total_exp_772 = {r: Decimal("0") for r in REGRAS_EXPOSICAO}
    total_exp_751 = {r: Decimal("0") for r in REGRAS_EXPOSICAO}

    with base_mun_ano_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            ano = int(row["ano"])
            mun = row["id_municipio"].strip()
            parcial = int(row["inclusao_parcial"])
            ordens = int(row["ordens_total"])
            contratos = int(row["contratos_distintos"])
            valor = Decimal(row["valor_contratado_brl"])
            desm_ano = Decimal(row["desmatamento_ano_km2"])
            flags = {r: int(row[r]) for r in REGRAS_EXPOSICAO}

            total_mun_ano += valor
            if parcial == 0:
                total_751 += valor

            b_ano = por_ano[ano]
            b_ano["ordens"] += ordens
            b_ano["contratos_soma_mun"] += contratos
            if ordens > 0:
                b_ano["muns_com_credito"] += 1
            b_ano["val_772"] += valor
            if parcial == 0:
                b_ano["val_751"] += valor

            b_mun = por_mun[mun]
            b_mun["municipio"] = row["municipio"]
            b_mun["uf"] = row["uf"]
            b_mun["inclusao_parcial"] = parcial
            b_mun["ordens"] += ordens
            b_mun["contratos_soma_anual"] += contratos
            b_mun["valor_brl"] += valor
            b_mun["desmatamento_acum_km2"] += desm_ano

            if 2020 <= ano <= 2023:
                sub_2020_2023["val_772"] += valor
                if parcial == 0:
                    sub_2020_2023["val_751"] += valor

            for r in REGRAS_EXPOSICAO:
                if flags[r]:
                    b_ano["muns_exp"][r] += 1
                    b_ano["exp_772"][r] += valor
                    total_exp_772[r] += valor
                    b_mun["exp_val"][r] += valor
                    b_mun["exp_anos"][r] += 1
                    if parcial == 0:
                        b_ano["exp_751"][r] += valor
                        total_exp_751[r] += valor
                    if 2020 <= ano <= 2023:
                        sub_2020_2023["exp_772"][r] += valor
                        if parcial == 0:
                            sub_2020_2023["exp_751"][r] += valor

    # 3. Recortes obrigatórios (finalidade, porte e segmento IF)
    def _novo_recorte():
        return {
            "ordens": 0,
            "contratos_soma_celulas": 0,
            "valor_brl": Decimal("0"),
            "exp_val": {r: Decimal("0") for r in REGRAS_EXPOSICAO},
        }

    rec_finalidade = defaultdict(_novo_recorte)
    rec_porte = defaultdict(_novo_recorte)
    rec_segmento = defaultdict(_novo_recorte)
    total_recortes = Decimal("0")

    with base_recortes_path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            ordens = int(row["ordens"])
            contratos = int(row["contratos_distintos"])
            valor = Decimal(row["valor_contratado_brl"])
            flags = {r: int(row[r]) for r in REGRAS_EXPOSICAO}
            total_recortes += valor

            chave_fin = row["finalidade"]
            chave_porte = (row["cd_categ_emitente"], row["porte_produtor"])
            chave_seg = row["segmento_if"]

            for mapa, chave in (
                (rec_finalidade, chave_fin),
                (rec_porte, chave_porte),
                (rec_segmento, chave_seg),
            ):
                b = mapa[chave]
                b["ordens"] += ordens
                b["contratos_soma_celulas"] += contratos
                b["valor_brl"] += valor
                for r in REGRAS_EXPOSICAO:
                    if flags[r]:
                        b["exp_val"][r] += valor

    if total_recortes != total_mun_ano:
        raise ValueError(
            f"Conservação monetária violada: mun_ano={total_mun_ano}, recortes={total_recortes}"
        )

    # Gravar evolucao_anual_2013_2023.csv
    anos = sorted(por_ano)
    evol_cols = (
        "ano", "ordens", "contratos_soma_municipal", "municipios_com_credito",
        "valor_772_brl", "valor_751_brl",
        "pct_sem_comp_brasil", "pct_sem_comp_9_ufs",
        "muns_exposto_3a_1km2", "pct_exp_3a_1km2_772", "pct_exp_3a_1km2_751",
        "muns_exposto_3a_10km2", "pct_exp_3a_10km2_772", "pct_exp_3a_10km2_751",
        "muns_exposto_ano_t_1km2", "pct_exp_ano_t_1km2_772", "pct_exp_ano_t_1km2_751",
        "muns_exposto_ano_t_10km2", "pct_exp_ano_t_10km2_772", "pct_exp_ano_t_10km2_751",
    )
    evol_linhas = []
    evol_lista = []
    for ano in anos:
        b = por_ano[ano]
        c_br = cob.get((ano, "BRASIL"), {"pct_sem_complemento": "0.00"})
        c_9 = cob.get((ano, "9_UFS_AMZ_LEGAL"), {"pct_sem_complemento": "0.00"})
        linha_dict = {
            "ano": ano,
            "ordens": b["ordens"],
            "contratos_soma_municipal": b["contratos_soma_mun"],
            "municipios_com_credito": b["muns_com_credito"],
            "valor_772_brl": _fmt_money(b["val_772"]),
            "valor_751_brl": _fmt_money(b["val_751"]),
            "pct_sem_comp_brasil": c_br["pct_sem_complemento"],
            "pct_sem_comp_9_ufs": c_9["pct_sem_complemento"],
        }
        for r in REGRAS_EXPOSICAO:
            suf = r.removeprefix("exposto_")
            linha_dict[f"muns_exposto_{suf}"] = b["muns_exp"][r]
            linha_dict[f"pct_exp_{suf}_772"] = _fmt_pct(b["exp_772"][r], b["val_772"])
            linha_dict[f"pct_exp_{suf}_751"] = _fmt_pct(b["exp_751"][r], b["val_751"])
        evol_lista.append(linha_dict)
        evol_linhas.append(tuple(linha_dict[c] for c in evol_cols))
    _gravar_csv(saida_dir / "evolucao_anual_2013_2023.csv", evol_cols, evol_linhas)

    # Gravar recortes
    def _exportar_recorte(mapa, nome_arquivo, cols_chave, format_chave):
        cols = (
            *cols_chave, "ordens", "contratos_soma_celulas",
            "valor_total_brl", "participacao_valor_pct",
            "valor_exp_3a_1km2_brl", "pct_exp_3a_1km2",
            "valor_exp_3a_10km2_brl", "pct_exp_3a_10km2",
            "valor_exp_ano_t_1km2_brl", "pct_exp_ano_t_1km2",
            "valor_exp_ano_t_10km2_brl", "pct_exp_ano_t_10km2",
        )
        linhas = []
        itens = []
        for chave, b in sorted(mapa.items(), key=lambda x: (-x[1]["valor_brl"], str(x[0]))):
            vals_chave = format_chave(chave)
            reg = dict(zip(cols_chave, vals_chave))
            reg.update({
                "ordens": b["ordens"],
                "contratos_soma_celulas": b["contratos_soma_celulas"],
                "valor_total_brl": _fmt_money(b["valor_brl"]),
                "participacao_valor_pct": _fmt_pct(b["valor_brl"], total_mun_ano),
                "valor_exp_3a_1km2_brl": _fmt_money(b["exp_val"]["exposto_3a_1km2"]),
                "pct_exp_3a_1km2": _fmt_pct(b["exp_val"]["exposto_3a_1km2"], b["valor_brl"]),
                "valor_exp_3a_10km2_brl": _fmt_money(b["exp_val"]["exposto_3a_10km2"]),
                "pct_exp_3a_10km2": _fmt_pct(b["exp_val"]["exposto_3a_10km2"], b["valor_brl"]),
                "valor_exp_ano_t_1km2_brl": _fmt_money(b["exp_val"]["exposto_ano_t_1km2"]),
                "pct_exp_ano_t_1km2": _fmt_pct(b["exp_val"]["exposto_ano_t_1km2"], b["valor_brl"]),
                "valor_exp_ano_t_10km2_brl": _fmt_money(b["exp_val"]["exposto_ano_t_10km2"]),
                "pct_exp_ano_t_10km2": _fmt_pct(b["exp_val"]["exposto_ano_t_10km2"], b["valor_brl"]),
            })
            itens.append(reg)
            linhas.append(tuple(reg[c] for c in cols))
        _gravar_csv(saida_dir / nome_arquivo, cols, linhas)
        return itens

    fins_lista = _exportar_recorte(rec_finalidade, "recorte_finalidade_2013_2023.csv", ("finalidade",), lambda k: (k,))
    portes_lista = _exportar_recorte(
        rec_porte, "recorte_porte_2013_2023.csv", ("cd_categ_emitente", "porte_produtor"), lambda k: k
    )
    segs_lista = _exportar_recorte(rec_segmento, "recorte_segmento_if_2013_2023.csv", ("segmento_if",), lambda k: (k,))

    # Gravar Top 10 municípios
    top_cols = (
        "posicao", "id_municipio", "municipio", "uf", "inclusao_parcial",
        "ordens_total", "contratos_soma_anual", "valor_total_brl", "participacao_valor_pct",
        "valor_exp_3a_1km2_brl", "pct_exp_3a_1km2", "anos_exp_3a_1km2",
        "valor_exp_3a_10km2_brl", "pct_exp_3a_10km2", "anos_exp_3a_10km2",
        "desmatamento_acumulado_2013_2023_km2",
    )
    ordenados_mun = sorted(por_mun.items(), key=lambda x: (-x[1]["valor_brl"], x[0]))[:10]
    top_linhas = []
    top_lista = []
    for pos, (mun, b) in enumerate(ordenados_mun, start=1):
        reg = {
            "posicao": pos,
            "id_municipio": mun,
            "municipio": b["municipio"],
            "uf": b["uf"],
            "inclusao_parcial": b["inclusao_parcial"],
            "ordens_total": b["ordens"],
            "contratos_soma_anual": b["contratos_soma_anual"],
            "valor_total_brl": _fmt_money(b["valor_brl"]),
            "participacao_valor_pct": _fmt_pct(b["valor_brl"], total_mun_ano),
            "valor_exp_3a_1km2_brl": _fmt_money(b["exp_val"]["exposto_3a_1km2"]),
            "pct_exp_3a_1km2": _fmt_pct(b["exp_val"]["exposto_3a_1km2"], b["valor_brl"]),
            "anos_exp_3a_1km2": b["exp_anos"]["exposto_3a_1km2"],
            "valor_exp_3a_10km2_brl": _fmt_money(b["exp_val"]["exposto_3a_10km2"]),
            "pct_exp_3a_10km2": _fmt_pct(b["exp_val"]["exposto_3a_10km2"], b["valor_brl"]),
            "anos_exp_3a_10km2": b["exp_anos"]["exposto_3a_10km2"],
            "desmatamento_acumulado_2013_2023_km2": _fmt_km2(b["desmatamento_acum_km2"]),
        }
        top_lista.append(reg)
        top_linhas.append(tuple(reg[c] for c in top_cols))
    _gravar_csv(saida_dir / "top10_municipios_2013_2023.csv", top_cols, top_linhas)

    resumo = {
        "nota_metodologica": (
            "Valores em reais nominais (R$). Contagens de contratos em agrupamentos acumulados "
            "são somas de contagens distintas por célula/município-ano e não são aditivas entre "
            "grupos nem equivalem a contratos únicos no período (ADR-0004)."
        ),
        "totais_2013_2023": {
            "valor_localizado_772_brl": _fmt_money(total_mun_ano),
            "valor_localizado_751_brl": _fmt_money(total_751),
            "exposicao_772": {
                r: {"valor_brl": _fmt_money(total_exp_772[r]), "pct": _fmt_pct(total_exp_772[r], total_mun_ano)}
                for r in REGRAS_EXPOSICAO
            },
            "exposicao_751": {
                r: {"valor_brl": _fmt_money(total_exp_751[r]), "pct": _fmt_pct(total_exp_751[r], total_751)}
                for r in REGRAS_EXPOSICAO
            },
        },
        "subperiodo_2020_2023": {
            "valor_localizado_772_brl": _fmt_money(sub_2020_2023["val_772"]),
            "valor_localizado_751_brl": _fmt_money(sub_2020_2023["val_751"]),
            "exposicao_772_pct": {
                r: _fmt_pct(sub_2020_2023["exp_772"][r], sub_2020_2023["val_772"])
                for r in REGRAS_EXPOSICAO
            },
            "exposicao_751_pct": {
                r: _fmt_pct(sub_2020_2023["exp_751"][r], sub_2020_2023["val_751"])
                for r in REGRAS_EXPOSICAO
            },
        },
        "evolucao_anual": evol_lista,
        "recorte_finalidade": fins_lista,
        "recorte_porte": portes_lista,
        "recorte_segmento_if": segs_lista,
        "top10_municipios": top_lista,
    }
    write_atomic(
        saida_dir / "resumo_analise_2013_2023.json",
        json.dumps(resumo, ensure_ascii=False, indent=2).encode("utf-8"),
    )
    return resumo


def gerar_graficos(resumo, figuras_dir):
    """Gera os 5 gráficos PNG limpos em figuras_dir para nota analítica e slides."""
    if not os.environ.get("MPLCONFIGDIR"):
        cache_dir = Path(gettempdir()) / "credito_rural_mpl_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ["MPLCONFIGDIR"] = str(cache_dir)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figuras_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.sans-serif": ["DejaVu Sans"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#cccccc",
        "axes.labelsize": 10,
        "axes.titlesize": 12,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    })

    evol = resumo["evolucao_anual"]
    anos = [int(r["ano"]) for r in evol]

    # 1. Evolução do valor localizado e % sem complemento nas 9 UFs
    fig, ax1 = plt.subplots(figsize=(10.5, 5.6), dpi=200)
    valores_bi = [float(r["valor_772_brl"]) / 1e9 for r in evol]
    pct_sem_comp = [float(r["pct_sem_comp_9_ufs"]) for r in evol]
    barras = ax1.bar(anos, valores_bi, color="#1f4e78", alpha=0.88, width=0.62, label="Crédito localizado (R$ bi nominais)")
    ax1.set_ylabel("Valor localizado na Amazônia Legal (R$ bi nominais)", color="#1f4e78", fontweight="bold")
    ax1.set_ylim(0, max(valores_bi) * 1.24)
    ax1.set_xticks(anos)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, v in zip(barras, valores_bi):
        ax1.text(bar.get_x() + bar.get_width() / 2, max(v * 0.25, 1.5), f"{v:.1f}", ha="center", va="center", fontsize=8.5, color="white", fontweight="bold")

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.plot(anos, pct_sem_comp, color="#d95f02", marker="o", linewidth=2.4, label="% sem município nas 9 UFs")
    ax2.set_ylabel("Parcela sem município no complemento — 9 UFs (%)", color="#d95f02", fontweight="bold")
    ax2.set_ylim(0, 88)
    for x, y in zip(anos, pct_sem_comp):
        ax2.text(x, y + 2.4, f"{y:.1f}%", ha="center", va="bottom", fontsize=8.5, color="#b24700", fontweight="bold")

    fig.suptitle("Amazônia Legal (2013–2023): valor localizado (R$ nominais) e parcela sem município", fontsize=13, fontweight="bold", y=0.97)
    ax1.set_title("O valor localizado cresceu em R$ nominais, mas a fração sem município nas 9 UFs saltou de 37,7% (2013) para 68,5% (2023)", fontsize=9.5, color="#444444", pad=12)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "Fonte: BCB/Sicor (crédito localizável no complemento, R$ nominais) e IBGE 2022 (772 municípios).", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(figuras_dir / "01_evolucao_valor_e_cobertura.png")
    plt.close(fig)

    # 2. Evolução anual nas 4 regras de exposição
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=200)
    series = [
        ("pct_exp_3a_1km2_772", "Principal: 3 anos anteriores ≥ 1 km² (97,1% no período)", "#1f4e78", "-o", 2.4),
        ("pct_exp_ano_t_1km2_772", "Sensib. janela: ano corrente t ≥ 1 km² (92,1%)", "#1b9e77", "--s", 2.0),
        ("pct_exp_3a_10km2_772", "Sensib. limiar: 3 anos anteriores ≥ 10 km² (83,8%)", "#d95f02", "-^", 2.2),
        ("pct_exp_ano_t_10km2_772", "Sensib. estrita: ano corrente t ≥ 10 km² (59,9%)", "#7570b3", ":D", 2.0),
    ]
    for campo, rotulo, cor, estilo, lw in series:
        ys = [float(r[campo]) for r in evol]
        ax.plot(anos, ys, estilo, color=cor, linewidth=lw, markersize=5.5, label=rotulo)
        ax.text(anos[-1] + 0.15, ys[-1], f"{ys[-1]:.1f}%", va="center", fontsize=8.5, color=cor, fontweight="bold")
    ax.set_xlim(2012.7, 2023.9)
    ax.set_ylim(38, 103)
    ax.set_xticks(anos)
    ax.set_ylabel("Parcela do valor contratado em municípios expostos (%)")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(loc="lower left", ncol=2, frameon=True, facecolor="white", framealpha=0.95, fontsize=8.5)
    fig.suptitle("Exposição do crédito rural ao desmatamento recente sob quatro regras (2013–2023)", fontsize=13, fontweight="bold", y=0.97)
    ax.set_title("Sensibilidade territorial (751 municípios integrais vs. 772): diferença máxima de −0,13 p.p. no acumulado (R$ nominais)", fontsize=9.5, color="#444444", pad=12)
    fig.text(0.01, 0.01, "Fonte: BCB/Sicor (772 mun., R$ nominais) e INPE/Prodes Digital 2023 (incremento florestal 2010–2023).", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(figuras_dir / "02_exposicao_sensibilidades_anual.png")
    plt.close(fig)

    # Helper para gráfico de barras agrupadas horizontais por recorte
    def _plot_recorte_ax(ax, itens, rotulo_fn, titulo):
        itens_ord = list(reversed(itens))
        y_pos = list(range(len(itens_ord)))
        h = 0.25
        v_p = [float(r["pct_exp_3a_1km2"]) for r in itens_ord]
        v_10 = [float(r["pct_exp_3a_10km2"]) for r in itens_ord]
        v_t10 = [float(r["pct_exp_ano_t_10km2"]) for r in itens_ord]
        ax.barh([y + h for y in y_pos], v_p, height=h, color="#1f4e78", label="t-3..t-1 ≥ 1 km² (principal)")
        ax.barh(y_pos, v_10, height=h, color="#d95f02", label="t-3..t-1 ≥ 10 km²")
        ax.barh([y - h for y in y_pos], v_t10, height=h, color="#7570b3", label="ano t ≥ 10 km²")
        ax.set_yticks(y_pos)
        ax.set_yticklabels([rotulo_fn(r) for r in itens_ord], fontsize=8.8)
        ax.set_xlim(0, 118)
        ax.set_xlabel("Crédito exposto (%)")
        ax.set_title(titulo, fontsize=10.5, fontweight="bold", pad=10)
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        for y, vp, v10, vt in zip(y_pos, v_p, v_10, v_t10):
            ax.text(vp + 1.2, y + h, f"{vp:.1f}%", va="center", fontsize=7.8, color="#1f4e78", fontweight="bold")
            ax.text(v10 + 1.2, y, f"{v10:.1f}%", va="center", fontsize=7.8, color="#b24700")
            ax.text(vt + 1.2, y - h, f"{vt:.1f}%", va="center", fontsize=7.8, color="#5b5499")

    # 3. Finalidade e Porte do Produtor
    fig, (ax_fin, ax_por) = plt.subplots(1, 2, figsize=(13.4, 6.2), dpi=200)
    _plot_recorte_ax(
        ax_fin,
        resumo["recorte_finalidade"],
        lambda r: f"{r['finalidade']}\n(R$ {float(r['valor_total_brl'])/1e9:.2f} bi)",
        "Por finalidade do crédito",
    )
    nomes_porte = {
        "4444": "Grande Produtor (4444)",
        "3333": "Médio Produtor (3333)",
        "2222": "Pequeno Produtor (2222)",
        "8888": "Repasse Coop. Central (8888)",
        "7777": "Repasse Coop. Singular (7777)",
        "5555": "Todas Categorias (5555)",
    }
    def _lbl_porte(r):
        cod = r["cd_categ_emitente"]
        val_m = float(r["valor_total_brl"]) / 1e6
        val_txt = f"R$ {val_m/1e3:.2f} bi" if val_m >= 1000 else f"R$ {val_m:.1f} mi"
        return f"{nomes_porte.get(cod, r['porte_produtor'])}\n({val_txt})"

    _plot_recorte_ax(ax_por, resumo["recorte_porte"], _lbl_porte, "Por porte do produtor (preservando 5555/7777/8888)")
    handles, labels = ax_por.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.935), ncol=3, frameon=False, fontsize=9.2)
    fig.suptitle("Exposição por finalidade e porte do produtor na Amazônia Legal (2013–2023)", fontsize=13, fontweight="bold", y=0.98)
    fig.text(0.01, 0.01, "Fonte: BCB/Sicor (universo localizável, R$ nominais) e INPE/Prodes Digital 2023. Categorias 5555/7777/8888 ocorreram apenas entre 2013 e 2017.", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.89))
    fig.savefig(figuras_dir / "03_exposicao_por_finalidade_porte.png")
    plt.close(fig)

    # 4. Segmento da IF
    nomes_seg = {
        "BANCO PÚBLICO": "Banco Público",
        "BANCO PRIVADO": "Banco Privado",
        "COOPERATIVA DE CRÉDITO": "Cooperativa de Crédito",
        "BANCO COOPERATIVO": "Banco Cooperativo",
        "SOCIEDADE DE CRÉDITO, FINANCIAMENTO E INVESTIMENTO": "SCFI (Financeiras)",
        "BANCO DE DESENVOLVIMENTO E AGÊNCIA DE FOMENTO": "Banco Desenv. / Fomento",
    }
    def _lbl_seg(r):
        val_m = float(r["valor_total_brl"]) / 1e6
        val_txt = f"R$ {val_m/1e3:.2f} bi" if val_m >= 1000 else f"R$ {val_m:.1f} mi"
        return f"{nomes_seg.get(r['segmento_if'], r['segmento_if'])}\n({val_txt})"

    fig, ax = plt.subplots(figsize=(11.0, 6.2), dpi=200)
    _plot_recorte_ax(ax, resumo["recorte_segmento_if"], _lbl_seg, "Comparação entre regra principal e sensibilidades (R$ nominais)")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.935), ncol=3, frameon=False, fontsize=9)
    fig.suptitle("Exposição por tipo de instituição financeira na Amazônia Legal (2013–2023)", fontsize=13, fontweight="bold", y=0.98)
    fig.text(0.01, 0.01, "Fonte: BCB/Sicor (R$ nominais) e INPE/Prodes Digital 2023. Atenção ao viés: em 2023, 91,48% do valor de bancos privados nas 9 UFs ficou sem município.", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.88))
    fig.savefig(figuras_dir / "04_exposicao_por_segmento_if.png")
    plt.close(fig)

    # 5. Top 10 municípios
    top10 = list(reversed(resumo["top10_municipios"]))
    fig, ax = plt.subplots(figsize=(11.0, 5.8), dpi=200)
    y_pos = list(range(len(top10)))
    exp_bi = [float(r["valor_exp_3a_1km2_brl"]) / 1e9 for r in top10]
    nao_exp_bi = [(float(r["valor_total_brl"]) - float(r["valor_exp_3a_1km2_brl"])) / 1e9 for r in top10]
    ax.barh(y_pos, exp_bi, color="#1f4e78", label="Exposto (t-3..t-1 ≥ 1 km²)")
    ax.barh(y_pos, nao_exp_bi, left=exp_bi, color="#b8c9d9", label="Abaixo do limiar de 1 km²")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{r['municipio']} ({r['uf']})" for r in top10], fontsize=9.2)
    max_x = max(float(r["valor_total_brl"]) / 1e9 for r in top10)
    ax.set_xlim(0, max_x * 1.38)
    ax.set_xlabel("Valor contratado localizado em 2013–2023 (R$ bi nominais)")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    for y, r in zip(y_pos, top10):
        tot_b = float(r["valor_total_brl"]) / 1e9
        pct_e = float(r["pct_exp_3a_1km2"])
        desm = float(r["desmatamento_acumulado_2013_2023_km2"])
        ax.text(tot_b + 0.08, y, f"R$ {tot_b:.2f} bi ({pct_e:.0f}% exp. | {desm:.0f} km²)", va="center", fontsize=8.3, color="#222222")
    ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=9)
    fig.suptitle("Top 10 municípios por crédito rural localizado na Amazônia Legal (2013–2023)", fontsize=13, fontweight="bold", y=0.97)
    ax.set_title("Volume total localizado (R$ nominais), parcela exposta (t-3..t-1 ≥ 1 km²) e desmatamento acumulado 2013–2023", fontsize=9.5, color="#444444", pad=10)
    fig.text(0.01, 0.01, "Fonte: BCB/Sicor (crédito localizável no complemento, R$ nominais) e INPE/Prodes Digital 2023.", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(figuras_dir / "05_top10_municipios_credito.png")
    plt.close(fig)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base-municipio-ano", type=Path, default=Path("data/processed/base_municipio_ano.csv"))
    cli.add_argument("--base-recortes", type=Path, default=Path("data/processed/base_credito_recortes_municipio_ano.csv"))
    cli.add_argument("--cobertura", type=Path, default=Path("data/processed/cobertura_sicor_anual_2013_2023.csv"))
    cli.add_argument("--saida-tabelas", type=Path, default=Path("data/processed/analise"))
    cli.add_argument("--saida-figuras", type=Path, default=Path("docs/figuras"))
    cli.add_argument("--sem-graficos", action="store_true", help="Gera apenas tabelas e JSON sem PNGs.")
    args = cli.parse_args(argv)

    resumo = calcular_analise(
        args.base_municipio_ano, args.base_recortes, args.cobertura, args.saida_tabelas
    )
    if not args.sem_graficos:
        gerar_graficos(resumo, args.saida_figuras)
    print(json.dumps({
        "totais_2013_2023": resumo["totais_2013_2023"],
        "subperiodo_2020_2023": resumo["subperiodo_2020_2023"],
        "top3_municipios": [
            {"municipio": r["municipio"], "uf": r["uf"], "valor_total_brl": r["valor_total_brl"]}
            for r in resumo["top10_municipios"][:3]
        ],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
