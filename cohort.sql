-- Florida partitions only. Each row is one reportable prescriber x brand x year.
create table rx as
select "Prescriber NPI" as npi, year as yr, Specialty as spec, "Brand Name" as brand,
       "Total Claims" as claims, "Total 30-Day Fills" as fills
from read_parquet('raw/*.parquet')
where "Brand Name" in ('Jardiance','Farxiga');

create table panel as
select npi, yr, min(spec) as spec,
    max(fills) filter(brand='Jardiance') as j,
    max(fills) filter(brand='Farxiga') as f,
    max(claims) filter(brand='Jardiance') as cj,
    max(claims) filter(brand='Farxiga') as cf
from rx group by npi,yr;

copy (select * from panel order by npi,yr) to 'raw/cohort.csv' (header);
