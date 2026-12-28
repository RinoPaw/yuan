from summary import *
a=table('sample')
assert len(a)==72*20
S=Study(72);D={}
cols='distance d20 d40 alive steps utility Cslot Dslot Crecall Drecall Dstore Cstore total candidates cpu_ms'.split()
for scene in ['return','flip','stay','new']:
    def diff(model,c,arm='keep',ref='clear'):
        return D[model,scene,arm][c]-D[model,scene,ref][c]
    for model in 'YP':
        for arm in (['keep','clear','neutral'] if model=='Y' else ['keep','clear']):
            key=(model,scene,arm)
            D[key]=S.vector([r for r in a if (r['model'],r['scene'],r['arm'])==key],'-'.join(key),cols)
        for c in ['distance','d20','d40','utility','alive']:
            S.compare(model+'_'+scene,D[model,scene,'keep'][c],D[model,scene,'clear'][c],c)
        if model=='Y':
            for m,n in [('keep','neutral'),('neutral','clear')]:
                S.compare('Y_'+scene+'_'+m+'-'+n,D['Y',scene,m]['distance'],D['Y',scene,n]['distance'],'distance')
    for c in ['total','distance','utility','alive']+(['candidates','cpu_ms'] if scene=='return' else []):
        S.compare('Y-P_'+scene,D['Y',scene,'keep'][c],D['P',scene,'keep'][c],c)
    S.compare('Y-P_gain_'+scene,diff('Y','distance'),diff('P','distance'),'distance')
for model in 'YP':
    for name in ['flip','new','stay']:
        S.compare(model+'_return-'+name,D[model,'return','keep']['distance']-D[model,'return','clear']['distance'],D[model,name,'keep']['distance']-D[model,name,'clear']['distance'],'distance')
S.save()
