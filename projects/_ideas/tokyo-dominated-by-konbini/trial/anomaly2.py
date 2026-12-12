import pandas as pd, numpy as np, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
d=pd.read_csv('feat2.csv'); d=d[d.km2>0.005].copy()
for k in ['pop','nshop','noffice','dwday','dhday','dnight']: d['l'+k]=np.log1p(d[k])
d['ldsta']=np.log(d.dsta+50); d['lkm2']=np.log(d.km2)
res={}
for name,f in [('night only','n_clean ~ lpop + lkm2'),
               ('+daytime','n_clean ~ lpop + ldwday + lkm2'),
               ('+daytime+station','n_clean ~ lpop + ldwday + ldsta + lkm2'),
               ('+daytime+station+latenight','n_clean ~ lpop + ldwday + ldnight + ldsta + lkm2'),('+all+shops','n_clean ~ lpop + ldwday + ldnight + ldsta + lnshop + lkm2')]:
    a=smf.negativebinomial(f,d).fit(disp=0).params['alpha']
    m=smf.glm(f,d,family=sm.families.NegativeBinomial(alpha=a)).fit()
    print(f'{name:28s} alpha={a:.3f} pseudoR2={1-m.deviance/m.null_deviance:.3f} AIC={m.aic:.0f}')
    res[name]=(m,a)
m,a=res['+daytime+station+latenight']
print(m.summary().tables[1])
mu=m.fittedvalues; r=1/a; d['mu']=mu; d['ptail']=stats.nbinom.sf(d.n_clean-1, r, r/(r+mu)); d['ratio']=d.n_clean/mu
cols=['ward','name','n_clean','n7','nf','nl','mu','ptail','pop','dwday','dnight','dsta']
print('\nmost improbable (model without OSM shop counts)')
print(d.sort_values('ptail').head(15)[cols].round(3).to_string(index=False))
print('\nlargest ratio, n_clean>=5')
print(d[d.n_clean>=5].sort_values('ratio',ascending=False).head(10)[cols+['ratio']].round(2).to_string(index=False))
print('\nfewest vs expected (deserts), mu>=3')
d['plow']=stats.nbinom.cdf(d.n_clean, r, r/(r+mu))
print(d[d.mu>=3].sort_values('plow').head(8)[cols].round(3).to_string(index=False))
d.to_csv('scored2.csv',index=False)
