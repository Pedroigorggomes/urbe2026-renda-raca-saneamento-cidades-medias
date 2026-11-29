# ETAPA 04 · 04_graficos_quintis_e_regioes.py
# Objetivo: regerar as Figuras 4, 5, 6 e 8 do artigo (correlações, composição racial por quintil, saneamento por quintil e contraste regional Q1-Q5) com a paleta da dissertação.
# Entradas: 01_dados/base_integrada_2022.csv.gz; 03_resultados/calculos/quintis_nacional_regional.csv e correlacoes_p_condicionais_independencia.csv (gerados pelo script 01).
# Saídas: 04_figuras/Figura_03..06_*.png/svg (nomes de arquivo herdados; no artigo correspondem às Figuras 4, 5, 6 e 8).
# Transformações: cópia do script 02_figuras_e_discrepancia.py do Codex, alterando só o dicionário de cores e o destino; não grava CSV.
# Variáveis criadas: nenhuma nova; usa os pontos médios dos limites de divulgação já calculados.
# Critérios: branca e preta mantêm as cores da dissertação; parda em oliva médio, amarela em ouro, indígena em terracota; serviços em azul-petróleo.
# Suposições: os resultados do Codex foram conferidos (04_Conferencia).
# Limitações: as figuras herdam o layout do Codex.
"""Recria as figuras analíticas a partir dos setores de 2022 e das saídas do script 01."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, FixedLocator

ANALISE = Path(__file__).resolve().parents[1]
RESULTADOS = ANALISE / "03_resultados" / "calculos"
FIGURAS = ANALISE / "04_figuras"
CATEGORIAS = {"Brancos": "Branca", "Pretos": "Preta", "Amarelos": "Amarela",
              "Pardos": "Parda", "Indigena": "Indígena"}
SERVICOS = {"agua":"Água por rede", "esgoto":"Esgotamento", "lixo":"Coleta no domicílio"}
# Amostras das cores contínuas/áreas centrais nos TIFF do artigo. Tipos de traço e
# formas dos marcadores distinguem séries de luminância próxima.
# Paleta da versão Claude: preserva branca (verde-azulado) e preta (quase preto) da dissertação;
# parda em oliva médio, amarela em ouro e indígena em terracota para separar tons;
# serviços em azul-petróleo (família "atende" da infografia da dissertação), por luminância e marcador.
COR = {"Brancos":"#2A9A9A","Pretos":"#0C303A","Amarelos":"#D4A017",
       "Pardos":"#7A8417","Indigena":"#B5523B","agua":"#7DB7C9","esgoto":"#1F5F7A","lixo":"#4E8F8F"}
MARCAS = {"Brancos":"o","Pretos":"s","Amarelos":"^","Pardos":"D","Indigena":"v",
          "agua":"o","esgoto":"s","lixo":"^"}
REGIOES = ["Norte","Nordeste","Centro-Oeste","Sudeste","Sul"]
FONT = {"font.family":"DejaVu Sans","font.size":9,"axes.titlesize":10,"axes.titleweight":"bold",
        "axes.labelsize":9,"axes.edgecolor":"#283B48","axes.linewidth":0.7,"xtick.labelsize":8,
        "ytick.labelsize":8,"svg.fonttype":"none","axes.unicode_minus":True,"text.color":"#142932",
        "xtick.color":"#263740","ytick.color":"#263740","axes.labelcolor":"#142932","svg.hashsalt":"urbe2022"}


def br(value, digits=2):
    return f"{value:.{digits}f}".replace(".",",").replace("-","−")


def write_frame(data, name):
    return None
def _old_write_frame(data, name):
    data.to_csv(RESULTADOS / name, index=False, encoding="utf-8-sig")


def save_figure(fig, stem):
    for ext in ["svg","png"]:
        fig.savefig(FIGURAS / f"{stem}.{ext}", dpi=350, bbox_inches="tight", pad_inches=0.06,
                    facecolor="white", metadata={"Date":None} if ext=="svg" else {})
    plt.close(fig)


def quintiles(ax):
    ax.set_xticks(range(1,6),[f"Q{i}" for i in range(1,6)])
    ax.set_xlim(.83,5.17)


def style_axis(ax):
    ax.tick_params(width=.65,length=3,pad=3)
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#DDE3E3",linewidth=.45)


def correlacoes(base, corr):
    fig, axes = plt.subplots(2,3,figsize=(7.6,4.45),layout="constrained")
    rows = []
    for ax,(k,label) in zip(axes.flat,CATEGORIAS.items()):
        g = base[["V06004",k+"_obs"]].dropna()
        x,y = g.iloc[:,0],g.iloc[:,1]
        fit = stats.linregress(x,y)
        muni = corr[(corr.indicador==k)&(corr.tratamento=="obs")&(corr.metodo=="Pearson")]
        rows.append(dict(categoria=label,setores=len(g),r_conjunto=fit.rvalue,municipios=len(muni),
                         mediana_r_municipal=muni.coeficiente.median(),inclinacao=fit.slope,intercepto=fit.intercept))
        ax.scatter(x,y,s=2.1,c=COR[k],alpha=.32,edgecolors="none",rasterized=True)
        xx = np.geomspace(x.min(),x.max(),350)
        ax.plot(xx,fit.intercept+fit.slope*xx,color="#A42C32",lw=1.0)
        ax.set_xscale("log")
        ax.set_xlim(380,135000)
        if k=="Amarelos":
            top = 5 * np.ceil(y.max() / 5)
            ax.set_ylim(-.6,top+.7)
            ax.set_yticks(np.arange(0,top+1,5))
        else:
            ax.set_ylim(-2,103)
            ax.set_yticks([0,25,50,75,100])
        ax.xaxis.set_major_locator(FixedLocator([500,2000,10000,50000]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{v/1000:g}".replace(".",",")))
        ax.xaxis.set_minor_locator(FixedLocator([]))
        ax.set_title(f"{label}   ·   r = {br(fit.rvalue,3)}",loc="left")
        style_axis(ax)
    last=axes.flat[-1]
    last.axis("off")
    last.text(.03,.85,"Cada ponto representa\num setor censitário.",va="top",fontsize=9,linespacing=1.3)
    last.plot([.04,.21],[.45,.45],color="#A42C32",lw=1.3,transform=last.transAxes)
    last.text(.25,.45,"Ajuste linear em reais",va="center",fontsize=8)
    last.text(.03,.26,"Coeficiente de Pearson\ndos setores reunidos",va="center",fontsize=8,linespacing=1.3)
    last.set_xlim(0,1)
    last.set_ylim(0,1)
    fig.supxlabel("Rendimento médio mensal do responsável (mil R$, escala logarítmica)",fontsize=9)
    fig.supylabel("Participação no setor (%)",fontsize=9)
    write_frame(pd.DataFrame(rows),"figura_03_correlacoes_conjunto.csv")
    save_figure(fig,"Figura_04_correlacoes_raciais_2022")


def discrepancias(agg):
    race=agg[agg.indicador.isin(CATEGORIAS)].copy()
    for bound in ["inferior","superior"]:
        race["total_"+bound]=race["limite_"+bound]*race.denominador
    grouped=race.groupby(["regiao","indicador"])
    for bound in ["inferior","superior"]:
        race["referencia_"+bound]=grouped["total_"+bound].transform("sum")/grouped.denominador.transform("sum")
    race["discrepancia_pp_inferior"]=race.limite_inferior-race.referencia_superior
    race["discrepancia_pp_superior"]=race.limite_superior-race.referencia_inferior
    race["referencia"]=(race.referencia_inferior+race.referencia_superior)/2
    race["ponto_medio"]=(race.limite_inferior+race.limite_superior)/2
    race=race.drop(columns=["total_inferior","total_superior"])
    write_frame(race,"figura_04_composicao_referencia_discrepancia.csv")
    return race


def plot_group(ax,g,key):
    ax.fill_between(g.quintil,g.limite_inferior,g.limite_superior,color=COR[key],alpha=.25,lw=0)
    ax.axhline(g.referencia.iloc[0],color=COR[key],ls=(0,(3,2)),lw=.9)
    ax.plot(g.quintil,g.ponto_medio,marker=MARCAS[key],color=COR[key],lw=1.55,ms=4,
            label=CATEGORIAS[key],markeredgecolor="#34413B",markeredgewidth=.3)


def composicao(race):
    national=race[race.regiao=="Amostra nacional"]
    fig,ax=plt.subplots(figsize=(7.1,3.85))
    fig.subplots_adjust(left=.095,right=.985,top=.98,bottom=.235)
    zoom=ax.inset_axes([.095,.245,.315,.245])
    for k in CATEGORIAS:
        g=national[national.indicador==k].sort_values("quintil")
        plot_group(ax,g,k)
        if k in ["Amarelos","Indigena"]:
            plot_group(zoom,g,k)
    ax.set_ylim(-2,65)
    ax.set_yticks(range(0,61,10))
    quintiles(ax)
    ax.set_xlabel("Quintis municipais de rendimento do responsável",labelpad=3)
    ax.set_ylabel("Participação na população (%)")
    style_axis(ax)
    quintiles(zoom)
    zoom.set_ylim(0,1.0)
    zoom.set_yticks([0,.5,1],["0","0,5","1,0"])
    zoom.tick_params(labelsize=6,length=2,pad=2)
    zoom.set_title("Amarela e indígena (%)",fontsize=7,pad=2,loc="left",weight="normal")
    handles,labels=ax.get_legend_handles_labels()
    ax.legend(handles,labels,loc="upper center",bbox_to_anchor=(.5,-.175),ncol=5,
              frameon=False,columnspacing=1.35,handlelength=1.7)
    save_figure(fig,"Figura_05_composicao_racial_quintis_2022")


def saneamento(agg):
    national=agg[(agg.regiao=="Amostra nacional")&agg.indicador.isin(SERVICOS)].copy()
    national["atendidos"]=(national.limite_superior+national.limite_inferior)/2
    national["fora_modalidade"]=100-national.atendidos
    national["fora_inferior"]=100-national.limite_superior
    national["fora_superior"]=100-national.limite_inferior
    write_frame(national,"figura_05_atendimento_e_complemento.csv")
    fig,ax=plt.subplots(figsize=(7.1,3.74))
    fig.subplots_adjust(left=.11,right=.985,top=.98,bottom=.19)
    for k, label in SERVICOS.items():
        g=national[national.indicador==k].sort_values("quintil")
        for middle,lower,upper,linestyle in [
                ("atendidos","limite_inferior","limite_superior","-"),
                ("fora_modalidade","fora_inferior","fora_superior","--")]:
            ax.plot(g.quintil,g[middle],marker=MARCAS[k],ls=linestyle,lw=1.65,ms=4.8,color=COR[k],
                    markeredgecolor="#34413B",markeredgewidth=.3)
            ax.fill_between(g.quintil,g[lower],g[upper],color=COR[k],lw=0,alpha=.25)
    handles=[Line2D([],[],color=COR[k],ls="-",marker=MARCAS[k],lw=1.4,ms=4,label=s) for k,s in SERVICOS.items()]
    legend=ax.legend(handles=handles,loc="center left",bbox_to_anchor=(.02,.510),frameon=False,fontsize=8,
                     handlelength=2.1,borderaxespad=0)
    ax.add_artist(legend)
    ax.legend(handles=[Line2D([],[],color="#283B48",lw=1.3,ls=ls,label=lab)
                       for ls,lab in [("-","Na modalidade"),("--","Fora da modalidade")]],
              loc="center right",bbox_to_anchor=(.97,.51),frameon=False,fontsize=8)
    ax.set_ylim(-2,102)
    ax.set_yticks([0,20,40,60,80,100])
    ax.set_xlabel("Quintis municipais de rendimento do responsável")
    ax.set_ylabel("Domicílios permanentes ocupados (%)")
    quintiles(ax)
    style_axis(ax)
    save_figure(fig,"Figura_06_saneamento_DPPO_2022")


def regional(agg):
    fig, all_axes=plt.subplots(2,3,figsize=(7.65,4.35),layout="constrained")
    for ax,(k,label) in zip(all_axes.flat,[*CATEGORIAS.items(),("esgoto","Esgotamento")]):
        g=agg[(agg.indicador==k)&agg.regiao.isin(REGIOES)].copy()
        g["mid"]=(g.limite_inferior+g.limite_superior)/2
        vals=g.pivot(index="regiao",columns="quintil",values="mid").loc[REGIOES]
        pos=np.arange(len(vals))
        ax.hlines(pos,vals[1],vals[5],color=COR[k],lw=1.5)
        ax.scatter(vals[1],pos,s=23,facecolor="white",edgecolor=COR[k],zorder=3)
        ax.scatter(vals[5],pos,s=23,facecolor=COR[k],edgecolor="#303B33",linewidth=.4,zorder=3)
        ax.set_yticks(pos,REGIOES if ax in all_axes[:,0] else [""]*5)
        ax.set_ylim(4.4,-.4)
        ax.set_xlim(left=0)
        ax.set_title(label,loc="left")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p: f"{x:g}".replace(".",",")))
        ax.set_xlabel("Pessoas (%)" if k in CATEGORIAS else "Domicílios (%)",fontsize=8)
        style_axis(ax)
    fig.legend(handles=[Line2D([],[],ls="",marker="o",ms=5,markerfacecolor=face,markeredgecolor="#283B48",label=label)
                        for face,label in [("white","Q1  ·  menor rendimento"),("#283B48","Q5  ·  maior rendimento")]],
               loc="outside lower center",ncol=2,frameon=False,fontsize=8)
    save_figure(fig,"Figura_08_gradientes_regionais_2022")


if __name__=="__main__":
    plt.rcParams.update(FONT)
    FIGURAS.mkdir(parents=True,exist_ok=True)
    base=pd.read_csv(ANALISE/"01_dados/base_integrada_2022.csv.gz",dtype={"CD_SETOR":str,"CD_MUN":str},float_precision="round_trip")
    agg=pd.read_csv(RESULTADOS/"quintis_nacional_regional.csv",float_precision="round_trip")
    correlations=pd.read_csv(RESULTADOS/"correlacoes_p_condicionais_independencia.csv",float_precision="round_trip")
    correlacoes(base[base.V06004.gt(0)],correlations)
    composicao(discrepancias(agg))
    saneamento(agg)
    regional(agg)
