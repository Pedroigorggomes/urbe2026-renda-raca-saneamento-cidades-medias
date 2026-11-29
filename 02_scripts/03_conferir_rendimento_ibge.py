"""Confronta cada valor de rendimento utilizado com o arquivo setorial oficial do IBGE."""
from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile
import argparse
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
URL=("https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/"
     "Agregados_por_Setores_Censitarios_Rendimento_do_Responsavel/"
     "Agregados_por_setores_renda_responsavel_BR_20260508_csv.zip")

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--zip",type=Path,help="Arquivo CSV compactado do IBGE de 08/05/2026. Na ausência, baixa do endereço oficial.")
args=parser.parse_args()
if args.zip is None:
    with urlopen(URL,timeout=120) as response:
        payload=response.read()
else:
    payload=args.zip.read_bytes()
with ZipFile(BytesIO(payload)) as archive:
    member,=archive.namelist()
    with archive.open(member) as stream:
        income=pd.read_csv(stream,sep=";",dtype=str,usecols=["CD_SETOR","V06004","V06006"])
sectors=pd.read_csv(ROOT/"01_dados/base_integrada_2022.csv.gz",usecols=["CD_SETOR","V06004","V06006"],dtype={"CD_SETOR":str})
assert income.CD_SETOR.is_unique and sectors.CD_SETOR.is_unique
joined=sectors.merge(income,on="CD_SETOR",how="left",validate="one_to_one",indicator=True,suffixes=("_analise","_oficial"))
result={"fonte":URL,"versao":"2026-05-08","sha256_zip":hashlib.sha256(payload).hexdigest(),
        "linhas_no_csv_oficial":len(income),"setores_da_amostra":len(joined),"sem_linha_tematica":int(joined._merge.eq("left_only").sum()),
        "variaveis":{}}
for k in ["V06004","V06006"]:
    source=joined[k+"_oficial"]
    values=pd.to_numeric(source,errors="coerce")
    selected=joined[k+"_analise"]
    disclosed=values.gt(0)
    different=~np.isclose(selected,values.where(disclosed),rtol=0,atol=1e-10,equal_nan=True)
    result["variaveis"][k]={"positivos":int(disclosed.sum()),"ausentes_na_linha_tematica":int((~disclosed & joined._merge.eq("both")).sum()),
                            "valores_divergentes":int(different.sum()),"maximo_desvio_absoluto":float((selected-values).abs().max())}
(ROOT/"05_auditoria/conferencia_rendimento_ibge.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(result,ensure_ascii=True))
assert all(v["valores_divergentes"]==0 for v in result["variaveis"].values())
