"""Run from the repository root. Shares are fractions in CSV outputs."""
import pandas as pd, numpy as np, statsmodels.formula.api as sm
from scipy.stats import ttest_ind
from pathlib import Path
out=Path('results')
out.mkdir(exist_ok=True)
d=pd.read_csv('data/panel.csv.gz')
assert not d.duplicated(['id','yr']).any()
assert d[['cj','cf']].min().min()>=11 and d[['j','f']].notna().any(axis=1).all()
assert d.loc[d.yr==2022,['jm','fm','js','fs']].notna().all().all()
d['volume']=d[['j','f']].sum(axis=1)
both=d.dropna(subset=['j','f']).copy()
both['share']=both.j/both.volume
stable=both[both.groupby('id').yr.transform('size')==3]
rows=[]
for group,table in [('Reported',d),('Both visible',both),('Balanced dual',stable)]:
    for y,a in table.groupby('yr'):
        j,f,c,k=a[['j','f','cj','cf']].sum()
        rows.append(dict(cohort=group,year=y,n=len(a),j_fills=j,f_fills=f,share=j/(j+f),
            j_claims=c,f_claims=k,claim_share=c/(c+k),
            claim_low=c/(c+k+10*a.cf.isna().sum()),
            claim_high=(c+10*a.cj.isna().sum())/(c+k+10*a.cj.isna().sum())))
pd.DataFrame(rows).to_csv(out/'market.csv',index=False)
s=both[both.yr==2023].copy()
s['segment']=np.where(s.volume>=s.volume.quantile(.75),'Top quartile','Other')+np.where(s.share<.5,' / J below half',' / J at least half')
for col in ['segment','spec']:
    a=s.groupby(col).agg(n=('id','size'),j=('j','sum'),f=('f','sum'),volume=('volume','sum'))
    a['share']=a.j/a.volume
    a['cutoff']=s.volume.quantile(.75)
    a[a.n>=10].sort_values('volume',ascending=False).to_csv(out/(col+'.csv'))
# Baseline cohort and outcome visibility audit
b=both[both.yr==2022].copy()
b['expo']=(b.jm>0).astype(int)
b['rival']=(b.fm>0).astype(int)
b['logvol']=np.log(b.volume)
b['specialty']=b.spec.where(b.spec.map(b.spec.value_counts())>=50,'Other')
b=b.merge(s[['id','share']].rename(columns={'share':'future'}),how='left',validate='1:1')
b.groupby('expo').agg(n=('id','size'),retained=('future','count'),mean_share=('share','mean'),mean_volume=('volume','mean'),records=('jm','sum'),single=('js','sum')).to_csv(out/'retention.csv')
m=b.dropna(subset=['future']).copy()
m['change']=100*(m.future-m.share)
m['prior']=100*m.share
m['target']=100*m.future
m['solo']=(m.js>0).astype(int)
m['other_solo']=(m.fs>0).astype(int)
m['log_records']=np.log1p(m.jm)
controls='prior + logvol + C(specialty)'
est=[]
for label,term,rhs in [('Unadjusted change','expo','expo'),('Adjusted','expo','expo + rival + '+controls),
                       ('Single product','solo','solo + other_solo + '+controls),
                       ('Log count','log_records','log_records + rival + '+controls)]:
    fit=sm.ols(('change' if label=='Unadjusted change' else 'target')+' ~ '+rhs,m).fit(cov_type='HC3')
    lo,hi=fit.conf_int().loc[term]
    est.append(dict(model=label,n=len(m),coefficient_pp=fit.params[term],low=lo,high=hi,p=fit.pvalues[term],r2=fit.rsquared))
pd.DataFrame(est).to_csv(out/'models.csv',index=False)
a,c=[m.loc[m.expo==i,'change'] for i in [1,0]]
test=ttest_ind(a,c,equal_var=False)
pd.DataFrame([dict(exposed_n=len(a),comparison_n=len(c),exposed_change=a.mean(),comparison_change=c.mean(),
                   difference=a.mean()-c.mean(),welch_p=test.pvalue)]).to_csv(out/'welch.csv',index=False)
# A held-out prescriber has no other observations in this prediction task.
folds=np.random.default_rng(42).permutation(len(m))%5
pred=[]
for method,rhs in [('Carry forward',None),('Baseline',controls),('With payments',controls+' + expo + rival')]:
    errors=[]
    for i in range(5):
        train,valid=m[folds!=i],m[folds==i]
        yhat=valid.prior if rhs is None else sm.ols('target ~ '+rhs,train).fit().predict(valid).clip(0,100)
        errors.extend(yhat-valid.target)
    pred.append(dict(method=method,mae_pp=np.mean(np.abs(errors)),rmse_pp=np.mean(np.square(errors))**.5))
pd.DataFrame(pred).to_csv(out/'validation.csv',index=False)
