import csv,json,subprocess
from pathlib import Path
jobs=[]
for r in json.load(open('chains.json')):
 if not r['strong']:continue
 k=r['branch'];L=int(k[:2])
 args=[k,L,dict(S=2,J=3,C=1)[k[-1]],r['site'],r['A']]+[r[q]['id'] for q in 'XYZ']+[r[q]['born'] for q in 'XYZ']+[r['exit'] or 2048*L*L,r['arule']]
 jobs.append(' '.join(map(str,args)))
out=subprocess.run(['./fixed'],input='\n'.join(jobs)+'\n',text=True,check=True,stdout=subprocess.PIPE).stdout
Path('fixed.csv').write_bytes(out.encode())
