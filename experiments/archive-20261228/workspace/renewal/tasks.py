from scan import *
chains=js('chains');tags=js('scan')
for key in inputs:
 L=int(key[:2]);m={'S':2,'J':3,'C':1}[key[-1]]
 checks=set();strong=[]
 for r in chains:
    if r['branch']!=key:continue
    checks.update([r['X']['id'],r['Y']['id']])
    if r['strong']:strong.append((r['X']['id'],r['Y']['id'],r['Z']['id']))
 for r in tags[key]['cases']:checks.update([r['X'],r['Y']])
 if not checks:continue
 print(key,L,m,len(checks),len(strong));print(*sorted(checks))
 for t in strong:print(*t)
