"""Scenario only. Select the largest available marginal rewards for equal-cost slots."""
import pandas as pd,numpy as np
s=pd.read_csv('data/panel.csv.gz').query('yr == 2023').dropna(subset=['j','f']).copy()
s['vol']=s.j+s.f
s['group']=np.where(s.vol>=s.vol.quantile(.75),'Top quartile','Other')+np.where(s.j<s.f,' / J below half',' / J at least half')
slots=len(s)*2
def allocate(weights,k):
    # Concavity guarantees all preceding calls are at least as valuable.
    gains=np.outer(weights,np.exp(-k*np.arange(4))*(1-np.exp(-k)))
    ranked=np.argsort(-gains.ravel(),kind='stable')[:slots]
    return np.bincount(ranked//4,minlength=len(s))
plans={'Equal':np.full(len(s),2),'Volume':allocate(s.vol,.5),'Headroom':allocate(s.f,.5)}
rows=[]
for name,x in plans.items():
    assert sum(x)==slots and min(x)>=0 and max(x)<=4
    s[name]=x
    for case,w,k in [('Base',s.f,.5),('Fast saturation',s.f,1.),('Slow saturation',s.f,.2),
                     ('Volume response',s.vol,.5),('Uniform response',np.ones(len(s)),.5)]:
        value=(w*(1-np.exp(-k*x))).sum()
        equal=w.sum()*(1-np.exp(-2*k))
        rows.append(dict(plan=name,assumption=case,calls=x.sum(),reached=(x>0).sum(),
            index=100*value/equal,optimal_index=100*(w*(1-np.exp(-k*allocate(w,k)))).sum()/equal))
pd.DataFrame(rows).to_csv('results/scenarios.csv',index=False)
s.groupby('group')[list(plans)].sum().to_csv('results/allocation.csv')
