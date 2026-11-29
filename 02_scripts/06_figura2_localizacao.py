# -*- coding: utf-8 -*-
# ETAPA 06 · 06_figura2_localizacao.py
# Objetivo: gerar a Figura 2 (localização das 92 cidades, numeradas na ordem do Quadro 1) e a lista numerada do Quadro 1.
# Entradas: 01_dados/localizacao_92.csv (ponto de cada cidade) e 01_dados/ufs_2022_simplificado.gpkg (gerados pelo script 00).
# Saídas: 04_figuras/Figura_02_localizacao_92.png; 03_resultados/quadro1_cidades_numeradas.csv.
# Transformações: projeção Albers (mesma do artigo); ordenação macrorregião > UF > nome; rótulos sem sobreposição.
# Variáveis criadas: numero (1 a 92) = posição da cidade no Quadro 1.
# Critérios: ordem das macrorregiões Norte, Nordeste, Centro-Oeste, Sudeste, Sul; UF e nome em ordem alfabética sem acentos.
# Suposições: o ponto representa a área urbana principal e não sua extensão.
# Limitações: a posição dos rótulos é automática; em áreas densas há linhas de chamada.
from pathlib import Path
import math, unicodedata
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

A = Path(__file__).resolve().parents[1]
ALBERS = "+proj=aea +lat_1=-5 +lat_2=-42 +lat_0=-25 +lon_0=-55 +ellps=GRS80 +units=m +no_defs"
REG = {"Norte": ("#dae9e7", "#4f8285", "AC AP AM PA RO RR TO"), "Nordeste": ("#f4e3d1", "#d48c55", "AL BA CE MA PB PE PI RN SE"),
       "Centro-Oeste": ("#e9deed", "#9a6fa0", "DF GO MT MS"), "Sudeste": ("#dce8f2", "#3a75a8", "ES MG RJ SP"),
       "Sul": ("#e5ebd7", "#73975c", "PR RS SC")}
UF_COD = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
          "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
          "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}


def chave(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


c = pd.read_csv(A / "01_dados" / "localizacao_92.csv", dtype={"CD_MUN": str})
c["UF"] = c.CD_MUN.str[:2].map(UF_COD)
c["ordem_reg"] = c.NM_REGIAO.map({r: i for i, r in enumerate(REG)})
c = c.sort_values(["ordem_reg", "UF", "NM_MUN"], key=lambda s: s.map(chave) if pd.api.types.is_string_dtype(s) else s).reset_index(drop=True)
c["numero"] = range(1, len(c) + 1)
c[["numero", "NM_REGIAO", "UF", "NM_MUN", "CD_MUN"]].to_csv(A / "03_resultados" / "quadro1_cidades_numeradas.csv", index=False, encoding="utf-8")
pts = gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c.longitude, c.latitude), crs=4674).to_crs(ALBERS)
uf = gpd.read_file(A / "01_dados" / "ufs_2022_simplificado.gpkg").to_crs(ALBERS)
uf["reg"] = uf.SIGLA_UF.map({u: r for r, (_, _, us) in REG.items() for u in us.split()})

plt.rcParams.update({"font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(7.2, 7.4))
for r, (fill, _, _) in REG.items():
    uf[uf.reg == r].plot(ax=ax, color=fill, edgecolor="#9aa5a5", linewidth=.4)
for r, (_, cor, _) in REG.items():
    s = pts[pts.NM_REGIAO == r]
    ax.scatter(s.geometry.x, s.geometry.y, s=26, color=cor, edgecolor="white", linewidth=.5, zorder=3,
               label=f"{r} ({len(s)})")
# rótulos: busca gulosa de posição livre
xr = ax.get_xlim(); fig.canvas.draw()
dx = (pts.total_bounds[2] - pts.total_bounds[0])
w0, h0 = dx * .018, dx * .014
ocup = [(p.x - w0 * .5, p.y - h0 * .5, p.x + w0 * .5, p.y + h0 * .5) for p in pts.geometry]
offs = [(0, 1)]
for rr in (1, 1.6, 2.3, 3.1):
    offs += [(rr * math.cos(2 * math.pi * k / 12), rr * math.sin(2 * math.pi * k / 12)) for k in range(12)]
for _, row in pts.sort_values(by="latitude", ascending=False).iterrows():
    p = row.geometry; t = str(row.numero); w = w0 * (len(t) * .55 + .3)
    for ox, oy in offs:
        cx, cy = p.x + ox * w0 * 1.15, p.y + oy * h0 * 1.15
        b = (cx - w / 2, cy - h0 / 2, cx + w / 2, cy + h0 / 2)
        if not any(not (b[2] < o[0] or b[0] > o[2] or b[3] < o[1] or b[1] > o[3]) for o in ocup):
            break
    ocup.append(b)
    if math.hypot(cx - p.x, cy - p.y) > h0 * 1.6:
        ax.plot([p.x, cx], [p.y, cy], color="#7a8a8a", lw=.35, zorder=2)
    ax.text(cx, cy, t, fontsize=4.6, ha="center", va="center", color="#1b2b33", zorder=4,
            bbox=dict(boxstyle="round,pad=.08", fc="white", ec="none", alpha=.85))
ax.set_axis_off(); ax.set_aspect("equal")
x0, x1, y0, y1 = *ax.get_xlim(), *ax.get_ylim()
ax.plot([x0 + (x1 - x0) * .05, x0 + (x1 - x0) * .05 + 500000], [y0 + (y1 - y0) * .06] * 2, color="#333", lw=2)
ax.text(x0 + (x1 - x0) * .05 + 250000, y0 + (y1 - y0) * .075, "500 km", ha="center", fontsize=7)
ax.annotate("N", xy=(.93, .95), xytext=(.93, .86), xycoords="axes fraction", ha="center", fontsize=8, arrowprops={"arrowstyle": "-|>", "color": "#333"})
ax.legend(title="Cidades por região", loc="lower right", fontsize=7, title_fontsize=7.5, frameon=False)
fig.text(.5, .02, "IBGE, Censo 2022 e malha municipal 2022. Albers equivalente, GRS80; meridiano central 55° O.", ha="center", fontsize=6.5, color="#444")
fig.savefig(A / "04_figuras" / "Figura_02_localizacao_92.png", dpi=300, bbox_inches="tight", facecolor="white")
print("ok", len(c))
