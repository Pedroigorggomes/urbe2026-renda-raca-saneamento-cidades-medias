# -*- coding: utf-8 -*-
# ETAPA 05 · 05_figura1_exemplos_conurbacao.py
# Objetivo: gerar a Figura 1 com três exemplos do critério de conurbação, no padrão da figura da dissertação.
# Entradas: 01_dados/exemplos_conurbacao.gpkg (camadas manchas e municipios, geradas pelo script 00).
# Saídas: 04_figuras/Figura_01_exemplos_conurbacao.png.
# Transformações: soma da população dos setores urbanos por município (PR); recorte e projeção UTM de cada exemplo.
# Variáveis: soma do conjunto = soma de PR dos municípios do exemplo.
# Critérios: população urbana (situações 1, 2 e 3), nunca a população municipal total.
# Suposições: no Exemplo 3, o conjunto são Campina Grande e os municípios cuja mancha toca a dela.
# Limitações: as janelas mostram os núcleos principais; as somas usam todas as partes da mancha.
"""Figura 1: três exemplos do critério de conurbação, no padrão visual da figura da dissertação
(faixa de título verde-azulada com número, verde = permanece, amarelo com borda vermelha = excluído,
cinza = mancha urbana) e com rótulos numerados, nomes, população urbana dos setores e soma do conjunto.
População: soma de v0001 dos setores urbanos (situações 1, 2 e 3) de cada município (camada de manchas)."""
from pathlib import Path
import geopandas as gpd
import pyogrio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
from shapely import box, union_all

GPKG = Path(__file__).resolve().parents[1] / "01_dados" / "exemplos_conurbacao.gpkg"
OUT = Path(__file__).resolve().parents[1] / "04_figuras" / "Figura_01_exemplos_conurbacao.png"

# (título, códigos [principal primeiro], EPSG UTM, situação de cada código)
CASOS = [
    ("Cidade média predominante em conurbação", ["1702109", "1722081"], 31982, ["fica", "menor"]),
    ("Conurbação excluída por exceder 500 mil habitantes", ["1600303", "1600600"], 31976, ["sai", "sai"]),
    ("Conurbação abaixo de 500 mil habitantes urbanos", ["2504009", "2508307", "2509206", "2512408", "2512507"], 31985,
     ["fica", "menor", "menor", "menor", "menor"]),
]
COR = {"fica": ("#3f8f72", "#4d6b3c"), "sai": ("#c8b53a", "#e0201b"), "menor": ("#e7f1f3", "#8c9a9a")}
TEAL = "#1d7a8c"
URB = "#6b6b6b"


def br(v):
    return f"{v:,.0f}".replace(",", ".")


codigos = [c for _, cs, _, _ in CASOS for c in cs]
where = "CD_MUN IN (" + ",".join(f"'{c}'" for c in codigos) + ")"
manchas = pyogrio.read_dataframe(GPKG, layer="manchas")
manchas["CD_MUN"] = manchas.CD_MUN.astype(str)
manchas = manchas.dissolve("CD_MUN", aggfunc={"NM_MUN": "first", "NM_UF": "first", "PR": "sum"})
munic = pyogrio.read_dataframe(GPKG, layer="municipios")
munic["CD_MUN"] = munic.CD_MUN.astype(str)
munic = munic.set_index("CD_MUN")
assert set(codigos) <= set(manchas.index) and set(codigos) <= set(munic.index)

