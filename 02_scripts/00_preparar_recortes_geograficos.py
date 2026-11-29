# -*- coding: utf-8 -*-
# ETAPA 00 · 00_preparar_recortes_geograficos.py
# Objetivo: extrair das malhas completas da dissertação os recortes geográficos pequenos usados nas figuras do artigo,
#   para que o acervo seja reproduzível sem as malhas nacionais.
# Entradas (fora do acervo; executado uma vez pelo autor):
#   - Manchas_Urbanas_Populacao_Total_Raca.shp: mancha urbana municipal (setores de situação 1, 2 e 3) com PR = população urbana;
#   - BR_Municipios_2022.shp: malha municipal do IBGE (2022);
#   - mid_sized_cities_inequality_data_2022.gpkg: setores urbanos das 92 cidades;
#   - coordenadas_localizacao_92.csv: ponto interior do setor mais populoso de cada cidade.
# Saídas (01_dados/):
#   - exemplos_conurbacao.gpkg (camadas 'manchas' e 'municipios') para a Figura 1;
#   - ufs_2022_simplificado.gpkg (UFs dissolvidas da malha municipal, geometria simplificada em 500 m) para a Figura 2;
#   - setores_palmas_mossoro.gpkg (setores urbanos de Palmas e Mossoró) para a Figura 9;
#   - localizacao_92.csv (código, nome, UF, região, longitude, latitude).
# Transformações: filtragem por código municipal, dissolução por UF e simplificação; nenhum valor estatístico é alterado.
# Variáveis: PR (população urbana do município, pessoas), mantida da camada de manchas.
# Critérios: população urbana = soma de V0001 dos setores urbanos de situação 1, 2 e 3; nunca a população municipal total.
# Suposições: as malhas da dissertação correspondem às do IBGE de 2022 (conferido na rodada de revisão).
# Limitações: a simplificação das UFs serve apenas à cartografia de localização.
from pathlib import Path
import pandas as pd
import geopandas as gpd
import pyogrio

ACERVO = Path(__file__).resolve().parents[1]
DADOS = ACERVO / "01_dados"
import argparse
ap = argparse.ArgumentParser(description="Extrai os recortes geográficos pequenos do acervo a partir das malhas completas.")
ap.add_argument("--manchas", type=Path, required=True, help="Manchas_Urbanas_Populacao_Total_Raca.shp (mancha urbana municipal com PR)")
ap.add_argument("--municipios", type=Path, required=True, help="BR_Municipios_2022.shp (IBGE)")
ap.add_argument("--setores", type=Path, required=True, help="GeoPackage com os setores urbanos das 92 cidades")
ap.add_argument("--coordenadas", type=Path, required=True, help="CSV com CD_SETOR, CD_MUN, NM_MUN, NM_REGIAO, longitude, latitude")
a = ap.parse_args()
MANCHAS, MUNIC, SETORES, COORD = a.manchas, a.municipios, a.setores, a.coordenadas
EXEMPLOS = ["1702109", "1722081", "1600303", "1600600", "2504009", "2508307", "2509206", "2512408", "2512507"]

where = "CD_MUN IN (" + ",".join(f"'{c}'" for c in EXEMPLOS) + ")"
m = pyogrio.read_dataframe(MANCHAS, where=where, columns=["CD_MUN", "NM_MUN", "NM_UF", "PR"])
m["CD_MUN"] = m.CD_MUN.astype(str)
m = m.dissolve("CD_MUN", aggfunc={"NM_MUN": "first", "NM_UF": "first", "PR": "sum"}).reset_index()
m.to_file(DADOS / "exemplos_conurbacao.gpkg", layer="manchas", driver="GPKG")
mu = pyogrio.read_dataframe(MUNIC, columns=["CD_MUN", "NM_MUN", "SIGLA_UF"])
mu["CD_MUN"] = mu.CD_MUN.astype(str)
mu[mu.CD_MUN.isin(EXEMPLOS)].to_file(DADOS / "exemplos_conurbacao.gpkg", layer="municipios", driver="GPKG")
uf = mu.to_crs("+proj=aea +lat_1=-5 +lat_2=-42 +lat_0=-25 +lon_0=-55 +ellps=GRS80 +units=m +no_defs").dissolve("SIGLA_UF").reset_index()[["SIGLA_UF", "geometry"]]
uf["geometry"] = uf.geometry.simplify(500)
uf.to_file(DADOS / "ufs_2022_simplificado.gpkg", driver="GPKG")
s = gpd.read_file(SETORES, columns=["CD_SETOR", "CD_MUN", "NM_MUN"], where="NM_MUN IN ('Palmas','Mossoró')")
s.to_file(DADOS / "setores_palmas_mossoro.gpkg", driver="GPKG")
pd.read_csv(COORD, dtype={"CD_SETOR": str, "CD_MUN": str}).drop(columns=["CD_SETOR"]).to_csv(DADOS / "localizacao_92.csv", index=False, encoding="utf-8")
print("ok", len(m), len(uf), len(s))
