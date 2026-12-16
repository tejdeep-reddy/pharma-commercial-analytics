"""Download CMS in resumable byte ranges. Reassemble before CSV parsing."""
from pathlib import Path
import subprocess, concurrent.futures, hashlib
url='https://download.cms.gov/openpayments/PGYR2022_P06302026_06032026/OP_DTL_GNRL_PGYR2022_P06302026_06032026.csv'
size=7439205273
block=32000000
def fetch(i):
    p=Path(f'raw/payment{i:04d}')
    a=i*block
    b=min(size,a+block)-1
    if not p.exists() or p.stat().st_size!=b-a+1:
        subprocess.run(['curl','-fsSL','--retry','4','--max-time','140','-r',f'{a}-{b}',url,'-o',str(p)],check=True)
    assert p.stat().st_size==b-a+1
    return p
if __name__=='__main__':
    Path("raw").mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        paths=list(pool.map(fetch,range((size+block-1)//block)))
    with open('raw/pay.csv','wb') as f:
        for p in paths:
            f.write(p.read_bytes())
    print(hashlib.file_digest(open('raw/pay.csv','rb'),'sha256').hexdigest())