plt.rcParams.update({"font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(10, 9.4), facecolor="white")
pos = [(.03, .575, .45, .325), (.52, .575, .45, .325), (.03, .125, .45, .325)]
for k, ((titulo, cs, epsg, sit), (x, y, w, h)) in enumerate(zip(CASOS, pos), 1):
    # faixa de título no padrão da dissertação
    fig.add_artist(FancyBboxPatch((x, y + h), w, .052, boxstyle="round,pad=0,rounding_size=.012", transform=fig.transFigure, facecolor=TEAL, edgecolor=TEAL))
    fig.add_artist(Circle((x + .028, y + h + .026), .019, transform=fig.transFigure, facecolor="white", edgecolor="none"))
    fig.text(x + .028, y + h + .025, str(k), ha="center", va="center", fontsize=15, weight="bold", color=TEAL)
    fig.text(x + .056, y + h + .026, titulo.upper(), ha="left", va="center", fontsize=8.6, color="white", wrap=True)
    ax = fig.add_axes((x, y, w, h))
    loc = manchas.loc[cs].to_crs(epsg)
    lim = munic.loc[cs].to_crs(epsg)
    maiores = [max(getattr(g, "geoms", [g]), key=lambda q: q.area) for g in loc.geometry]
    xmin, ymin, xmax, ymax = union_all(maiores).bounds
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    asp = (w * 10) / (h * 9.4)
    dx = max(xmax - xmin, (ymax - ymin) * asp) * 1.35
    dy = dx / asp
    vista = box(cx - dx / 2, cy - dy / 2, cx + dx / 2, cy + dy / 2)
    ax.set_facecolor("#e7f1f3")
    for cod, s in zip(cs, sit):
        fc, ec = COR[s]
        gpd.GeoSeries([lim.loc[cod, "geometry"].intersection(vista)], crs=epsg).plot(ax=ax, color=fc, edgecolor=ec, linewidth=1.3 if s != "menor" else .6)
    for cod in cs:
        gpd.GeoSeries([loc.loc[cod, "geometry"].intersection(vista)], crs=epsg).plot(ax=ax, color=URB, edgecolor="none")
    for n, (cod, g) in enumerate(zip(cs, maiores), 1):
        p = g.representative_point()
        ax.text(p.x, p.y, str(n), ha="center", va="center", fontsize=8.5, weight="bold", color="#13282c",
                bbox=dict(boxstyle="circle,pad=.18", facecolor="white", edgecolor="#2f4a4d", linewidth=.8))
    ax.set(xlim=(cx - dx / 2, cx + dx / 2), ylim=(cy - dy / 2, cy + dy / 2), xticks=[], yticks=[])
    ax.set_aspect("equal")
    for sp in ax.spines.values():
        sp.set_color(TEAL); sp.set_linewidth(2.2)
    med = max(v for v in [1, 2, 5, 10, 20, 50] if v * 1000 < dx * .25)
    xa, ya = cx - dx * .46, cy - dy * .44
    ax.plot([xa, xa + med * 1000], [ya, ya], lw=2.4, color="#222", solid_capstyle="butt")
    ax.text(xa, ya + dy * .025, f"{med} km", size=8, weight="bold", bbox=dict(facecolor="white", edgecolor="none", alpha=.85, pad=.5))
    ax.annotate("N", xy=(.94, .95), xytext=(.94, .78), xycoords="axes fraction", ha="center", va="center", weight="bold", fontsize=8,
                arrowprops={"arrowstyle": "-|>", "color": "#222"})
    # nomes, população urbana dos setores e soma
    linhas = [f"{n}  {manchas.loc[c, 'NM_MUN']}  ·  {br(manchas.loc[c, 'PR'])} hab." for n, c in enumerate(cs, 1)]
    if len(linhas) > 3:
        meio = (len(linhas) + 1) // 2
        cols = [linhas[:meio], linhas[meio:]]
    else:
        cols = [linhas]
    for ci, col in enumerate(cols):
        for i, t in enumerate(col):
            fig.text(x + ci * .235, y - .012 - i * .022, t, fontsize=8.3 if len(cols) > 1 else 9, va="top", color="#26393a")
    nmax = max(len(c) for c in cols)
    fig.text(x, y - .016 - nmax * .022, f"Soma do conjunto: {br(manchas.loc[cs, 'PR'].sum())} habitantes urbanos", fontsize=9, va="top", weight="bold", color="#1d4a52")

# legenda no padrão da dissertação
lx, ly = .54, .40
fig.text(lx, ly, "Legenda dos exemplos", fontsize=12, weight="bold", color="#111")
itens = [(URB, "none", "Mancha urbana (setores urbanos)"),
         (COR["fica"][0], COR["fica"][1], "Cidade com população urbana entre 100 e 500 mil\nhabitantes que satisfaz o critério de conurbação"),
         (COR["sai"][0], COR["sai"][1], "Cidade com população urbana entre 100 e 500 mil\nhabitantes que não satisfaz o critério de conurbação"),
         (COR["menor"][0], COR["menor"][1], "Município fora do recorte populacional")]
for i, (fc, ec, t) in enumerate(itens):
    yy = ly - .055 - i * .068
    fig.add_artist(Rectangle((lx, yy - .012), .04, .026, transform=fig.transFigure, facecolor=fc, edgecolor=ec, linewidth=1.3))
    fig.text(lx + .052, yy + .001, t, fontsize=9, va="center", color="#111", linespacing=1.25)
fig.text(.03, .0, "População urbana: soma dos residentes dos setores urbanos (situações 1, 2 e 3) de cada município. IBGE, Censo Demográfico e Malha Municipal 2022. SIRGAS 2000 / UTM.",
         fontsize=7.6, color="#3b4c4e")
fig.savefig(OUT, dpi=300, bbox_inches="tight", pad_inches=.06, facecolor="white")
for _, cs, _, _ in CASOS:
    print([(manchas.loc[c, "NM_MUN"], int(manchas.loc[c, "PR"])) for c in cs], int(manchas.loc[cs, "PR"].sum()))
