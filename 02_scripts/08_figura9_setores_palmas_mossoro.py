# -*- coding: utf-8 -*-
# ETAPA 08 · 08_figura9_setores_palmas_mossoro.py
# Objetivo: gerar a Figura 9 (expressão setorial em Palmas e Mossoró).
# Entradas: 01_dados/setores_palmas_mossoro.gpkg (geometria, gerada pelo script 00); 01_dados/base_integrada_2022.csv.gz (Q_setores, Brancos_obs, esgoto_mid).
# Saídas: 04_figuras/Figura_09_setores_palmas_mossoro.png.
# Transformações: junção por CD_SETOR; recorte na área urbana principal (partes a menos de 2,5 km da mancha maior).
# Critérios: classes e cores iguais às da figura do Codex.
# Limitações: setores sem valor aparecem em cinza; os recortes são ilustrativos.
"""Figura 9: expressão setorial dos quintis, da participação branca e do esgotamento em duas cidades.
Mesmas classes e cores da figura do Codex; geometria da base setorial da dissertação."""
import sys
from pathlib import Path
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from shapely.ops import unary_union

GPKG = Path(__file__).resolve().parents[1] / "01_dados" / "setores_palmas_mossoro.gpkg"
BASE = Path(__file__).resolve().parents[1] / "01_dados" / "base_integrada_2022.csv.gz"
OUT = Path(__file__).resolve().parents[1] / "04_figuras" / "Figura_09_setores_palmas_mossoro.png"
CIDADES = [("Palmas", "Palmas (TO) · área urbana principal"), ("Mossoró", "Mossoró (RN) · área urbana principal")]
PAINEIS = [
    ("Q_setores", "Quintil de rendimento", [.5, 1.5, 2.5, 3.5, 4.5, 5.5], ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"], [1, 2, 3, 4, 5]),
    ("Brancos_obs", "População branca (%)", [0, 20, 40, 60, 80, 100], ["#fff7ec", "#fdd49e", "#fdbb84", "#e34a33", "#b30000"], [0, 20, 40, 60, 80, 100]),
    ("esgoto_mid", "Esgotamento: DPPO (%)", [0, 20, 40, 60, 80, 100], ["#f7fcf0", "#ccebc5", "#7bccc4", "#2b8cbe", "#08589e"], [0, 20, 40, 60, 80, 100]),
]

b = pd.read_csv(BASE, dtype={"CD_SETOR": str, "CD_MUN": str})
nomes = [c for c, _ in CIDADES]
g = gpd.read_file(GPKG, columns=["CD_SETOR", "NM_MUN"], where="NM_MUN IN (" + ",".join(f"'{n}'" for n in nomes) + ")")
g["CD_SETOR"] = g.CD_SETOR.astype(str)
g = g.merge(b[["CD_SETOR", "Q_setores", "Brancos_obs", "esgoto_mid"]], on="CD_SETOR", how="left")

plt.rcParams.update({"font.family": "DejaVu Sans"})
fig, axs = plt.subplots(2, 3, figsize=(10, 8.2), gridspec_kw={"hspace": .16, "wspace": .02})
for r, (cid, titulo) in enumerate(CIDADES):
    d = g[g.NM_MUN == cid]
    comps = sorted(unary_union(d.geometry.values).geoms, key=lambda q: q.area, reverse=True)
    xmin, ymin, xmax, ymax = unary_union([q for q in comps if q.distance(comps[0]) < 2500 and q.area > .001 * comps[0].area] + comps[:2] if cid == "Palmas" else [q for q in comps if q.distance(comps[0]) < 2500 and q.area > .001 * comps[0].area]).bounds
    pad = .04 * max(xmax - xmin, ymax - ymin)
    for c, (col, nome, classes, cores, _) in enumerate(PAINEIS):
        ax = axs[r, c]
        d.plot(ax=ax, color="#d6d6d6", edgecolor="none")
        d[d[col].notna()].plot(ax=ax, column=col, cmap=ListedColormap(cores), norm=BoundaryNorm(classes, len(cores), clip=True), edgecolor="white", linewidth=.07)
        ax.set(xlim=(xmin - pad, xmax + pad), ylim=(ymin - pad, ymax + pad)); ax.set_aspect("equal"); ax.set_axis_off()
        ax.set_title(f"{titulo.split(' · ')[0]}\n{nome}", fontsize=10.5)
        # barra de 5 km
        x0, y0 = xmax + pad - 5000 - pad * .3, ymin - pad * .6
        ax.plot([x0, x0 + 5000], [y0, y0], color="#333333", lw=1.6, solid_capstyle="butt")
        ax.text(x0 + 2500, y0 + pad * .35, "5 km", ha="center", fontsize=8.5, color="#333333")
        ax.annotate("N", xy=(xmax + pad * .6, ymax), xytext=(xmax + pad * .6, ymax - pad * 2.2), ha="center", fontsize=8.5,
                    arrowprops={"arrowstyle": "-|>", "color": "#333333", "lw": .9})
# legendas de cor
for c, (col, nome, classes, cores, ticks) in enumerate(PAINEIS):
    cax = fig.add_axes([.06 + c * .315, .085, .26, .016])
    for i, cor in enumerate(cores):
        cax.add_patch(plt.Rectangle((i, 0), 1, 1, color=cor, ec="#333333", lw=.4))
    cax.set_xlim(0, 5); cax.set_ylim(0, 1); cax.set_yticks([])
    if c == 0:
        cax.set_xticks([i + .5 for i in range(5)]); cax.set_xticklabels(["1", "2", "3", "4", "5"])
    else:
        cax.set_xticks(range(6)); cax.set_xticklabels([str(t) for t in ticks])
    cax.tick_params(labelsize=9, length=2)
    for s in cax.spines.values():
        s.set_linewidth(.5)
fig.legend(handles=[Patch(color="#d6d6d6", label="Sem valor disponível para o indicador")], loc="lower center", bbox_to_anchor=(.5, .005), frameon=False, fontsize=10)
fig.savefig(OUT, dpi=300, bbox_inches="tight", pad_inches=.05, facecolor="white")
for cid, _ in CIDADES:
    d = b[(b.NM_MUN == cid) & (b.V06004 > 0)]
    print(cid, len(d), round(d.V06004.corr(d.Brancos_obs), 3), round(d.V06004.corr(d.esgoto_mid), 3))
