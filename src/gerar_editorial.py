"""Gera o ensaio visual interativo (Folio Editorial) em editorial/index.html
a partir do template base e dos dados reais de app/data/painel_dados.json.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = Path("/Users/joao_asp/Downloads/folio_amazonia-main/index.html")
DADOS_PATH = ROOT / "app" / "data" / "painel_dados.json"
OUT_PATH = ROOT / "editorial" / "index.html"

BLOCO_UF = {
    "MT": "MT e RO",
    "RO": "MT e RO",
    "PA": "PA e AP",
    "AP": "PA e AP",
    "MA": "Maranhão",
    "TO": "TO, AM, AC e RR",
    "AM": "TO, AM, AC e RR",
    "AC": "TO, AM, AC e RR",
    "RR": "TO, AM, AC e RR",
}

BLOCOS_ORDEM = ["MT e RO", "PA e AP", "Maranhão", "TO, AM, AC e RR"]


def carregar_dados() -> dict:
    return json.loads(DADOS_PATH.read_text(encoding="utf-8"))


def construir_payload(d: dict) -> dict:
    municipios = d["municipios"]  # [cod, nome, uf, parcial]
    n_mun = len(municipios)
    ano_min = d["meta"]["ano_min"]
    total_anos = d["meta"]["ano_max"] - ano_min + 1

    # Grade mun x ano
    grade = {}
    for item in d["mun_ano"]:
        m_idx, a_off, desm_ano, desm_3a, bitmask, contratos, ordens, val_cent = item
        grade[(m_idx, a_off)] = {
            "desm_ano": desm_ano,
            "desm_3a": desm_3a,
            "bitmask": bitmask,
            "contratos": contratos,
            "val": val_cent,
        }

    total_val_cent = sum(v["val"] for v in grade.values())
    total_val_bi = total_val_cent / 1e11

    # 1. Hero Matrix (772 municípios)
    bloco_mun_count = defaultdict(int)
    bloco_val = defaultdict(int)
    parcial_count = 0
    for m_idx, (_, _, uf, parcial) in enumerate(municipios):
        bloco = BLOCO_UF[uf]
        bloco_mun_count[bloco] += 1
        if parcial:
            parcial_count += 1
        for a in range(total_anos):
            cel = grade.get((m_idx, a))
            if cel:
                bloco_val[bloco] += cel["val"]

    # Exposição dos municípios em 2023 (a_off = 10)
    mun_exp_10_2023 = 0
    mun_exp_1a10_2023 = 0
    mun_abaixo_2023 = 0
    for m_idx in range(n_mun):
        cel = grade.get((m_idx, total_anos - 1))
        bm = cel["bitmask"] if cel else 0
        if bm & 2:
            mun_exp_10_2023 += 1
        elif bm & 1:
            mun_exp_1a10_2023 += 1
        else:
            mun_abaixo_2023 += 1

    hero_matrix = {
        "total": n_mun,
        "region": [{"name": b, "count": bloco_mun_count[b]} for b in BLOCOS_ORDEM],
        "assetSize": [
            {"name": "Intenso (≥ 10 km² em 2023)", "count": mun_exp_10_2023},
            {"name": "Moderado (1 a 10 km²)", "count": mun_exp_1a10_2023},
            {"name": "Abaixo de 1 km²", "count": mun_abaixo_2023},
        ],
        "role": [
            {"name": "100% na Amazônia Legal", "count": n_mun - parcial_count},
            {"name": "Parciais no Maranhão", "count": parcial_count},
        ],
    }

    # 2. Composição por finalidade e tabela por bloco regional
    fin_tot = defaultdict(int)
    fin_exp = [defaultdict(int) for _ in range(4)]
    por_tot = defaultdict(int)
    por_exp = [defaultdict(int) for _ in range(4)]
    seg_tot = defaultdict(int)
    seg_exp = [defaultdict(int) for _ in range(4)]
    ano_seg = defaultdict(lambda: defaultdict(int))

    for m, a, f, p, s, _ord, _cont, val in d["recortes"]:
        cel = grade.get((m, a))
        bm = cel["bitmask"] if cel else 0
        fin_tot[f] += val
        por_tot[p] += val
        seg_tot[s] += val
        ano_seg[ano_min + a][s] += val
        for bit in range(4):
            if bm & (1 << bit):
                fin_exp[bit][f] += val
                por_exp[bit][p] += val
                seg_exp[bit][s] += val

    cores_fin = [
        ("var(--violet)", "var(--on-violet)"),
        ("var(--vermilion)", "var(--on-vermilion)"),
        ("var(--magenta)", "var(--on-magenta)"),
        ("var(--ink)", "var(--paper)"),
    ]
    sample_function = []
    for idx, nome in enumerate(d["finalidades"]):
        pct = round((fin_tot[idx] / total_val_cent) * 100, 1)
        cor, txt = cores_fin[idx % len(cores_fin)]
        sample_function.append({"name": nome, "value": pct, "color": cor, "text": txt})

    sample_region = []
    for b in BLOCOS_ORDEM:
        val_bi = round(bloco_val[b] / 1e11, 2)
        share = round((bloco_val[b] / total_val_cent) * 100, 1)
        sample_region.append({
            "region": b,
            "n": bloco_mun_count[b],
            "share": share,
            "medianBook": val_bi,
        })

    # 3. Dumbbell: Regra 1 km² (y2024) vs Regra 10 km² (y2026) por recorte
    def pct_val(num: int, den: int) -> float:
        return round((num / den) * 100, 1) if den else 0.0

    dumbbell_items = [
        ("Comercialização", pct_val(fin_exp[0][2], fin_tot[2]), pct_val(fin_exp[1][2], fin_tot[2])),
        ("Banco Privado", pct_val(seg_exp[0][1], seg_tot[1]), pct_val(seg_exp[1][1], seg_tot[1])),
        ("Grande Produtor", pct_val(por_exp[0][0], por_tot[0]), pct_val(por_exp[1][0], por_tot[0])),
        ("Médio Produtor", pct_val(por_exp[0][1], por_tot[1]), pct_val(por_exp[1][1], por_tot[1])),
        ("Custeio", pct_val(fin_exp[0][1], fin_tot[1]), pct_val(fin_exp[1][1], fin_tot[1])),
        ("Cooperativa de Crédito", pct_val(seg_exp[0][2], seg_tot[2]), pct_val(seg_exp[1][2], seg_tot[2])),
        ("Banco Público", pct_val(seg_exp[0][0], seg_tot[0]), pct_val(seg_exp[1][0], seg_tot[0])),
        ("Pequeno Produtor", pct_val(por_exp[0][2], por_tot[2]), pct_val(por_exp[1][2], por_tot[2])),
    ]
    priorities = [{"item": nome, "y2024": r1, "y2026": r10} for nome, r1, r10 in dumbbell_items]

    # 4. Barras com numerais rotacionados (3 regras por recorte)
    tot_r = [0, 0, 0, 0]
    for cel in grade.values():
        for bit in range(4):
            if cel["bitmask"] & (1 << bit):
                tot_r[bit] += cel["val"]

    risk_limits = {
        "maxAll": 100,
        "labels": ["Recente (≥ 1 km²)", "Intenso (≥ 10 km²)", "No ano intenso (≥ 10 km²)"],
        "colors": ["var(--violet)", "var(--vermilion)", "var(--magenta)"],
        "regions": {
            "Amazônia Legal": {
                "n": 772,
                "values": [
                    round((tot_r[0] / total_val_cent) * 100, 1),
                    round((tot_r[1] / total_val_cent) * 100, 1),
                    round((tot_r[3] / total_val_cent) * 100, 1),
                ],
            },
            "Grande Produtor": {
                "n": 83,
                "values": [
                    pct_val(por_exp[0][0], por_tot[0]),
                    pct_val(por_exp[1][0], por_tot[0]),
                    pct_val(por_exp[3][0], por_tot[0]),
                ],
            },
            "Médio Produtor": {
                "n": 55,
                "values": [
                    pct_val(por_exp[0][1], por_tot[1]),
                    pct_val(por_exp[1][1], por_tot[1]),
                    pct_val(por_exp[3][1], por_tot[1]),
                ],
            },
            "Pequeno Produtor": {
                "n": 54,
                "values": [
                    pct_val(por_exp[0][2], por_tot[2]),
                    pct_val(por_exp[1][2], por_tot[2]),
                    pct_val(por_exp[3][2], por_tot[2]),
                ],
            },
            "Banco Público": {
                "n": 147,
                "values": [
                    pct_val(seg_exp[0][0], seg_tot[0]),
                    pct_val(seg_exp[1][0], seg_tot[0]),
                    pct_val(seg_exp[3][0], seg_tot[0]),
                ],
            },
        },
    }

    # 5. Linha no scroll: % sem município no Sicor (9 UFs, 2013-2023)
    regulation_line = []
    for ano in range(ano_min, d["meta"]["ano_max"] + 1):
        cob = d["cobertura_9_ufs"][str(ano)]
        regulation_line.append({"year": ano, "value": round(cob["pct_sem_complemento"], 1)})

    regulation_events = [
        {
            "id": "ev-2013",
            "pos": 2013,
            "date": "2013",
            "short": "Início da série",
            "title": "37,7% sem código municipal no início da série do Sicor",
            "summary": "Em 2013, o complemento municipal público cobria cerca de 62,3% do valor nas 9 UFs da Amazônia Legal, com R$ 11,95 bi localizados nos 772 municípios.",
            "why": "Desde o primeiro ano, o dado público do Banco Central identifica município apenas para operações públicas, equalizadas ou com Proagro.",
        },
        {
            "id": "ev-2016",
            "pos": 2016,
            "date": "2016",
            "short": "Piso do volume",
            "title": "Menor volume localizado da década (R$ 9,80 bi)",
            "summary": "O volume localizável recuou para R$ 9,80 bilhões nominais, enquanto a parcela sem município chegou a 40,0% nas 9 UFs.",
            "why": "Mesmo no vale de contratações, a exposição municipal pela regra principal (≥ 1 km²) atingiu 97,62% — o maior nível da série.",
        },
        {
            "id": "ev-2019",
            "pos": 2019,
            "date": "2019",
            "short": "Passa de 50%",
            "title": "Maioria do crédito nas 9 UFs deixa de informar município",
            "summary": "A fatia sem código municipal cruzou a marca de metade do volume (52,8%), acompanhando o crescimento de fontes livres e LCA não controlada.",
            "why": "Esse ponto marca a virada estrutural do viés de cobertura: bancos privados e médios produtores passam a sair cada vez mais do universo localizável.",
        },
        {
            "id": "ev-2021",
            "pos": 2021,
            "date": "2021",
            "short": "Salto pós-2020",
            "title": "Volume localizado salta para R$ 23,8 bi e lacuna chega a 61,7%",
            "summary": "O crédito localizado avançou forte em reais nominais entre 2020 e 2021, mas o crédito fora do complemento municipal cresceu ainda mais rápido.",
            "why": "Reforça por que todo percentual deste estudo precisa informar explicitamente o denominador: crédito com município identificado.",
        },
        {
            "id": "ev-2023",
            "pos": 2023,
            "date": "2023",
            "short": "Pico de 68,5%",
            "title": "68,46% sem município em 2023 nas 9 UFs analisadas",
            "summary": "No último ano da série, o volume localizado chegou a R$ 27,31 bi, mas 91,48% do crédito de bancos privados e 83,25% de médios produtores não tinham município no dado público.",
            "why": "Aponta diretamente para o principal próximo passo do MVP: integrar dados espaciais de glebas/CAR para fechar a lacuna de cobertura.",
        },
    ]

    # 6. Scrollytelling em colunas empilhadas (2013-2023 por segmento de banco, R$ bi)
    vol_years = []
    for ano in range(ano_min, d["meta"]["ano_max"] + 1):
        pub = round(ano_seg[ano][0] / 1e11, 2)
        priv = round(ano_seg[ano][1] / 1e11, 2)
        coop = round(ano_seg[ano][2] / 1e11, 2)
        outros = round((ano_seg[ano][3] + ano_seg[ano][4] + ano_seg[ano][5]) / 1e11, 2)
        tot = round(pub + priv + coop + outros, 2)
        vol_years.append({
            "year": str(ano),
            "loans": pub,
            "green": priv,
            "scf": coop,
            "trans": outros,
            "total": tot,
            "est": False,
        })

    volume = {
        "series": [
            {"key": "loans", "label": "Banco Público", "color": "var(--violet)"},
            {"key": "green", "label": "Banco Privado", "color": "var(--vermilion)"},
            {"key": "scf", "label": "Cooperativa", "color": "var(--magenta)"},
            {"key": "trans", "label": "Banco Coop. / Outros", "color": "var(--ink)"},
        ],
        "years": vol_years,
    }

    # 7. Heatmap: 9 UFs x 4 regras + Média das 4 regras
    uf_tot = defaultdict(int)
    uf_exp = [defaultdict(int) for _ in range(4)]
    for m_idx, (_, _, uf, _) in enumerate(municipios):
        for a in range(total_anos):
            cel = grade.get((m_idx, a))
            if not cel or cel["val"] == 0:
                continue
            uf_tot[uf] += cel["val"]
            for bit in range(4):
                if cel["bitmask"] & (1 << bit):
                    uf_exp[bit][uf] += cel["val"]

    uf_nomes = {
        "MT": "Mato Grosso (MT)",
        "PA": "Pará (PA)",
        "RO": "Rondônia (RO)",
        "MA": "Maranhão (MA)",
        "TO": "Tocantins (TO)",
        "AM": "Amazonas (AM)",
        "AC": "Acre (AC)",
        "RR": "Roraima (RR)",
        "AP": "Amapá (AP)",
    }
    ufs_ord = sorted(uf_nomes.keys(), key=lambda u: uf_tot[u], reverse=True)
    hm_rows = []
    for u in ufs_ord:
        r0 = round(pct_val(uf_exp[0][u], uf_tot[u]))
        r1 = round(pct_val(uf_exp[1][u], uf_tot[u]))
        r2 = round(pct_val(uf_exp[2][u], uf_tot[u]))
        r3 = round(pct_val(uf_exp[3][u], uf_tot[u]))
        med = round((r0 + r1 + r2 + r3) / 4)
        hm_rows.append({"sector": uf_nomes[u], "vals": [r0, r1, r2, r3, med]})

    exposure = {
        "cols": ["3 anos ≥ 1 km²", "3 anos ≥ 10 km²", "No ano ≥ 1 km²", "No ano ≥ 10 km²", "Média 4 regras"],
        "rows": hm_rows,
    }

    # 8. Waffle 10x10: Cobertura municipal em 2023 nas 9 UFs (valores verificados de docs/limitacoes.md)
    waffle = {
        "Total 9 UFs": {"verified": 32, "estimated": 0, "none": 68},
        "Pequeno Produtor": {"verified": 71, "estimated": 0, "none": 29},
        "Grande Produtor": {"verified": 32, "estimated": 0, "none": 68},
        "Médio Produtor": {"verified": 17, "estimated": 0, "none": 83},
        "Banco Privado": {"verified": 9, "estimated": 0, "none": 91},
    }

    # Diverging bars (abaixo do limiar vs exposto) para as 4 regras + referência CPI (imóvel/CAR)
    r0_tot = round((tot_r[0] / total_val_cent) * 100)
    r2_tot = round((tot_r[2] / total_val_cent) * 100)
    r1_tot = round((tot_r[1] / total_val_cent) * 100)
    r3_tot = round((tot_r[3] / total_val_cent) * 100)
    likert = [
        {"id": 1, "text": "Regra principal: 3 anos ≥ 1 km² (município, Amazônia Legal)", "vals": [100 - r0_tot, 0, 0, 0, r0_tot]},
        {"id": 2, "text": "Sensibilidade: mesmo ano ≥ 1 km² (município, Amazônia Legal)", "vals": [100 - r2_tot, 0, 0, 0, r2_tot]},
        {"id": 3, "text": "Critério intenso: 3 anos ≥ 10 km² (município, Amazônia Legal)", "vals": [100 - r1_tot, 0, 0, 0, r1_tot]},
        {"id": 4, "text": "Critério estrito: mesmo ano ≥ 10 km² (município, Amazônia Legal)", "vals": [100 - r3_tot, 0, 0, 0, r3_tot]},
        {"id": 5, "text": "Referência CPI/PUC-Rio: imóvel rural com CAR (Brasil, 2020–24)", "vals": [64, 0, 0, 0, 36]},
    ]

    # 9. Scatter + OLS: Top 35 municípios por crédito localizado (x = perda acumulada km² cap 1000? Não: escala real!)
    mun_stats = []
    for m_idx, (cod, nome, uf, parcial) in enumerate(municipios):
        val_tot = 0
        val_r0 = 0
        val_r1 = 0
        desm_acum = 0.0
        serie_anual = []
        for a in range(total_anos):
            cel = grade.get((m_idx, a))
            v = cel["val"] if cel else 0
            val_tot += v
            serie_anual.append(round(v / 1e8, 1))  # R$ milhões
            if cel:
                desm_acum += cel["desm_ano"]
                if cel["bitmask"] & 1:
                    val_r0 += v
                if cel["bitmask"] & 2:
                    val_r1 += v
        mun_stats.append({
            "cod": cod,
            "nome": nome,
            "uf": uf,
            "bloco": BLOCO_UF[uf],
            "parcial": parcial,
            "val_mi": round(val_tot / 1e8, 1),
            "val_bi": round(val_tot / 1e11, 2),
            "pct_r0": round((val_r0 / val_tot) * 100, 1) if val_tot else 0.0,
            "pct_r1": round((val_r1 / val_tot) * 100, 1) if val_tot else 0.0,
            "desm_km2": round(desm_acum, 1),
            "serie": serie_anual,
        })

    mun_stats.sort(key=lambda x: x["val_mi"], reverse=True)
    top30 = mun_stats[:30]

    # Para o scatter, pegamos os 30 líderes e normalizamos visualmente os eixos dentro de limites limpos
    scatter_deals = []
    for idx, m in enumerate(top30, start=1):
        uf_cat = m["uf"] if m["uf"] in {"MT", "PA", "RO", "MA"} else "Outras UFs"
        scatter_deals.append({
            "id": idx,
            "name": f"{m['nome']} ({m['uf']})",
            "sector": uf_cat,
            "score": round(min(m["desm_km2"], 3500.0), 1),  # perda acumulada km²
            "bps": round(m["val_bi"], 2),  # crédito localizado R$ bi
        })

    pricing = {
        "sectors": [
            {"name": "MT", "color": "var(--violet)", "shape": "circle"},
            {"name": "PA", "color": "var(--vermilion)", "shape": "square"},
            {"name": "RO", "color": "var(--magenta)", "shape": "triangle"},
            {"name": "MA", "color": "var(--ink)", "shape": "diamond"},
            {"name": "Outras UFs", "color": "var(--ink-3)", "shape": "hollow"},
        ],
        "deals": scatter_deals,
    }

    # 10. Outlook bars + Tabela pesquisável dos 30 municípios líderes
    outlook_bars = {
        "maxAll": 100,
        "labels": ["3 anos ≥ 1 km²", "3 anos ≥ 10 km²", "No ano ≥ 10 km²"],
        "colors": ["var(--vermilion)", "var(--violet)", "var(--magenta)"],
        "values": [
            round((tot_r[0] / total_val_cent) * 100, 1),
            round((tot_r[1] / total_val_cent) * 100, 1),
            round((tot_r[3] / total_val_cent) * 100, 1),
        ],
    }

    markets = []
    for m in top30:
        v2013 = m["serie"][0]
        v2023 = m["serie"][-1]
        delta_pct = round(((v2023 - v2013) / v2013) * 100, 0) if v2013 > 0 else 0
        markets.append({
            "market": f"{m['nome']} ({m['uf']})",
            "region": m["bloco"],
            "n": m["val_mi"],
            "policy": round(m["pct_r0"]),
            "share": m["pct_r1"],
            "bps": round(m["desm_km2"]),
            "delta": delta_pct,
            "trend": m["serie"],
        })

    return {
        "sections": [
            {"id": "s01", "num": "01", "short": "Visão Geral", "folioL": "002", "folioR": "003"},
            {"id": "s02", "num": "02", "short": "Composição", "folioL": "004", "folioR": "005"},
            {"id": "s03", "num": "03", "short": "Limiares", "folioL": "006", "folioR": "007"},
            {"id": "s04", "num": "04", "short": "Recortes", "folioL": "008", "folioR": "009"},
            {"id": "s05", "num": "05", "short": "Cobertura Sicor", "folioL": "010", "folioR": "011"},
            {"id": "s06", "num": "06", "short": "Evolução Anual", "folioL": "012", "folioR": "013"},
            {"id": "s07", "num": "07", "short": "Mapa por UF", "folioL": "014", "folioR": "015"},
            {"id": "s08", "num": "08", "short": "Viés e CPI", "folioL": "016", "folioR": "017"},
            {"id": "s09", "num": "09", "short": "Dispersão", "folioL": "018", "folioR": "019"},
            {"id": "s10", "num": "10", "short": "Municípios", "folioL": "020", "folioR": "021"},
        ],
        "palette": ["var(--violet)", "var(--vermilion)", "var(--magenta)", "var(--ink)", "var(--neutral-data)"],
        "heroMatrix": hero_matrix,
        "sampleFunction": sample_function,
        "sampleRegion": sample_region,
        "priorities": priorities,
        "riskLimits": risk_limits,
        "regulationLine": regulation_line,
        "regulationEvents": regulation_events,
        "volume": volume,
        "exposure": exposure,
        "waffle": waffle,
        "likert": likert,
        "pricing": pricing,
        "outlookBars": outlook_bars,
        "markets": markets,
    }


def gerar_html() -> None:
    d = carregar_dados()
    payload = construir_payload(d)
    html = TEMPLATE_PATH.read_text(encoding="utf-8")

    # 1. Idioma, meta tags e tema padrão forest-ochre
    html = html.replace('<html lang="en-GB">', '<html lang="pt-BR">')
    html = html.replace('<meta name="theme-color" content="#6C50F6">', '<meta name="theme-color" content="#24432E">')
    html = html.replace("var t = 'lavender-press';", "var t = 'forest-ochre';")
    html = html.replace("const DEFAULT_THEME = 'lavender-press';", "const DEFAULT_THEME = 'forest-ochre';")
    html = html.replace("'folio.theme.v1'", "'folio.amazonia.theme.v1'")
    html = html.replace(
        "<title>Folio – Interactive Data Visualization &amp; Dashboard Template</title>",
        "<title>Amazônia Legal · Crédito Rural e Desmatamento (2013–2023)</title>",
    )

    # 2. Header band & masthead
    html = html.replace("Skip to content", "Ir para o conteúdo")
    html = html.replace('<span class="band-running" id="bandTitle">Overview</span>', '<span class="band-running" id="bandTitle">Visão Geral</span>')
    html = html.replace('<span class="logotype-brand">folio</span><span class="logotype-rule"></span><span class="logotype-title">Data Visualization</span><span class="logotype-year">Template</span>',
                        '<span class="logotype-brand">amazônia</span><span class="logotype-rule"></span><span class="logotype-title">Crédito Rural</span><span class="logotype-year">2013–2023</span>')
    html = html.replace('<span class="pager-label">Section</span>', '<span class="pager-label">Seção</span>')
    html = html.replace('<span class="band-btn-label">Control panel</span>', '<span class="band-btn-label">Temas</span>')
    html = html.replace('<h2 id="themePanelTitle">Control panel</h2>', '<h2 id="themePanelTitle">Aparência e temas</h2>')
    html = html.replace('<p class="mono-meta">Colour theme</p>', '<p class="mono-meta">Tema visual</p>')
    html = html.replace('<p class="theme-panel-lede">Recolours every page, chart and control. Layout stays the same.</p>',
                        '<p class="theme-panel-lede">Altera a paleta de todas as seções e gráficos preservando o contraste WCAG AA.</p>')
    html = html.replace('Reset to default', 'Restaurar padrão')
    html = html.replace('Saved on this device', 'Salvo neste navegador')
    html = html.replace('<span>Close</span>', '<span>Fechar</span>')

    # 3. Seção 01 (Hero)
    html = html.replace(
        "Remixable Dashboard Showcase · 10 Interactive Charts · 7 Themes · Sample Dataset (412 records)",
        "Estudo Descritivo (Não Causal) · 772 Municípios · Sicor/BCB + Prodes/INPE · 2013–2023",
    )
    html = html.replace('<p class="kicker">01 — Overview</p>', '<p class="kicker">01 — Visão geral</p>')
    html = html.replace(
        """                <span class="line"><span class="line-inner">Interactive data</span></span>
                <span class="line"><span class="line-inner">visualizations built</span></span>
                <span class="line"><span class="line-inner">to remix &amp; share.</span></span>""",
        """                <span class="line"><span class="line-inner">Crédito rural</span></span>
                <span class="line"><span class="line-inner">e desmatamento</span></span>
                <span class="line"><span class="line-inner">na Amazônia Legal.</span></span>""",
    )
    html = html.replace(
        """              Folio is an interactive data visualization and editorial dashboard template built with responsive SVG charts, live filters, scrollytelling columns, and accessible data tables. Explore this 412-record sample benchmark across 64 markets, switch among 7 high-contrast themes in the control panel, or swap in your own dataset to publish a custom report.""",
        """              Entre 2013 e 2023, os microdados públicos do Banco Central (Sicor) permitem localizar R$ 192,76 bilhões em crédito rural nos 772 municípios da Amazônia Legal. Sob o critério operacional de 1 km² de perda florestal nos três anos anteriores, 97,08% desse valor foi registrado em municípios expostos — uma medida descritiva de concentração territorial, não de causalidade.""",
    )
    html = html.replace("Unit matrix chart, one square per sample record", "Matriz unitária: um quadrado por município da Amazônia Legal (772)")
    html = html.replace(
        """                <button type="button" class="seg-btn" data-matrix-mode="all" aria-pressed="true">All</button>
                <button type="button" class="seg-btn" data-matrix-mode="region" aria-pressed="false">Region</button>
                <button type="button" class="seg-btn" data-matrix-mode="assetSize" aria-pressed="false">Tier</button>
                <button type="button" class="seg-btn" data-matrix-mode="role" aria-pressed="false">Segment</button>""",
        """                <button type="button" class="seg-btn" data-matrix-mode="all" aria-pressed="true">Todos</button>
                <button type="button" class="seg-btn" data-matrix-mode="region" aria-pressed="false">Blocos UF</button>
                <button type="button" class="seg-btn" data-matrix-mode="assetSize" aria-pressed="false">Exposição 2023</button>
                <button type="button" class="seg-btn" data-matrix-mode="role" aria-pressed="false">Fronteira MA</button>""",
    )
    html = html.replace(
        """            <div class="kpi-cell">
              <span class="kpi-num num" data-countup="412" data-decimals="0" aria-label="412">412</span>
              <span class="kpi-cap">sample records rendered live in the interactive unit chart</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" data-countup="64" data-decimals="0" aria-label="64">64</span>
              <span class="kpi-cap">global markets indexed across four geographic regions</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" aria-label="$1.84tn">$<span data-countup="1.84" data-decimals="2">1.84</span>tn</span>
              <span class="kpi-cap">sample multi-year benchmark volume (forecast interval)</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" aria-label="14.1%"><span data-countup="14.1" data-decimals="1">14.1</span>%</span>
              <span class="kpi-cap">headline adoption rate in sample dataset (baseline: 9.6 %)</span>
              <span class="kpi-delta num">↑ 4.5 pp</span>
            </div>""",
        """            <div class="kpi-cell">
              <span class="kpi-num num" data-countup="772" data-decimals="0" aria-label="772">772</span>
              <span class="kpi-cap">municípios oficiais da Amazônia Legal (IBGE 2022)</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" aria-label="R$ 192,76 bi">R$ <span data-countup="192.76" data-decimals="2">192,76</span>bi</span>
              <span class="kpi-cap">crédito rural localizável (2013–2023, valores nominais)</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" aria-label="97,1%"><span data-countup="97.1" data-decimals="1">97,1</span>%</span>
              <span class="kpi-cap">em municípios acima do limiar operacional (≥ 1 km² em 3 anos)</span>
              <span class="kpi-delta num">83,8% no corte ≥ 10 km²</span>
            </div>
            <div class="kpi-cell">
              <span class="kpi-num num" aria-label="68,5%"><span data-countup="68.5" data-decimals="1">68,5</span>%</span>
              <span class="kpi-cap">do crédito nas 9 UFs sem município no dado público em 2023</span>
              <span class="kpi-delta num">↑ 30,8 p.p. desde 2013</span>
            </div>""",
    )
    html = html.replace(
        "Scroll, or press J / K to explore all 10 interactive charts ↓",
        "Role a página ou pressione J / K para navegar pelas 10 seções (G exibe o grid) ↓",
    )

    # 4. Seção 02 (Composição)
    html = html.replace("Composition by category (100% stacked bar)", "Composição por finalidade do crédito (100%)")
    html = html.replace("Sortable regional breakdown", "Distribuição por bloco estadual (passe o mouse para destacar na Seção 01)")
    html = html.replace('<p class="kicker">02 — Stacked bar &amp; table</p>', '<p class="kicker">02 — Composição do crédito</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Modular components</span></span>
              <span class="line"><span class="line-inner">ready to remix for</span></span>
              <span class="line"><span class="line-inner">any custom dataset.</span></span>""",
        """              <span class="line"><span class="line-inner">Investimento e</span></span>
              <span class="line"><span class="line-inner">custeio somam</span></span>
              <span class="line"><span class="line-inner">97,3% do volume.</span></span>""",
    )
    html = html.replace(
        """                <p>This spread pairs a horizontal 100 % stacked bar chart with a sortable regional summary table. Hovering or focusing any row in the table cross-highlights matching squares in the overview unit chart above when grouped by region.</p>
                <p>The sample breakdown tracks 412 placeholder records across five roles—Leadership (34 %), Operations (27 %), Strategy (21 %), Analytics (12 %) and Other (6 %)—with accessible tooltips on every segment.</p>
              </div>
              <div>
                <p>Every figure on this dashboard includes an expandable HTML data table toggle (&ldquo;Show data table&rdquo;) and keyboard-accessible controls so visual charts never lock out screen-reader or mobile visitors.</p>
                <p>To remix this template for your own analytics dashboard, market study or quarterly KPI deck, simply replace the illustrative values in the structured JSON data block.</p>""",
        """                <p>Entre 2013 e 2023, o crédito rural com município identificado concentrou-se em Investimento (57,3%, R$ 110,53 bi) e Custeio (40,0%, R$ 77,20 bi). Comercialização (2,5%) e Industrialização (0,1%) completam a série.</p>
                <p>Na tabela ao lado, os 772 municípios estão organizados em quatro blocos regionais: Mato Grosso e Rondônia lideram com folga o volume localizado na Amazônia Legal.</p>
              </div>
              <div>
                <p>Todos os gráficos deste ensaio contam com tabela de dados expansível e navegação por teclado. Quando a matriz da Seção 01 está agrupada por blocos estaduais, passar o cursor sobre uma linha destaca os municípios correspondentes.</p>
                <p>A inclusão ou exclusão dos 21 municípios parcialmente inseridos no Maranhão (R$ 1,79 bi) altera os resultados agregados em no máximo −0,13 p.p.</p>""",
    )

    # 5. Seção 03 (Dumbbell 1 km² vs 10 km²)
    html = html.replace('<p class="kicker">03 — Dumbbell comparison</p>', '<p class="kicker">03 — Sensibilidade de limiar</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Compare period-over-</span></span>
              <span class="line"><span class="line-inner">period shifts with</span></span>
              <span class="line"><span class="line-inner">animated dumbbells.</span></span>""",
        """              <span class="line"><span class="line-inner">Elevar o limiar</span></span>
              <span class="line"><span class="line-inner">para 10 km² revela</span></span>
              <span class="line"><span class="line-inner">contrastes reais.</span></span>""",
    )
    html = html.replace(
        """                <p>Dumbbell range charts highlight how priorities or conversion metrics evolve between two snapshots (shown here as 2024 vs 2026 sample data). Hollow circles mark the baseline while filled dots anchor the latest period.</p>
                <p>Connecting lines encode direction automatically: primary accent ink signals upward momentum, such as workflow automation (+31 pp) and real-time pipelines (+13 pp), while secondary signal ink flags declines.</p>
              </div>
              <div>
                <p>Use the segmented sort controls to reorder all eight categories smoothly by latest period, net delta, or starting baseline—both visually in SVG and inside the paired accessible data table.</p>
                <p>Swap in NPS drivers, feature adoption scores, budget allocations or survey rankings to turn this spread into a live comparative scorecard.</p>""",
        """                <p>Sob o limiar operacional de 1 km² em três anos (círculo vazado), praticamente todos os recortes superam 95% de exposição municipal. A leitura muda quando exigimos perda mais intensa: ≥ 10 km² no triênio (ponto preenchido).</p>
                <p>Nesse corte mais exigente, a distância entre grandes produtores (87,7%) e pequenos produtores (76,5%) abre 11,2 pontos percentuais — mostrando perfis territoriais distintos.</p>
              </div>
              <div>
                <p>Use os controles acima do gráfico para ordenar as categorias pelo critério de 10 km², pela queda em pontos percentuais ou pelo critério de 1 km².</p>
                <p>Vale lembrar que a comparação entre bancos privados e públicos refere-se apenas ao subconjunto com município informado no Sicor.</p>""",
    )
    html = html.replace("% adoption benchmark across sample initiatives, 2024 vs 2026", "% exposto por categoria: limiar 1 km² vs 10 km² (3 anos)")
    html = html.replace('data-dumb-sort="y2026" aria-pressed="true">By 2026</button>', 'data-dumb-sort="y2026" aria-pressed="true">Por 10 km²</button>')
    html = html.replace('data-dumb-sort="delta" aria-pressed="false">By change</button>', 'data-dumb-sort="delta" aria-pressed="false">Por queda</button>')
    html = html.replace('data-dumb-sort="y2024" aria-pressed="false">By 2024</button>', 'data-dumb-sort="y2024" aria-pressed="false">Por 1 km²</button>')

    # 6. Seção 04 (Barras com numerais rotacionados)
    html = html.replace('<p class="kicker">04 — Filtered KPI bars</p>', '<p class="kicker">04 — Regras por recorte</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Filter regional</span></span>
              <span class="line"><span class="line-inner">breakdowns with live</span></span>
              <span class="line"><span class="line-inner">animated KPI bars.</span></span>""",
        """              <span class="line"><span class="line-inner">Como a exposição</span></span>
              <span class="line"><span class="line-inner">muda por porte e</span></span>
              <span class="line"><span class="line-inner">tipo de banco.</span></span>""",
    )
    html = html.replace(
        """              <span class="micro-upper" id="limitsLeadKicker">Sample KPI · Global (n = 412)</span>
              <span class="limits-lead-num num" id="limitsLeadNum">58 %</span>
              <p class="lede" id="limitsLeadCap" style="max-width:34ch;">held quarterly allocation targets steady in the sample dataset, while 24 % decreased and 18 % increased.</p>""",
        """              <span class="micro-upper" id="limitsLeadKicker">Exposição intensa · Amazônia Legal</span>
              <span class="limits-lead-num num" id="limitsLeadNum">83,8%</span>
              <p class="lede" id="limitsLeadCap" style="max-width:34ch;">do crédito localizável está em municípios com ≥ 10 km² de perda em 3 anos (97,1% no limiar ≥ 1 km² e 59,9% no mesmo ano ≥ 10 km²).</p>""",
    )
    html = html.replace(
        """                <p>This spread showcases an interactive vertical KPI bar chart with rolling rotated percentage numerals and a synchronized headline stat callout. Selecting any regional filter updates bar heights, rolling numbers and ARIA live summaries together.</p>
                <p>In the sample data, 58 % of global segments held allocations steady, 24 % reduced targets and 18 % expanded capacity—demonstrating how segmented filters reveal regional differences instantly.</p>
              </div>
              <div>
                <p>Each bar supports Left and Right arrow-key navigation, pointer hover tooltips, and WCAG 2.2 AA contrast pairings across all seven bundled colour themes, including Night Edition dark mode.</p>
                <p>Use this component for funnel conversions, resource allocation splits, regional quota attainment or quarterly budget comparisons in your own dashboard.</p>""",
        """                <p>Alterne entre o total da Amazônia Legal, os três portes de produtor e os bancos públicos para comparar as três réguas de exposição lado a lado.</p>
                <p>No critério mais restritivo (≥ 10 km² no próprio ano do contrato), a taxa agregada cai para 59,9% — uma diferença de 37,2 p.p. frente à regra principal.</p>
              </div>
              <div>
                <p>Isso mostra que a definição do limiar e da janela temporal pesa muito mais no indicador do que decisões de fronteira geográfica.</p>
                <p>Como próximo passo metodológico, a evolução natural deste MVP é incluir taxas proporcionais à área de floresta inicial de cada município.</p>""",
    )
    html = html.replace(
        """                <button type="button" class="seg-btn" data-limit-region="Global" aria-pressed="true">Global</button>
                <button type="button" class="seg-btn" data-limit-region="Europe" aria-pressed="false">Europe</button>
                <button type="button" class="seg-btn" data-limit-region="Asia-Pacific" aria-pressed="false">Asia-Pacific</button>
                <button type="button" class="seg-btn" data-limit-region="Americas" aria-pressed="false">Americas</button>
                <button type="button" class="seg-btn" data-limit-region="Middle East & Africa" aria-pressed="false">Middle East &amp; Africa</button>""",
        """                <button type="button" class="seg-btn" data-limit-region="Amazônia Legal" aria-pressed="true">Amazônia Legal</button>
                <button type="button" class="seg-btn" data-limit-region="Grande Produtor" aria-pressed="false">Grande</button>
                <button type="button" class="seg-btn" data-limit-region="Médio Produtor" aria-pressed="false">Médio</button>
                <button type="button" class="seg-btn" data-limit-region="Pequeno Produtor" aria-pressed="false">Pequeno</button>
                <button type="button" class="seg-btn" data-limit-region="Banco Público" aria-pressed="false">Banco Público</button>""",
    )

    # 7. Seção 05 (Timeline cobertura Sicor)
    html = html.replace('<p class="kicker">05 — Scroll timeline</p>', '<p class="kicker">05 — Cobertura do dado público</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Pair trend lines</span></span>
              <span class="line"><span class="line-inner">with an interactive</span></span>
              <span class="line"><span class="line-inner">milestone explorer.</span></span>""",
        """              <span class="line"><span class="line-inner">A parcela sem</span></span>
              <span class="line"><span class="line-inner">município dobrou</span></span>
              <span class="line"><span class="line-inner">em dez anos.</span></span>""",
    )
    html = html.replace(
        """                <p>A scroll-scrubbed SVG trajectory tracks sample metric adoption climbing from 23 % in 2021 to 55 % in 2026. As the section enters view, the stroke draws progressively along the horizontal axis while honouring reduced-motion settings.</p>
                <p>Directly beneath the trend line, an aligned milestone track lets readers inspect key product launches, policy shifts or release notes on the exact same time scale.</p>
              </div>
              <div>
                <p>Click any square marker on the 2021–2026 timeline—or move between events using the Left and Right arrow keys—to update the contextual detail card below with full summary notes.</p>
                <p>On narrow mobile screens, markers automatically switch into an ergonomic tap list while keeping the top overview track intact.</p>""",
        """                <p>Nas 9 UFs que compõem a Amazônia Legal, a fatia do crédito rural sem código municipal no dado público do Sicor saltou de 37,7% em 2013 para 68,5% em 2023.</p>
                <p>O motivo é estrutural: a tabela complementar municipal do Banco Central cobre apenas operações públicas, equalizadas ou com Proagro, deixando de fora a expansão das fontes livres e da LCA não controlada.</p>
              </div>
              <div>
                <p>Clique nos marcos da linha do tempo ao lado (ou use as setas do teclado) para explorar os principais pontos de inflexão da série 2013–2023.</p>
                <p>Por isso, os 68,46% sem município representam uma limitação do dado público, não ausência de crédito rural nesses territórios.</p>""",
    )
    html = html.replace("% sample adoption trajectory paired with milestone markers", "% do crédito rural nas 9 UFs sem município no Sicor (2013–2023)")

    # 8. Seção 06 (Scrollytelling volume anual)
    html = html.replace('<p class="kicker">06 — Scrollytelling columns</p>', '<p class="kicker">06 — Evolução anual do crédito</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Build scrollytelling</span></span>
              <span class="line"><span class="line-inner">reports with stacked</span></span>
              <span class="line"><span class="line-inner">column charts.</span></span>""",
        """              <span class="line"><span class="line-inner">Bancos públicos</span></span>
              <span class="line"><span class="line-inner">concentram 76,3%</span></span>
              <span class="line"><span class="line-inner">do volume visível.</span></span>""",
    )
    html = html.replace(
        "Sticky scrollytelling steps guide viewers through an eight-period stacked column dataset—scaling from $214bn to $1,840bn projected—with live series chips and absolute-vs-share view modes.",
        "Role pelos passos narrativos abaixo para acompanhar o volume anual de crédito localizável (R$ 11,95 bi em 2013 a R$ 27,31 bi em 2023, nominais) por tipo de instituição financeira.",
    )
    html = html.replace(
        """                <button type="button" class="seg-btn" data-step-tab="0" aria-pressed="true">2019–2021</button>
                <button type="button" class="seg-btn" data-step-tab="1" aria-pressed="false">2022–2024</button>
                <button type="button" class="seg-btn" data-step-tab="2" aria-pressed="false">2023 onwards</button>""",
        """                <button type="button" class="seg-btn" data-step-tab="0" aria-pressed="true">Bancos públicos</button>
                <button type="button" class="seg-btn" data-step-tab="1" aria-pressed="false">Cooperativas</button>
                <button type="button" class="seg-btn" data-step-tab="2" aria-pressed="false">Visão completa</button>""",
    )
    html = html.replace(
        """              <button type="button" class="scrolly-step is-active" data-step="0" aria-pressed="true">
                <span class="micro-upper">Step 01 · Single-series focus</span>
                <span class="scrolly-step-title">2019–2021: primary category led</span>
                <span class="scrolly-step-body">Scrolling to or clicking Step 01 isolates Series A (Core platforms), tracking expansion from $112bn in 2019 to $241bn in 2021 while muting adjacent bars for narrative clarity.</span>
              </button>
              <button type="button" class="scrolly-step" data-step="1" aria-pressed="false">
                <span class="micro-upper">Step 02 · Transition highlight</span>
                <span class="scrolly-step-title">2022–2024: secondary workflows scaled</span>
                <span class="scrolly-step-body">Step 02 shifts focus onto Series C (Analytics tools), which more than doubled from $141bn in 2022 to $296bn in 2024 as automated pipelines scaled across teams.</span>
              </button>
              <button type="button" class="scrolly-step" data-step="2" aria-pressed="false">
                <span class="micro-upper">Step 03 · Full stack &amp; forecast</span>
                <span class="scrolly-step-title">2023 onwards: full composition view</span>
                <span class="scrolly-step-body">Step 03 restores all four series in full colour—highlighting emerging AI workflows ($36bn to $299bn) and hatched diagonal fill to distinguish projected periods.</span>
              </button>""",
        """              <button type="button" class="scrolly-step is-active" data-step="0" aria-pressed="true">
                <span class="micro-upper">Passo 01 · Peso dominante</span>
                <span class="scrolly-step-title">Bancos públicos somam R$ 147,02 bi</span>
                <span class="scrolly-step-body">Em toda a série 2013–2023, bancos públicos respondem por 76,3% do crédito com município identificado — reflexo direto do peso do crédito direcionado e equalizado na base pública.</span>
              </button>
              <button type="button" class="scrolly-step" data-step="1" aria-pressed="false">
                <span class="micro-upper">Passo 02 · Avanço cooperativo</span>
                <span class="scrolly-step-title">Cooperativas ganham tração pós-2019</span>
                <span class="scrolly-step-body">As cooperativas de crédito somaram R$ 14,96 bi (7,8% do total localizável), expandindo sua presença nos anos finais da série principalmente em MT, RO e PA.</span>
              </button>
              <button type="button" class="scrolly-step" data-step="2" aria-pressed="false">
                <span class="micro-upper">Passo 03 · Leitura integrada</span>
                <span class="scrolly-step-title">De R$ 11,95 bi (2013) a R$ 27,31 bi (2023)</span>
                <span class="scrolly-step-body">A visão completa mostra todos os segmentos em valores nominais. Alterne entre Absoluto (R$ bi) e Participação (%) ou ligue e desligue séries nos botões acima do gráfico.</span>
              </button>""",
    )
    html = html.replace('data-vol-mode="abs" aria-pressed="true">Absolute</button>', 'data-vol-mode="abs" aria-pressed="true">Absoluto (R$ bi)</button>')
    html = html.replace('data-vol-mode="share" aria-pressed="false">Share of total</button>', 'data-vol-mode="share" aria-pressed="false">Participação (%)</button>')

    # 9. Seção 07 (Heatmap por UF)
    html = html.replace('<p class="kicker">07 — Interactive heatmap</p>', '<p class="kicker">07 — Matriz por estado (9 UFs)</p>')
    html = html.replace(
        """                  <span class="line"><span class="line-inner">Compare matrices</span></span>
                  <span class="line"><span class="line-inner">by category in a</span></span>
                  <span class="line"><span class="line-inner">sortable heatmap.</span></span>""",
        """                  <span class="line"><span class="line-inner">Exposição nas 9 UFs</span></span>
                  <span class="line"><span class="line-inner">sob as quatro regras</span></span>
                  <span class="line"><span class="line-inner">de desmatamento.</span></span>""",
    )
    html = html.replace(
        """                  <p>This full-width 10×5 matrix heatmap visualizes intensity across ten sample categories and five geographic columns. Sort by any column header to rank categories live, or drag the threshold slider to fade out lower values.</p>
                </div>
                <div>
                  <p>Built with semantic HTML tables and an accessible grid role, every cell supports arrow-key navigation, row/column crosshair highlighting, and sticky first-column scrolling on mobile screens.</p>""",
        """                  <p>A matriz cruza os nove estados da Amazônia Legal com as quatro regras de exposição (2013–2023). Clique no cabeçalho de qualquer coluna para reordenar os estados ou arraste o controle abaixo para destacar células acima de um percentual.</p>
                </div>
                <div>
                  <p>Estados com menor área florestal desmatada em termos absolutos (como AP e partes de TO) sentem muito mais a mudança do limiar de 1 km² para 10 km² do que frentes de alta pressão como PA, MT e RO.</p>""",
    )
    html = html.replace("Highlight cells at least ", "Destacar células com pelo menos ")
    html = html.replace('<span class="micro-upper" style="margin-right:var(--s-1);">Scale</span>', '<span class="micro-upper" style="margin-right:var(--s-1);">Escala</span>')

    # 10. Seção 08 (Waffle cobertura 2023 + Comparação regras vs CPI)
    html = html.replace("10×10 proportion waffle chart", "Cobertura municipal no Sicor em 2023 (cada quadrado = 1%)")
    html = html.replace(
        """                <button type="button" class="seg-btn" data-waffle-seg="All" aria-pressed="true">All segments</button>
                <button type="button" class="seg-btn" data-waffle-seg="Small" aria-pressed="false">Small</button>
                <button type="button" class="seg-btn" data-waffle-seg="Mid-market" aria-pressed="false">Mid-market</button>
                <button type="button" class="seg-btn" data-waffle-seg="Enterprise" aria-pressed="false">Enterprise</button>""",
        """                <button type="button" class="seg-btn" data-waffle-seg="Total 9 UFs" aria-pressed="true">Total 9 UFs</button>
                <button type="button" class="seg-btn" data-waffle-seg="Pequeno Produtor" aria-pressed="false">Pequeno</button>
                <button type="button" class="seg-btn" data-waffle-seg="Médio Produtor" aria-pressed="false">Médio</button>
                <button type="button" class="seg-btn" data-waffle-seg="Banco Privado" aria-pressed="false">Privados</button>""",
    )
    html = html.replace("in 100 sample records meet full verification criteria", "em cada R$ 100 em 2023 informam o município no dado público")
    html = html.replace("Diverging Likert sentiment bars", "Exposto vs. abaixo do limiar: 4 regras municipais e referência CPI (CAR)")
    html = html.replace('data-likert-sort="original" aria-pressed="true">Original order</button>', 'data-likert-sort="original" aria-pressed="true">Ordem das regras</button>')
    html = html.replace('data-likert-sort="agree" aria-pressed="false">Sort by agreement</button>', 'data-likert-sort="agree" aria-pressed="false">Maior % exposto</button>')
    html = html.replace('<p class="kicker">08 — Waffle &amp; Likert charts</p>', '<p class="kicker">08 — Viés de cobertura e CPI</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Visualize parts-of-a-</span></span>
              <span class="line"><span class="line-inner">whole and survey</span></span>
              <span class="line"><span class="line-inner">sentiment together.</span></span>""",
        """              <span class="line"><span class="line-inner">Por que 97,1% aqui</span></span>
              <span class="line"><span class="line-inner">não contradizem</span></span>
              <span class="line"><span class="line-inner">os 36% da CPI.</span></span>""",
    )
    html = html.replace(
        """                <p>The 10×10 waffle lattice translates percentage splits into 100 discrete squares—combining solid fills, hatched patterns and outlined cells to show verified (23 %), estimated (41 %) and unverified (36 %) sample coverage.</p>
                <p>Switching segments ripples sequentially through the cells and updates the oversized rolling KPI figure alongside, giving readers both visual texture and exact ratio clarity.</p>
              </div>
              <div>
                <p>Directly below, a diverging stacked Likert bar chart aligns five-point survey responses around a shared neutral midpoint so net agreement and disagreement are scannable at a glance.</p>
                <p>Remix these two visual patterns for QA audit coverage, customer satisfaction studies, employee pulse surveys or SLA compliance scorecards.</p>""",
        """                <p>O gráfico waffle ao lado ilustra o viés de cobertura de 2023: enquanto 71% do crédito de pequenos produtores informa o município no dado público, apenas 9% do crédito de bancos privados aparece localizado.</p>
                <p>Já as barras abaixo contrastam nossas quatro regras no nível municipal com os 36% da CPI/PUC-Rio (Souza et al., 2024).</p>
              </div>
              <div>
                <p>Os dois números respondem a perguntas diferentes: a CPI cruza operação → imóvel rural no CAR → desmatamento desde 2009 em todo o Brasil; aqui cruzamos crédito localizável → município → perda florestal recente na Amazônia Legal.</p>
                <p>Como mais de 80% dos municípios da região superam 1 km² em três anos, o indicador municipal mede concentração territorial, não vínculo direto no imóvel.</p>""",
    )
    html = html.replace(
        """              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">70 %</span>
                <span class="fig-text">agree interactive visuals clarify complex data</span>
              </div>
              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">70 %</span>
                <span class="fig-text">expect accessible data tables alongside charts</span>
              </div>
              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">19 %</span>
                <span class="fig-text">rely solely on static spreadsheet exports</span>
              </div>""",
        """              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">91,5%</span>
                <span class="fig-text">sem município em bancos privados (2023)</span>
              </div>
              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">28,9%</span>
                <span class="fig-text">sem município em pequenos produtores (2023)</span>
              </div>
              <div>
                <span class="h3-sub num" style="font-size:36px;font-weight:400;display:block;margin-bottom:4px;">36%</span>
                <span class="fig-text">referência CPI/PUC-Rio no nível do imóvel (CAR)</span>
              </div>""",
    )

    # 11. Seção 09 (Scatter Top 30 municípios)
    html = html.replace('<p class="kicker">09 — Scatter &amp; regression</p>', '<p class="kicker">09 — Dispersão nos 30 líderes</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Compute live OLS</span></span>
              <span class="line"><span class="line-inner">trend lines across</span></span>
              <span class="line"><span class="line-inner">filtered scatter plots.</span></span>""",
        """              <span class="line"><span class="line-inner">Volume de crédito</span></span>
              <span class="line"><span class="line-inner">e perda florestal</span></span>
              <span class="line"><span class="line-inner">são dimensões distintas.</span></span>""",
    )
    html = html.replace(
        """                <p>Explore correlation across 30 sample observations with a multi-shape SVG scatter plot and client-side ordinary least-squares (OLS) trend line. Across all active points, each readiness index point shifts cost by <strong data-slope>1.3 pts</strong>.</p>
                <p>Distinct geometric markers (circles, squares, triangles, diamonds and hollow rings) keep every category distinguishable even without relying on colour alone.</p>
              </div>
              <div>
                <p>Use the category toggles and minimum-score range slider opposite to isolate subsets. Excluded points fade into background context while the slope and R² goodness-of-fit recalculate in real time.</p>
                <p>Keyboard users can Tab into the chart canvas and move spatially between active data points using the arrow keys.</p>""",
        """                <p>Os 30 municípios com maior volume de crédito localizável combinam polos agrícolas consolidados (como Sorriso/MT, R$ 4,34 bi e baixa perda relativa) e frentes de grande pressão florestal (como Porto Velho/RO e São Félix do Xingu/PA).</p>
                <p>A linha pontilhada de tendência linear (OLS) é recalculada em tempo real conforme você filtra por estado — e serve apenas como leitura descritiva de dispersão, nunca como inferência causal.</p>
              </div>
              <div>
                <p>Filtre por UF ou ajuste o controle de perda florestal mínima acumulada (km²) para observar como o ajuste (R²) se comporta em diferentes subconjuntos.</p>
                <p>Essa heterogeneidade de perfis reforça a importância de, na próxima etapa do MVP, normalizar a perda pela área de floresta inicial de cada município.</p>""",
    )
    html = html.replace("OLS Slope", "Inclinação OLS")
    html = html.replace("Fit", "Ajuste descritivo")
    html = html.replace("Cost index (y) vs readiness score (x), 30 sample records", "Crédito localizado em R$ bi (y) vs. perda acumulada em km² (x), Top 30")
    html = html.replace('<span>Min score <strong id="scatterMinVal" class="num">0</strong></span>', '<span>Perda mín. <strong id="scatterMinVal" class="num">0</strong> km²</span>')
    html = html.replace('min="0" max="90" step="5" value="0"', 'min="0" max="1500" step="50" value="0"')
    html = html.replace("<span>Show trend line</span>", "<span>Mostrar tendência</span>")

    # 12. Seção 10 (Síntese + Tabela pesquisável dos 30 municípios)
    html = html.replace("Sample forward projection mix across 12-month scenarios…", "Síntese das três réguas principais de exposição (2013–2023)")
    html = html.replace('<p class="kicker">10 — Searchable table &amp; CSV</p>', '<p class="kicker">10 — Ranking e próximos passos</p>')
    html = html.replace(
        """              <span class="line"><span class="line-inner">Search, sort, filter</span></span>
              <span class="line"><span class="line-inner">and export structured</span></span>
              <span class="line"><span class="line-inner">tables to CSV.</span></span>""",
        """              <span class="line"><span class="line-inner">Explore os 30</span></span>
              <span class="line"><span class="line-inner">municípios líderes</span></span>
              <span class="line"><span class="line-inner">e exporte em CSV.</span></span>""",
    )
    html = html.replace(
        """                <p>The closing spread pairs a compact three-bar scenario summary with a full-width, searchable data table containing inline bar meters and SVG trend sparklines across 16 sample markets.</p>
              </div>
              <div>
                <p>Filter live by keyword or geographic region, click any column header to sort ascending or descending, and export the currently filtered rows straight to a clean CSV file in one click.</p>""",
        """                <p>A tabela abaixo reúne os 30 municípios com maior volume de crédito localizável na Amazônia Legal (2013–2023), com busca por nome, filtro por bloco regional, sparkline anual e exportação em CSV.</p>
              </div>
              <div>
                <p>Como evolução deste MVP, os próximos passos incluem métricas proporcionais à floresta inicial, cruzamento no nível de imóvel (CAR), deflação pelo IPCA e cobertura de vegetação nativa não florestal.</p>""",
    )
    html = html.replace("Interactive Data Index, sample of 16 markets", "Top 30 municípios por crédito localizável (2013–2023)")
    html = html.replace("Showing 16 of 16 markets", "Exibindo 30 de 30 municípios")
    html = html.replace('placeholder="Filter by market name…"', 'placeholder="Filtrar por município ou UF…"')
    html = html.replace(
        """                  <button type="button" class="seg-btn" data-mregion="All" aria-pressed="true">All</button>
                  <button type="button" class="seg-btn" data-mregion="Europe" aria-pressed="false">Europe</button>
                  <button type="button" class="seg-btn" data-mregion="Asia-Pacific" aria-pressed="false">Asia-Pacific</button>
                  <button type="button" class="seg-btn" data-mregion="Americas" aria-pressed="false">Americas</button>
                  <button type="button" class="seg-btn" data-mregion="Middle East & Africa" aria-pressed="false">MEA</button>""",
        """                  <button type="button" class="seg-btn" data-mregion="All" aria-pressed="true">Todos</button>
                  <button type="button" class="seg-btn" data-mregion="MT e RO" aria-pressed="false">MT e RO</button>
                  <button type="button" class="seg-btn" data-mregion="PA e AP" aria-pressed="false">PA e AP</button>
                  <button type="button" class="seg-btn" data-mregion="Maranhão" aria-pressed="false">Maranhão</button>
                  <button type="button" class="seg-btn" data-mregion="TO, AM, AC e RR" aria-pressed="false">TO, AM, AC e RR</button>""",
    )
    html = html.replace("Download CSV ↓", "Baixar CSV ↓")

    # 13. Rodapé (Colophon)
    html = html.replace("Remixable Editorial Dashboard Showcase", "Ensaio Visual Interativo · Versão Editorial (MVP v2)")
    html = html.replace("About This Template", "Sobre o estudo")
    html = html.replace(
        "Folio is an interactive data visualization and analytics dashboard template built with semantic HTML, custom CSS properties, and responsive vanilla SVG—zero external charting libraries.",
        "Estudo descritivo (não causal) cruzando microdados públicos do Sicor/BCB (2013–2023) com incrementos anuais do Prodes/INPE nos 772 municípios da Amazônia Legal (IBGE 2022).",
    )
    html = html.replace("Features &amp; Accessibility", "Engenharia e acessibilidade")
    html = html.replace(
        "Includes 10 interactive chart patterns, WCAG 2.2 AA contrast across 7 live themes, keyboard navigation, expandable HTML data tables, and client-side CSV export. Typeset in Geist and Geist Mono.",
        "Pipeline Python com leitura incremental (~50 MB RAM) e precisão exata em Decimal (R$ 192.763.540.506,39). Interface estática em SVG puro, 7 temas WCAG AA e exportação CSV local.",
    )
    html = html.replace("Remix Note", "Autoria e fontes")
    html = html.replace(
        "All numbers, entities, and datasets displayed on this page are illustrative sample placeholders ready to remix. Replace the DATA block to launch your own interactive report or dashboard.",
        "Desenvolvido por João Augusto de Souza Paranhos para o case da Impacta Finanças Sustentáveis (Trilha Engenharia). Fontes públicas: BCB/Sicor, INPE/Prodes Digital e IBGE 2022.",
    )
    html = html.replace("Back to top ↑", "Voltar ao topo ↑")

    # 14. Substituir o bloco const DATA = { ... }; inteiro pelo payload real
    data_json = json.dumps(payload, ensure_ascii=False, indent=2)
    pattern = re.compile(r"const DATA = \{.*?\n    \};", re.DOTALL)
    new_html, count = pattern.subn(f"const DATA = {data_json};", html, count=1)
    assert count == 1, "Bloco const DATA não encontrado no template!"
    html = new_html

    # 15. Ajustes finos no JS para escalas reais, idioma pt-BR e rótulos dos gráficos
    js_replacements = [
        ("new Intl.NumberFormat('en-GB'", "new Intl.NumberFormat('pt-BR'"),
        ("text: 'Show data table ↓'", "text: 'Ver tabela de dados ↓'"),
        ("open ? 'Show data table ↓' : 'Hide data table ↑'", "open ? 'Ver tabela de dados ↓' : 'Ocultar tabela ↑'"),
        ("'Source: Folio sample dataset, n = 412'", "'Fonte: BCB/Sicor + INPE/Prodes Digital + IBGE 2022 (772 municípios)'"),
        ("let region = 'Global';", "let region = 'Amazônia Legal';"),
        ("rl.regions['Global']", "rl.regions['Amazônia Legal']"),
        ("region === 'Global'", "region === 'Amazônia Legal'"),
        ("'Global baseline'", "'Referência Amazônia Legal'"),
        ("pp vs Global", "p.p. vs Amazônia Legal"),
        ("Sample KPI · ${region} (n = ${regObj.n})", "Exposição intensa · ${region}"),
        ("held quarterly allocation targets steady in ${region}, while ${vals[2]} % decreased and ${vals[0]} % increased.",
         "do crédito localizável está em municípios com ≥ 10 km² em 3 anos (${vals[0]}% no limiar ≥ 1 km² e ${vals[2]}% no mesmo ano ≥ 10 km²)."),
        # Dumbbell: escala 0..100% e rótulos 1 km² / 10 km²
        ("const xScale = scaleLinear(0, 70, plotL, plotR);", "const xScale = scaleLinear(0, 100, plotL, plotR);"),
        ("for (let tick = 0; tick <= 70; tick += 10)", "for (let tick = 0; tick <= 100; tick += 20)"),
        ("text: '2024'", "text: '3 anos ≥ 1 km²'"),
        ("text: '2026'", "text: '3 anos ≥ 10 km²'"),
        ("gridG.appendChild(svg('circle', { cx: plotL + 60, cy: 10, r: 5, fill: 'var(--violet)' }));",
         "gridG.appendChild(svg('circle', { cx: plotL + 112, cy: 10, r: 5, fill: 'var(--violet)' }));"),
        ("gridG.appendChild(svg('text', { x: plotL + 70, y: 14, class: 'svg-micro', text: '3 anos ≥ 10 km²' }));",
         "gridG.appendChild(svg('text', { x: plotL + 122, y: 14, class: 'svg-micro', text: '3 anos ≥ 10 km²' }));"),
        # Timeline 2013-2023 e y 0..80%
        ("let activeEventIdx = 1; // Jan 2023 CSRD default", "let activeEventIdx = 4;"),
        ("const xScale = scaleLinear(2021, 2026.2, padL, w - padR);", "const xScale = scaleLinear(2013, 2023.4, padL, w - padR);"),
        ("const yScale = scaleLinear(0, 60, h - padB, padT);", "const yScale = scaleLinear(0, 80, h - padB, padT);"),
        ("for (let tick = 0; tick <= 60; tick += 15)", "for (let tick = 0; tick <= 80; tick += 20)"),
        ("const tierMap = [0, 1, 0, 2, 1, 2, 0];", "const tierMap = [0, 1, 0, 1, 0];"),
        ("const anchor = ev.pos > 2025 ? 'end' : ev.pos < 2022 ? 'start' : 'middle';",
         "const anchor = ev.pos >= 2023 ? 'end' : ev.pos <= 2013 ? 'start' : 'middle';"),
        ("el('strong', { text: 'Template note: ' })", "el('strong', { text: 'Leitura analítica: ' })"),
        # Volume columns: R$ bi (0..30)
        ("const yMax = mode === 'share' ? 100 : Math.ceil(maxVal / 500) * 500 || 500;",
         "const yMax = mode === 'share' ? 100 : 30;"),
        ("const ticks = mode === 'share' ? [0, 25, 50, 75, 100] : [0, 500, 1000, 1500, 2000].filter(t => t <= yMax + 100);",
         "const ticks = mode === 'share' ? [0, 25, 50, 75, 100] : [0, 10, 20, 30];"),
        ("text: mode === 'share' ? `${t}%` : `$${fmt(t)}bn`", "text: mode === 'share' ? `${t}%` : `R$ ${t}bi`"),
        ("val: `$${fmt(activeSum)}bn`", "val: `R$ ${fmt(activeSum, 1)} bi`"),
        ("`${s.label}: $${yr[s.key]}bn`", "`${s.label}: R$ ${fmt(yr[s.key], 1)} bi`"),
        ("text: mode === 'share' ? '100%' : fmt(activeSum)", "text: mode === 'share' ? '100%' : fmt(activeSum, 1)"),
        # Heatmap
        ("c === 'Global' ? 'Global (weighted)' : c", "c"),
        ("c === 'Global'", "c === 'Média 4 regras'"),
        ("text: 'Category'", "text: 'Estado (UF)'"),
        ("Weighted global average", "Média simples das 4 regras"),
        # Waffle
        ("let segment = 'All';", "let segment = 'Total 9 UFs';"),
        ("{ label: 'Verified', val: d.verified, fill: 'var(--violet)' },", "{ label: 'Com município', val: d.verified, fill: 'var(--violet)' },"),
        ("{ label: 'Estimated / proxy', val: d.estimated, fill: 'url(#waffle-hatch)' },", "{ label: 'Parcial', val: d.estimated, fill: 'url(#waffle-hatch)' },"),
        ("{ label: 'Unverified', val: d.none, fill: 'var(--paper)' }", "{ label: 'Sem município', val: d.none, fill: 'var(--paper)' }"),
        ("c.label === 'Verified'", "c.label === 'Com município'"),
        ("c.label === 'Estimated / proxy'", "c.label === 'Parcial'"),
        # Likert -> Abaixo vs Exposto
        ("{ label: 'Strongly disagree', color: 'var(--vermilion)' },", "{ label: 'Abaixo do limiar', color: 'var(--vermilion)' },"),
        ("{ label: 'Disagree', color: 'var(--vermilion-tint)' },", "{ label: '—', color: 'var(--vermilion-tint)' },"),
        ("{ label: 'Neutral', color: 'var(--neutral-data)' },", "{ label: '— ', color: 'var(--neutral-data)' },"),
        ("{ label: 'Agree', color: 'var(--violet-tint)' },", "{ label: ' —', color: 'var(--violet-tint)' },"),
        ("{ label: 'Strongly agree', color: 'var(--violet)' }", "{ label: 'Exposto (%)', color: 'var(--violet)' }"),
        # Scatter: x = 0..3600 km², y = 0..4.8 R$ bi
        ("const xScale = scaleLinear(0, 100, padL, w - padR);", "const xScale = scaleLinear(0, 3600, padL, w - padR);"),
        ("const yScale = scaleLinear(80, 230, h - padB, padT);", "const yScale = scaleLinear(0, 4.8, h - padB, padT);"),
        ("[80, 110, 140, 170, 200, 230].forEach(tick => {", "[0, 1, 2, 3, 4].forEach(tick => {"),
        ("stroke: tick === 80 ? 'var(--ink)' : 'var(--rule)',", "stroke: tick === 0 ? 'var(--ink)' : 'var(--rule)',"),
        ("'stroke-width': tick === 80 ? 1.5 : 1", "'stroke-width': tick === 0 ? 1.5 : 1"),
        ("[0, 20, 40, 60, 80, 100].forEach(tick => {", "[0, 900, 1800, 2700, 3600].forEach(tick => {"),
        ("text: 'Cost index'", "text: 'Crédito localizado (R$ bi)'"),
        ("text: 'Readiness score →'", "text: 'Perda florestal acumulada 2013–2023 (km²) →'"),
        ("cat: `Point ${d.id} · ${d.sector}`", "cat: `${d.name || ('Município ' + d.id)} · ${d.sector}`"),
        ("val: `Index ${d.bps}`", "val: `R$ ${fmt(d.bps, 2)} bi`"),
        ("sub: `Readiness score: ${d.score}${active ? '' : ' (filtered out)'}`",
         "sub: `Perda acumulada: ${fmt(d.score, 1)} km²${active ? '' : ' (filtrado)'}`"),
        ("slopeReadout.textContent = `${sign}${fmt(absSlope, 1)} pts per index point`;",
         "slopeReadout.textContent = `${sign}R$ ${fmt(absSlope * 1000, 2)} bi / 1.000 km²`;"),
        # Tabela 02B
        ("{ key: 'region', label: 'Region', num: false },", "{ key: 'region', label: 'Bloco estadual', num: false },"),
        ("{ key: 'n', label: 'Records', num: true },", "{ key: 'n', label: 'Municípios', num: true },"),
        ("{ key: 'share', label: 'Share of sample', num: true },", "{ key: 'share', label: 'Part. crédito (%)', num: true },"),
        ("{ key: 'medianBook', label: 'Median volume ($bn)', num: true }", "{ key: 'medianBook', label: 'Crédito (R$ bi)', num: true }"),
        ("el('td', { class: 'is-num', text: '412' })", "el('td', { class: 'is-num', text: '772' })"),
        ("el('td', { class: 'is-num', text: '—' })", "el('td', { class: 'is-num', text: '192,8' })"),
        # Tabela 10B (Top 30 municípios)
        ("{ key: 'market', label: 'Market', num: false },", "{ key: 'market', label: 'Município (UF)', num: false },"),
        ("{ key: 'region', label: 'Region', num: false },", "{ key: 'region', label: 'Bloco', num: false },"),
        ("{ key: 'n', label: 'Records', num: true },", "{ key: 'n', label: 'Crédito (R$ mi)', num: true },"),
        ("{ key: 'policy', label: 'Policy (%)', num: true },", "{ key: 'policy', label: 'Exposto ≥ 1 km² (%)', num: true },"),
        ("{ key: 'share', label: 'Adoption 2026 (%)', num: true },", "{ key: 'share', label: 'Exposto ≥ 10 km² (%)', num: true },"),
        ("{ key: 'bps', label: 'Efficiency gain (bps)', num: true },", "{ key: 'bps', label: 'Perda 2013–23 (km²)', num: true },"),
        ("{ key: 'delta', label: 'Δ YoY (pp)', num: true },", "{ key: 'delta', label: 'Var. 2013–23 (%)', num: true },"),
        ("{ key: 'trend', label: 'Trend 2021–26', num: false, nosort: true }", "{ key: 'trend', label: 'Série 2013–23', num: false, nosort: true }"),
        ("let sortCol = 'share';", "let sortCol = 'n';"),
        ("Showing ${rows.length} of ${DATA.markets.length} markets", "Exibindo ${rows.length} de ${DATA.markets.length} municípios líderes"),
        ("width:${(m.share / 30) * 100}%", "width:${Math.min(100, m.share)}%"),
        ("a.download = 'folio-dashboard-template-data.csv';", "a.download = 'amazonia-legal-top30-municipios.csv';"),
        # Hero matrix tooltip & aria
        ("cat: 'Sample dataset'", "cat: 'Amazônia Legal'"),
        ("'All sample records: 412 records, 100.0 percent of sample'", "'Todos os municípios: 772 municípios, 100,0% da Amazônia Legal'"),
        ("val: '412 records', sub: '100.0 % across 64 markets'", "val: '772 municípios', sub: '100,0% da Amazônia Legal (IBGE 2022)'"),
        ("of 412 records", "de 772 municípios"),
        ("['All sample records', '412', '100.0 %']", "['Todos os municípios', '772', '100,0%']"),
        # Scatter acessível & meta tags
        ("text: 'Cost index vs readiness score scatter plot'", "text: 'Dispersão: crédito localizado (R$ bi) vs. perda florestal acumulada (km²)'"),
        ("{ label: 'Readiness score', num: true },", "{ label: 'Perda acumulada (km²)', num: true },"),
        ("{ label: 'Cost index', num: true }", "{ label: 'Crédito localizado (R$ bi)', num: true }"),
        ("Folio – Interactive Data Visualization &amp; Dashboard Template", "Amazônia Legal · Crédito Rural e Desmatamento (2013–2023)"),
    ]

    for old, new in js_replacements:
        html = html.replace(old, new)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Gerado {OUT_PATH} ({OUT_PATH.stat().st_size / 1024:.1f} KB)")
    total_val_bi = d["meta"]["total_valor_centavos"] / 1e11
    print("Totais verificados:", f"R$ {total_val_bi:.2f} bi", "|", len(payload["markets"]), "municípios no ranking")


if __name__ == "__main__":
    gerar_html()
