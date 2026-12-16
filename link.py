"""Aggregate payment mentions before linking to avoid multiplying prescriptions."""
import duckdb,pandas as pd
db=duckdb.connect(config={'threads':4,'memory_limit':'1800MB'})
products=','.join(f"upper(trim(Name_of_Drug_or_Biological_or_Device_or_Medical_Supply_{i}))" for i in range(1,6))
db.execute(f"""
create table meals as
with mentions as (
select Covered_Recipient_NPI npi, Record_ID rid,
       list_filter([{products}],lambda x: x is not null and x!='') as brands
from read_csv('raw/pay.csv',header=true,auto_detect=false,columns={{
{','.join(repr(c.strip())+":'VARCHAR'" for c in open('raw/pay.csv').readline().split(','))}
}},delim=',',quote='"',escape='"',encoding='latin-1')
where lower(trim(Nature_of_Payment_or_Transfer_of_Value))='food and beverage'
)
select npi,rid, list_contains(brands,'JARDIANCE') as jmeal,
list_contains(brands,'FARXIGA') as fmeal, len(brands)=1 as solo
from mentions where list_contains(brands,'JARDIANCE') or list_contains(brands,'FARXIGA');
""")
assert db.execute("select count(*)=count(distinct rid) from meals").fetchone()[0]
payments=db.execute("""select npi,sum(jmeal::int) as jm,sum(fmeal::int) as fm,
sum((jmeal and solo)::int) as js,sum((fmeal and solo)::int) as fs
from meals group by npi""").df()
panel=pd.read_csv('raw/cohort.csv',dtype={'npi':str})
registry=pd.read_csv('raw/registry.csv',dtype=str)
base=panel[panel.yr==2022][['npi']].merge(payments,how='left',validate='1:1').fillna(0)
audit=panel[['npi']].drop_duplicates().merge(registry,how='left',validate='1:1')
pd.DataFrame([dict(unique_npis=len(audit),registry_matches=audit.npi.isin(registry.npi).sum(),
    individuals=(audit.entity=='1').sum(),current_FL=(audit.state=='FL').sum(),
    listed_taxonomy=audit.taxonomy.count())]).to_csv('results/registry.csv',index=False)
# Exchange NPI for a random-order key. Exclude names, addresses and individual amounts.
keys=panel[['npi']].drop_duplicates().sample(frac=1,random_state=101).reset_index(drop=True)
keys['id']=keys.index+1
panel.merge(keys).merge(base.assign(yr=2022),how='left',on=['npi','yr']).drop(columns='npi').sort_values(['id','yr']).to_csv('data/panel.csv.gz',index=False,compression={'method':'gzip','mtime':0})
