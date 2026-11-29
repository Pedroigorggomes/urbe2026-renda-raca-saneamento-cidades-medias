"""Recalcula os campos numéricos de S1–S8 e compara pela chave de cada linha."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"01_dados"
OUT=ROOT/"03_resultados"/"calculos"
RACE={"Brancos":"Branca","Pretos":"Preta","Pardos":"Parda","Amarelos":"Amarela","Indigena":"Indígena"}
SVC={"agua":"Água por rede","esgoto":"Esgotamento adotado","lixo":"Coleta no domicílio"}


def read(path):
    return pd.read_csv(path,dtype={"CD_SETOR":str,"CD_MUN":str},float_precision="round_trip")


def check(name, reproduced, keys, columns):
    file,=args.suplemento.glob(f"Tabela_{name}_*.csv")
    expected=read(file)
    left=expected.set_index(keys).sort_index()
    right=reproduced.set_index(keys).sort_index()
    if not left.index.is_unique or not right.index.is_unique or not left.index.equals(right.index):
        raise ValueError(f"Chaves incompatíveis na tabela {name}")
    deltas={}
    for key in columns:
        if not np.array_equal(left[key].isna(),right[key].isna()):
            raise ValueError(f"Valores ausentes incompatíveis em {name} / {key}")
        deltas[key]=float((left[key]-right[key]).abs().max())
    return {"id":name,"linhas":len(left),"chaves":keys,"desvio_maximo_absoluto_por_campo":deltas,
            "sha256_referencia":hashlib.sha256(file.read_bytes()).hexdigest()}


def sensitivity_income(a):
    rows=[]
    for cid, part in a.groupby("CD_MUN"):
        for income in ["V06004","V06006"]:
            for k in RACE:
                for orig,treatment in [("obs","exclusao_celula_suprimida"),("lo","limite_inferior"),("hi","limite_superior")]:
                    clean=part[[income,k+"_"+orig,"v0001"]].dropna()
                    # Reconstrói as contagens inteiras antes da divisão a fim de
                    # preservar os empates entre frações equivalentes no Spearman.
                    count=np.rint(clean[k+"_"+orig]*clean.v0001/100)
                    pct=100*count/clean.v0001
                    assert np.allclose(clean[k+"_"+orig],pct)
                    for method in ["pearson","spearman"]:
                        rows.append((cid,income,k,treatment,method,len(clean),clean[income].corr(pct,method=method)))
    return pd.DataFrame(rows,columns=["CD_MUN","renda","categoria_racial","tratamento_supressao","metodo","n","correlacao"])


def sensitivity_waste(a,zip_path):
    cols=[f"V{i:05d}" for i in range(397,403)]
    file=DATA/"coleta_2022_categorias_ibge.csv"
    if zip_path:
        parts=[]
        with zipfile.ZipFile(zip_path) as archive:
            member,=[n for n in archive.namelist() if n.lower().endswith(".csv")]
            with archive.open(member) as stream:
                for chunk in pd.read_csv(stream,sep=";",dtype=str,encoding="latin1",usecols=["setor",*cols],chunksize=35000):
                    parts.append(chunk[chunk.setor.isin(a.CD_SETOR)])
        columns=pd.concat(parts).rename(columns={"setor":"CD_SETOR"}).sort_values("CD_SETOR")
        columns.to_csv(file,index=False,encoding="utf-8-sig")
    raw=read(file)
    assert raw.CD_SETOR.is_unique and set(raw.CD_SETOR)==set(a.CD_SETOR)
    for col in cols:
        actual=raw[col].dropna()
        mask=~actual.astype(str).str.fullmatch(r"[0-9]+(?:\.0+)?")
        assert set(actual[mask]) <= {"X","x"}
        raw[col]=pd.to_numeric(raw[col],errors="coerce")
    b=a.merge(raw,on="CD_SETOR",validate="one_to_one")
    b["lo"]=b[cols[:2]].fillna(0).sum(axis=1)
    b["hi"]=(b.V00001-b[cols[2:]].fillna(0).sum(axis=1)).where(b[cols[:2]].isna().any(axis=1),b.lo)
    assert b.lo.le(b.hi).all() and b.hi.le(b.V00001).all()
    rows=[]
    for reg,group in [("Amostra nacional",b),*b.groupby("NM_REGIAO")]:
        for q,z in group.groupby("Q_setores"):
            den=z.V00001.sum()
            rows.append((reg,int(q),den,100*z.lo.sum()/den,100*z.hi.sum()/den,
                         (z.lixo_lo*z.V00001).sum()/den,(z.lixo_hi*z.V00001).sum()/den))
    return pd.DataFrame(rows,columns=["regiao","quintil","DPPO","domicilio_ou_cacamba_inferior",
        "domicilio_ou_cacamba_superior","so_domicilio_inferior","so_domicilio_superior"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suplemento",type=Path,default=ROOT/"03_resultados"/"tabelas_suplementares")
    parser.add_argument("--extrair-coleta-do-zip",type=Path,help="ZIP original IBGE Características do domicílio, parte 2")
    args=parser.parse_args()
    d=read(DATA/"base_integrada_2022.csv.gz")
    a=d[d.V06004.gt(0)].copy()
    assert a.V06006.gt(0).all() and set(d[d.V06006.gt(0)].CD_SETOR)==set(a.CD_SETOR)
    cities=d.assign(positivo=d.V06004.gt(0)).groupby(["CD_MUN","NM_MUN","NM_REGIAO"],as_index=False).agg(
        setores=("CD_SETOR","count"),populacao=("v0001","sum"),DPPO=("V00001","sum"),setores_renda=("positivo","sum"))
    cities["cobertura_rendimento_pct"]=100*cities.setores_renda/cities.setores
    quintiles=a.groupby(["CD_MUN","Q_setores"],as_index=False).agg(setores=("CD_SETOR","size"),pessoas=("v0001","sum"),
        rendimento_min=("V06004","min"),rendimento_max=("V06004","max"))
    amplitude=[]
    for col,name in [("V06004","Rendimento médio do responsável (R$)"),("V06006","Rendimento mediano do responsável (R$)"),
            *((k+"_obs",v+" (%)") for k,v in RACE.items()),*((k+"_mid",v+" (%)") for k,v in SVC.items())]:
        z=a[col].dropna()
        amplitude.append((name,len(z),z.min(),z.median(),z.max()))
    amplitude=pd.DataFrame(amplitude,columns=["indicador","n","minimo","mediana","maximo"])
    checks=[
        check("S1",cities,["CD_MUN","NM_MUN","NM_REGIAO"],["setores","populacao","DPPO","setores_renda","cobertura_rendimento_pct"]),
        check("S2",quintiles,["CD_MUN","Q_setores"],["setores","pessoas","rendimento_min","rendimento_max"]),
        check("S3",amplitude,["indicador"],["n","minimo","mediana","maximo"]),
        check("S4",read(OUT/"quintis_nacional_regional.csv"),["regiao","quintil","indicador"],
              ["setores","denominador","limite_inferior","limite_superior"]),
        check("S5",read(OUT/"correlacoes_p_condicionais_independencia.csv"),["CD_MUN","indicador","tratamento","metodo"],
              ["n","coeficiente","p_independencia","q_BY_independencia"]),
        check("S6",read(OUT/"Moran_Queen.csv"),["CD_MUN","indicador"],["n","ilhas_excluidas","I","esperanca","p_permutacao_bicaudal","q_BY"]),
        check("S7",sensitivity_income(a),["CD_MUN","renda","categoria_racial","tratamento_supressao","metodo"],["n","correlacao"]),
        check("S8",sensitivity_waste(a,args.extrair_coleta_do_zip),["regiao","quintil"],["DPPO","domicilio_ou_cacamba_inferior",
              "domicilio_ou_cacamba_superior","so_domicilio_inferior","so_domicilio_superior"])]
    payload={"tolerancia_absoluta":1e-10,"tabelas":checks,"linhas":sum(row["linhas"] for row in checks)}
    (OUT/"conferencia_S1_a_S8.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    for row in checks:
        print(row["id"],row["linhas"],max(row["desvio_maximo_absoluto_por_campo"].values()))
    if any(max(row["desvio_maximo_absoluto_por_campo"].values()) > 1e-10 for row in checks):
        raise ValueError("Diferença acima da tolerância. Consultar conferencia_S1_a_S8.json.")
