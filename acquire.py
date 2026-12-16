from pathlib import Path
import hashlib,subprocess
Path('raw').mkdir(exist_ok=True)
base='https://huggingface.co/datasets/mbateya/medicare_part_d_prescribers/resolve/d1c9087ba195ca564be4862dd71961920c5d9295'
def download(url,p):
    if not Path(p).exists():
        subprocess.run(['curl','-fLsS','--retry','3',url,'-o',p+'.tmp'],check=True)
        Path(p+'.tmp').rename(p)
for row in Path('docs/partd.sha256').read_text().splitlines():
    digest,p=row.split()
    download(f'{base}/prescribers/year={Path(p).stem}/State=FL/data_0.parquet',p)
    assert hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()==digest
download('https://download.cms.gov/nppes/NPPES_Data_Dissemination_December_2026_V2.zip','raw/nppes.zip')
