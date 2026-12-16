"""Retrospective audit only. Current addresses never enter historical models."""
import csv,zipfile,duckdb
db=duckdb.connect()
db.execute(open('cohort.sql').read())
assert db.execute('select count(*)=count(distinct (npi,yr,brand)) and min(claims)>10 from rx').fetchone()[0]
assert not db.execute('select npi,yr from rx group by all having count(distinct spec)>1').fetchall()
ids={r[0].encode() for r in db.execute('select distinct npi from panel').fetchall()}
with zipfile.ZipFile('raw/nppes.zip') as z,open('raw/registry.csv','w') as out:
    file=next(k for k in z.namelist() if k.startswith('npidata_pfile_') and k.endswith('.csv') and 'header' not in k)
    w=csv.writer(out)
    w.writerow(['npi','entity','state','taxonomy'])
    with z.open(file) as stream:
        header=next(csv.reader([stream.readline().decode('utf-8-sig')]))
        keys=['NPI','Entity Type Code','Provider Business Practice Location Address State Name','Healthcare Provider Taxonomy Code_1']
        ix=[header.index(k) for k in keys]
        for line in stream:
            if line[1:11] in ids:
                fields=next(csv.reader([line.decode('utf8')]))
                w.writerow([fields[i] for i in ix])
