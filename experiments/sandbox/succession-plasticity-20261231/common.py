"""No network, no downloaded code. Read the pinned sibling Yuan sources."""
import csv, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
def check_sources():
    assert __debug__, "do not run with -O"
    for name, sha in json.loads((HERE/'sources.json').read_text()).items():
        data=(BASE/name).read_bytes()
        assert hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==sha,name

def dep(name):
    return str(BASE/(name+'-20261227'))

def dump(f,x):
    f.write((json.dumps(x,separators=(',',':'))+'\n').encode())

def save(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')

def archive(p):
    return gzip.GzipFile(filename=str(p),mode='xb',compresslevel=2,mtime=0)

class Table:
    def __init__(self,f):
        self.f=f
        self.w=None
    def put(self,d):
        if self.w is None:
            self.w=csv.DictWriter(self.f,fieldnames=list(d))
            self.w.writeheader()
        self.w.writerow(d)
