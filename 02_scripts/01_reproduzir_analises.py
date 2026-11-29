"""Reproduce analyses from the supplied 2022 analytical table and Queen edges.

No source paths, account details, network access, or GIS libraries are required.
This reproduces analyses of the derived table, not extraction of IBGE raw files.
"""
from pathlib import Path
import argparse,json,hashlib,platform
import numpy as np
import pandas as pd
import scipy
from scipy import sparse,stats

RACES={'Brancos':'Branca','Pretos':'Preta','Pardos':'Parda','Amarelos':'Amarela','Indigena':'Indígena'}
SERVICES={'agua':'Água por rede','esgoto':'Esgotamento adotado','lixo':'Coleta no domicílio'}
REGIONS=['Norte','Nordeste','Centro-Oeste','Sudeste','Sul']

def digest(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()

def save(df,out,name):
 df.to_csv(out/name,index=False,encoding='utf-8-sig')

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--base',type=Path,default=Path(__file__).resolve().parents[1]/'01_dados'/'base_integrada_2022.csv.gz')
 p.add_argument('--edges',type=Path,default=Path(__file__).resolve().parents[1]/'01_dados'/'edges.csv')
 p.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'03_resultados'/'calculos')
 p.add_argument('--permutations',type=int,default=999,help='Use 0 to reproduce Moran I without permutation inference.')
 p.add_argument('--seed',type=int,default=20261007)
 args=p.parse_args()
 if args.permutations<0:p.error('--permutations must be non-negative')
 out=args.out;out.mkdir(parents=True,exist_ok=True)
 d=pd.read_csv(args.base,dtype={'CD_SETOR':str,'CD_MUN':str},low_memory=False,float_precision='round_trip')
 e=pd.read_csv(args.edges,dtype=str)
 assert d.CD_SETOR.is_unique,'Duplicated sector IDs'
 assert not e.duplicated().any(),'Duplicated edges'
 assert (e.CD_SETOR_1<e.CD_SETOR_2).all(),'Each undirected edge must appear once, sorted by ID'
 assert set(e.CD_SETOR_1).union(e.CD_SETOR_2).issubset(set(d.CD_SETOR))
 lookup=d.set_index('CD_SETOR').CD_MUN
 assert np.array_equal(e.CD_SETOR_1.map(lookup),e.CD_SETOR_2.map(lookup)),'Cross-municipality edge'
 a=d[d.V06004.gt(0)].copy()
 expected=pd.Series(np.nan,index=d.index)
 for _,x in a.groupby('CD_MUN',sort=False):expected.loc[x.index]=pd.qcut(x.V06004.rank(method='first'),5,labels=[1,2,3,4,5]).astype(float)
 assert np.allclose(expected.loc[a.index],a.Q_setores),'Quintile mismatch'
 # National/regional aggregation reconstructs counts from supplied percentages.
 # Floating-point reconstruction may differ from integer raw counts by roundoff.
 agg=[]
 for reg,x in [('Amostra nacional',a)]+[(r,a[a.NM_REGIAO==r]) for r in REGIONS]:
  for q,g in x.groupby('Q_setores'):
   for key,label in {**RACES,**SERVICES}.items():
    den=g.v0001 if key in RACES else g.V00001
    ok=g[key+'_lo'].notna()&den.gt(0)
    total=den[ok].sum()
    lower=(g.loc[ok,key+'_lo']*den[ok]).sum()/total
    upper=(g.loc[ok,key+'_hi']*den[ok]).sum()/total
    agg.append(dict(regiao=reg,quintil=int(q),indicador=key,rotulo=label,setores=len(g),denominador=total,limite_inferior=lower,limite_superior=upper))
 agg=pd.DataFrame(agg);save(agg,out,'quintis_nacional_regional.csv')
 # Pearson/Spearman conventional p-values assume independent observations.
 rows=[]
 for code,g in a.groupby('CD_MUN'):
  for key,label in {**RACES,**SERVICES}.items():
   for treatment in (['obs','lo','hi'] if key in RACES else ['mid','lo','hi']):
    z=g[['V06004',key+'_'+treatment]].dropna();x=z.iloc[:,0].to_numpy();y=z.iloc[:,1].to_numpy()
    if len(x)<4 or np.std(y)==0:continue
    for method,fun in [('Pearson',stats.pearsonr),('Spearman',stats.spearmanr)]:
     r=fun(x,y)
     rows.append(dict(CD_MUN=code,NM_MUN=g.NM_MUN.iloc[0],NM_REGIAO=g.NM_REGIAO.iloc[0],indicador=key,rotulo=label,tratamento=treatment,metodo=method,n=len(x),coeficiente=float(r.statistic),p_independencia=float(r.pvalue)))
 corr=pd.DataFrame(rows);corr['q_BY_independencia']=np.nan
 for _,g in corr.groupby(['metodo','tratamento']):corr.loc[g.index,'q_BY_independencia']=stats.false_discovery_control(g.p_independencia.to_numpy(),method='by')
 save(corr,out,'correlacoes_p_condicionais_independencia.csv')
 # Spatial diagnostics use the archived graph; no polygon reconstruction is required.
 rng=np.random.default_rng(args.seed);spatial=[]
 e['CD_MUN']=e.CD_SETOR_1.map(lookup)
 for code,g in a.groupby('CD_MUN'):
  vals=g.sort_values('CD_SETOR').reset_index(drop=True);n0=len(vals)
  indices=pd.Series(np.arange(n0),index=vals.CD_SETOR)
  ec=e[e.CD_MUN==code];ii=ec.CD_SETOR_1.map(indices);jj=ec.CD_SETOR_2.map(indices)
  assert ii.notna().all() and jj.notna().all()
  i=ii.to_numpy(dtype=int);j=jj.to_numpy(dtype=int)
  wmat=sparse.csr_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(n0,n0))
  assert wmat.diagonal().sum()==0 and (wmat-wmat.T).nnz==0
  for col,label in [('V06004','Rendimento')]+[(k+'_obs',v) for k,v in RACES.items()]+[(k+'_mid',v) for k,v in SERVICES.items()]:
   y=vals[col].to_numpy(dtype=float);ok=np.isfinite(y);ww=wmat[ok][:,ok];yv=y[ok]
   island=np.asarray(ww.sum(axis=1)).ravel()==0;ww=ww[~island][:,~island];yv=yv[~island];n=len(yv)
   if n<4 or np.std(yv)==0:continue
   deg=np.asarray(ww.sum(axis=1)).ravel();ww=sparse.diags(1/deg)@ww
   assert np.allclose(np.asarray(ww.sum(axis=1)).ravel(),1)
   z=yv-yv.mean();den=z@z;I=float(z@(ww@z)/den);EI=-1/(n-1);exceed=0
   for start in range(0,args.permutations,100):
    nb=min(100,args.permutations-start);zp=rng.permuted(np.broadcast_to(z,(nb,n)),axis=1)
    simulated=np.sum(zp*(ww@zp.T).T,axis=1)/den
    exceed+=np.sum(np.abs(simulated-EI)>=abs(I-EI))
   pv=(1+int(exceed))/(args.permutations+1) if args.permutations else np.nan
   spatial.append(dict(CD_MUN=code,NM_MUN=vals.NM_MUN.iloc[0],indicador=col,rotulo=label,n=n,ilhas_excluidas=int(island.sum()),I=I,esperanca=EI,p_permutacao_bicaudal=pv))
 moran=pd.DataFrame(spatial)
 moran['q_BY']=stats.false_discovery_control(moran.p_permutacao_bicaudal.to_numpy(),method='by') if args.permutations else np.nan
 save(moran,out,'Moran_Queen.csv')
 info={'base_sha256':digest(args.base),'edges_sha256':digest(args.edges),'setores':len(d),'municipios':int(d.CD_MUN.nunique()),'setores_renda_valida':len(a),'arestas_nao_direcionadas':len(e),'testes_Moran':len(moran),'permutacoes':args.permutations,'semente':args.seed,'versoes':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__},'limitacoes':['Reproduz analise da base derivada fornecida; nao reconstrui supressoes a partir dos arquivos brutos IBGE.','P-valores de correlacao supoem independencia; Moran nao corrige esses p-valores.','Permutacoes zero gera somente I, sem p ou q de Moran.','Nao reproduz sensibilidade coleta+cacamba, mapas ou extracao de DPPO; dependem dos insumos adicionais documentados.']}
 (out/'execucao.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(info,ensure_ascii=True))

if __name__=='__main__':main()

