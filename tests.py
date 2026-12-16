import pandas as pd
import numpy as np
def read(key):
    return pd.read_csv('results/'+key+'.csv')
market=read('market')
assert (market.claim_low<=market.claim_share+1e-10).all()
assert (market.claim_share<=market.claim_high+1e-10).all()
assert market.query("cohort=='Balanced dual'").n.nunique()==1
assert read('retention').retained.sum()==read('models').n.iloc[0]
assert np.isclose(read('welch').difference.iloc[0],read('models').coefficient_pp.iloc[0])
a=read('scenarios')
assert a.calls.nunique()==1 and (a['index']<=a.optimal_index+1e-8).all()
assert np.allclose(a.query("plan=='Equal'")['index'],100)
assert (read('allocation').iloc[:,1:].sum()==a.calls.iloc[0]).all()
assert read('segment').n.sum()==market.query("cohort=='Both visible' and year==2023").n.iloc[0]
print('All consistency checks passed.')
