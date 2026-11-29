# ETAPA 07 · 07_figura3_esquema_quintis.py
# Objetivo: gerar a Figura 3 (esquema dos quintis e da agregação) na paleta dos gráficos e sem espaços vazios.
# Entradas: 01_dados/localizacao_92.csv (lido para contar as 92 cidades).
# Saídas: 04_figuras/Figura_03_metodo_quintis.png/svg.
# Transformações: derivado do 04_esquema_metodo.py do Codex, sem os exemplos de seleção (que estão na Figura 1).
# Limitações: figura esquemática, sem dados espaciais.
"""Gera o esquema de seleção e classificação usando os componentes e a amostra de 2022."""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--localizacao",type=Path,default=Path(__file__).resolve().parents[1]/"01_dados"/"localizacao_92.csv")
parser.add_argument("--saida",type=Path,default=Path(__file__).resolve().parents[1]/"04_figuras")
args=parser.parse_args()
n_cidades=len(pd.read_csv(args.localizacao,dtype={"CD_MUN":str}))
dest=args.saida
dest.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","svg.hashsalt":"urbe2022"})
ink="#0C303A"
blue="#2A9A9A"
green="#1C726E"
red="#9A4336"
gray="#EEF6F7"
fig=plt.figure(figsize=(10,4.3),facecolor="white")
grid=fig.add_gridspec(2,3,height_ratios=[1.0,.78],hspace=.08,wspace=.29)
cases=[
    ("Um município elegível",["1702109","1722081"],"Araguaína integra a amostra."),
    ("Acima de 500 mil",["1600303","1600600"],"Ambos fora da amostra."),
    ("Dois municípios elegíveis",["4101408","4101507"],"Apenas Apucarana integra\na amostra."),
]


def number(v):
    return f"{v:,.0f}".replace(",",".")


fig=plt.figure(figsize=(10,3.05),facecolor="white")
ax=fig.add_axes([0,0,1,1])
ax.set(xlim=(-.1,10.1),ylim=(0,3.05))
ax.axis("off")
ax.text(.1,2.88,"Ordenação dos setores em cada cidade, pelo rendimento médio do responsável (V06004)",color=ink,weight="bold",fontsize=12.5,va="center")
ax.annotate("",xy=(9.9,2.6),xytext=(.1,2.6),arrowprops={"arrowstyle":"->","color":blue,"lw":1.4})
for i,color in enumerate(["#D4ECEC","#A8D6D6","#6FBABA","#2A9A9A","#1F5F7A"]):
    x=.1+i*1.98
    ax.add_patch(Rectangle((x,1.95),1.86,.52,fc=color,ec="white"))
    ax.text(x+.93,2.21,f"Q{i+1}",ha="center",va="center",weight="bold",fontsize=13,color="white" if i>2 else ink)
ax.text(5,1.74,"Cada quintil reúne cerca de 20% dos setores da cidade; os totais de pessoas e de domicílios variam entre quintis.",ha="center",va="center",fontsize=10.8,color=ink)
ax.text(.1,1.42,"Agregação e comparação",color=ink,weight="bold",fontsize=12.5,va="center")
items=[("Composição racial","Pessoas do grupo ÷ total de pessoas"),
       ("Serviços domiciliares","Domicílios na modalidade ÷ total de DPPO"),
       ("Referência proporcional","Participação do grupo nos cinco quintis reunidos")]
for i,(title,lines) in enumerate(items):
    x=.1+i*3.3
    ax.add_patch(Rectangle((x,.12),3.14,1.08,fc=gray,ec="#7DB7C9",lw=.85))
    ax.text(x+1.57,.88,title,ha="center",va="center",weight="bold",fontsize=11.2,color=ink)
    ax.text(x+1.57,.45,lines.replace(" ÷", chr(10)+"÷").replace(" nos cinco", chr(10)+"nos cinco"),ha="center",va="center",fontsize=10.4,linespacing=1.25,color=ink)
for ext in ["png","svg"]:
    fig.savefig(dest/f"Figura_03_metodo_quintis.{ext}",dpi=300,facecolor="white",bbox_inches="tight",pad_inches=.03,
                metadata={"Date":None} if ext=="svg" else {})
