from summary import *
a=table("crystal");assert len(a)==192*39
S=Study(192);D={}
for typ in ['game','stage','fork']:
    keys=sorted({r['name']+'_'+r['scene']+'_'+r['arm'] for r in a if r['kind']==typ})
    for key in keys:
        D[key]=S.vector([r for r in a if r['name']+'_'+r['scene']+'_'+r['arm']==key],key,'net n12 n24 n48 fail terms recalls oldrecalls xz tanhx'.split())
for m,n in [('Yuan','RichMem'),('Yuan','Grow'),('Yuan','LinMem'),('Yuan','Rich'),('Yuan','Lin'),('RichMem','Rich'),('Grow','Rich'),('LinMem','Lin')]:
    for stage in ['ABAC','1','2','3','4']:
        k=stage+'_full'
        S.compare(m+'-'+n+'_'+stage,D[m+'_'+k]['net'],D[n+'_'+k]['net'],'net')
for scene in 'ABC':
    for m,n in [('keep','clear'),('refit','clear'),('keep','refit')]:
        for c in ['net','n12','n24','n48','fail']:
            S.compare(scene+'_'+m+'-'+n,D['Yuan_'+scene+'_'+m][c],D['Yuan_'+scene+'_'+n][c],c)
S.compare('A-C',D['Yuan_A_keep']['net']-D['Yuan_A_clear']['net'],D['Yuan_C_keep']['net']-D['Yuan_C_clear']['net'],'net')
S.save()
