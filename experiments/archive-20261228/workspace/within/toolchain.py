"""Exploratory test: did the very same actor make the earlier partner as well?"""
import json,sys,struct,hashlib
from pathlib import Path
assert __debug__
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'yuan-foundations/c0-context-20261210-v1'
inputs=json.loads(Path(__file__).with_name('inputs.json').read_text())
hits=json.loads(Path(__file__).with_name('reverse.json').read_text())
def check(k):
    b=(root/'runs'/k/'lineage.bin').read_bytes()
    assert hashlib.sha256(b).hexdigest()==inputs[k]['lineage.bin']
    T=1024*int(k[:2])**2
    parents={};exit_at={};out=[]
    for n,(tm,ev,i,x,a,p,y,r) in enumerate(struct.iter_unpack('<8Q',b),1):
        if ev==2:exit_at[i]=tm
        else:parents[i]=(a,p,n,tm,r)
    for a,h,z,t in hits[k][1]:
        src,p,_,tau,rg=parents[h]
        assert a==src and parents[z][0]==a and parents[z][3]==t
        if not p or parents[p][0]!=a:continue
        _,initial,pl,pt,pr=parents[p]
        assert pt<tau<t and exit_at.get(p,2*T)>tau
        out.append([a,p,h,z,pt,pl,pt>=T,exit_at.get(p,2*T)>t,pr%4!=rg%4,initial])
    return out
print(json.dumps({k:check(k) for k in inputs},separators=(',',':')))
