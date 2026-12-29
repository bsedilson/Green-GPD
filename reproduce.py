"""Reproduce the biomass benchmark and sensitivity in Supporting Information, Appendix E."""
import argparse
from collections import defaultdict
from pathlib import Path
import openpyxl
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
p=argparse.ArgumentParser(description=__doc__)
g=p.add_mutually_exclusive_group(required=True)
g.add_argument("--mapbiomas",type=Path,help="Original Collection 10.1 municipal coverage workbook")
g.add_argument("--areas",type=Path,help="Included pre-aggregated area CSV")
p.add_argument("--ifn",type=Path,required=True,help="SFB official living-tree biomass CSV")
p.add_argument("--out",type=Path,default=Path("results"))
args=p.parse_args()
o=args.out
o.mkdir(parents=True,exist_ok=True)
if args.mapbiomas:
    w=openpyxl.load_workbook(args.mapbiomas,read_only=True,data_only=True)
    s=w['COVERAGE_10.1'];it=s.iter_rows(min_row=1,max_col=51,values_only=True);h=next(it); idx=[h.index(y) for y in range(2003,2024)]
    acc=defaultdict(lambda:np.zeros(21)); keys=set(); n=0
    for r in it:
     if r[0]!='Brasil' or not r[1] or r[5] is None:continue
     a=(r[1].strip(),r[2].strip(),r[3].strip(),int(r[5]))
     k=(a,r[4])
     if k in keys:raise ValueError(f'duplicate {k}')
     keys.add(k);n+=1
     acc[a]+=np.array([float(r[i] or 0) for i in idx])
    print('valid rows',n,'aggregated',len(acc),flush=True)
    out=pd.DataFrame([(*k,*v) for k,v in acc.items()],columns=['biome','state','uf','code',*range(2003,2024)])
    out.to_csv(o/"aggregated_areas.csv",index=False)
    area_file=o/"aggregated_areas.csv"
else:
    area_file=args.areas
d=pd.read_csv(args.ifn,sep=';',decimal=',')
print('IFN input rows',len(d))
d=d.loc[(d.equacoes=='AGB_Chave')&(d.sanidade=='Vivas')].copy()
print('Chave rows',len(d),'clusters',d.ua.nunique())
d['code']=d.classe_uso_da_terra.map({'Floresta Natural':3,'Savana':4,'Savana-estépica':4})
d=d.dropna(subset=['code']);d['code']=d.code.astype(int)
assert (d.area_ha>0).all() and (d.agb_media_kg_por_ha>=0).all()
d['agb_t_ha']=d.agb_media_kg_por_ha/1000
d['mass_t']=d.agb_t_ha*d.area_ha
# each UA treated as cluster; scenario CI conditional on sampled units, not official design-based interval
cl=d.groupby(['bioma','code','ua'],as_index=False).agg(area_ha=('area_ha','sum'),mass_t=('mass_t','sum'))
rng=np.random.default_rng(20261228);rows=[]
for (biome,code),x in cl.groupby(['bioma','code']):
 n=len(x); ar=x.area_ha.to_numpy();mass=x.mass_t.to_numpy(); mean=mass.sum()/ar.sum()
 if n<30:continue
 draws=[]
 for batch in range(20):
  idx=rng.integers(0,n,size=(100,n))
  draws.extend(mass[idx].sum(axis=1)/ar[idx].sum(axis=1))
 lo,hi=np.quantile(draws,[.025,.975])
 orig={3:180,4:45}[code]
 rows.append([biome,code,n,len(d[(d.bioma==biome)&(d.code==code)]),ar.sum(),orig,mean,lo,hi,100*(orig/mean-1),lo<=orig<=hi])
b=pd.DataFrame(rows,columns=['biome','code','n_clusters','rows','sample_area_ha','original_t_ha','ifn_t_ha','boot_p025','boot_p975','original_minus_ref_pct','original_within_boot_range'])
b.to_csv(o/'ifn_benchmarks.csv',index=False)
print(b.round(3).to_string(index=False))
a=pd.read_csv(area_file)
original={3:180,4:45,5:220,6:200,49:80,11:60,12:12,50:8,15:8,20:5,39:5,40:5,41:5,62:5,48:20,46:25,47:30,35:70,9:120,21:15,24:1,30:0,33:0}
a['original_t_ha']=a.code.map(original)
a=a.merge(b[['biome','code','ifn_t_ha','boot_p025','boot_p975']],on=['biome','code'],how='left',validate='many_to_one')
a['mapped']=a.ifn_t_ha.notna()
for key,col in [('reference','ifn_t_ha'),('lower','boot_p025'),('upper','boot_p975')]:
 a[key+'_t_ha']=a[col].fillna(a.original_t_ha)
pcols=['original','reference','lower','upper']
out=[]
for yr in range(2003,2024):
 z=a[['biome','state','uf','code','mapped',str(yr),*[k+'_t_ha' for k in pcols]]].copy().rename(columns={str(yr):'area_ha'})
 z['year']=yr
 for k in pcols:
  z[k+'_biomass_t']=z.area_ha*z[k+'_t_ha']
  z[k+'_value_brl']=z[k+'_biomass_t']*.47*(44/12)*250
 out.append(z)
l=pd.concat(out,ignore_index=True);l.to_csv(o/'scenario_state_biome_class_year.csv',index=False)
agg=l.groupby('year')[[k+'_value_brl' for k in pcols]].sum()
print('national values Tn',agg.loc[[2003,2023]]/1e12)
print('percentage change',100*(agg.loc[2023]/agg.loc[2003]-1))
agg.to_csv(o/'national_scenarios.csv')
st=l.groupby(['state','year'])[[k+'_value_brl' for k in pcols]].sum()
st.to_csv(o/'state_scenarios.csv')
for yr in (2003,2023):
 x=st.xs(yr,level='year')
 print('rank',yr,spearmanr(x.original_value_brl,x.reference_value_brl))
 for k in pcols:
  print(k,x[k+'_value_brl'].nlargest(5)/1e12,'AM+PA %',100*x.loc[['Amazonas','Pará'],k+'_value_brl'].sum()/x[k+'_value_brl'].sum())
 z=l[l.year.eq(yr)]
 print('reference coverage',yr, z.loc[z.mapped,'area_ha'].sum()/z.area_ha.sum(),z.loc[z.mapped,'original_value_brl'].sum()/z.original_value_brl.sum(),z.loc[z.original_t_ha.notna(),'area_ha'].sum()/z.area_ha.sum())
 print('all original biomass',z.original_biomass_t.sum()/1e9)
print('state change direction and extremes')
for k in pcols:
 x=st[k+'_value_brl'].unstack()
 change=(x[2023]/x[2003]-1)*100
 print(k,'negative',(change<0).sum(),'positive',(change>0).sum(),change.nsmallest(3).to_dict(),change.nlargest(3).to_dict())
print('unique matched UA',cl.ua.nunique(),'rows',len(d),'clusters-strata',len(cl))
print('reference no mapping',a.loc[a.code.isin([3,4])&~a.mapped,['biome','code']].drop_duplicates().to_string(index=False))
