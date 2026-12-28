from summary import *
a=table('cal');assert len(a)==144*36
S=Study(144);D={}
for k in sorted({(r['model'],r['mode'],r['kind']) for r in a}):
    D[k]=S.vector([r for r in a if (r['model'],r['mode'],r['kind'])==k],'-'.join(k),'net d24 d48 deploy negative fail size'.split())
for m in 'YR':
    for kind in ['full','A','C','B','last']+(['sameA','sameC','sameB'] if m=='Y' else []):
        for x,y in [('scale','plain'),('shape','plain'),('scale','shape')]:
            for col in ['net','d24','d48']:
                k=kind.replace('same','') if y=='plain' else kind
                S.compare('_'.join([m,kind,x+'-'+y]),D[m,x,kind][col],D[m,y,k][col],col)
for mode in ['plain','scale','shape']:
    for kind in ['full','A','C','B','last']:
        S.compare('Y-R_'+mode+'_'+kind,D['Y',mode,kind]['net'],D['R',mode,kind]['net'],'net')
S.save()
