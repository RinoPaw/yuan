from contact_stats import read,save
import collections,math
selected=[];full=[];checks=[]
actions={0:'move',1:'turn',4:'boundary',-1:'same'}
agents={0:'other',1:'I',2:'T',-1:'none'}
cts=collections.Counter()
for bath in [1,3]:
    evidence=collections.defaultdict(list)
    for seed in range(12642001,12642065):
        label=f'{seed}_{bath}';starts={int(s['frame']):s for s in read('j_starts_'+label)}
        trial=iter(read('j_phase_'+label))
        n=0
        for r in read('k_replay_'+label):
            p=next(trial);next(trial);next(trial);q=next(trial)
            assert (p['mode'],q['mode'])==('0','3') and r['z']==p['z']==q['z']
            assert r['hit00']==p['recover'] and r['hit11']==q['recover'] and r['h00']==p['onset'] and r['h11']==q['onset']
            x,y,ch,ac,who,rx=map(int,(r[k] for k in ['hit00','hit11','change','action','who','rx']))
            if ch:
                assert 0<rx<ch<=min(x or 2048,y or 2048)
                assert int(r['accept11'])==(float(r['q11'])>float(r['u']))
                assert int(r['accept11'])!=(float(r['q00'])>float(r['u']))
            else:assert x==y
            act=actions[ac];role=agents[who];kind='help' if y and not x else 'harm' if x and not y else 'same'
            direct=bool(kind!='same' and ch==(x or y))
            for bucket in ['all',kind]:
                cts[bath,bucket,act,role,'n']+=1
                cts[bath,bucket,act,role,'direct']+=direct
                cts[bath,bucket,act,role,'preReaction']+=bool(rx)
                cts[bath,bucket,act,role,'accept11']+=r['accept11']=='1'
                cts[bath,bucket,act,role,'bothHit']+=bool(x and y)
                cts[bath,bucket,act,role,'diffTime']+=bool(x and y and x!=y)
            if kind!='same':
                snap=starts[int(r['frame'])]
                e=dict(result=kind,direct=int(direct),**r,**{k:snap[k] for k in ['i','t','c','f','state','ids']})
                evidence[kind].append(e);full.append(e)
            n+=1
        assert n==len(starts)*32 and next(trial,None)==None
        checks.append(dict(bath=bath,seed=seed,pairs=n))
    for cat in ['help','harm']:
        a=evidence[cat]
        assert len(a)=={(1,'help'):370,(1,'harm'):253,(3,'help'):337,(3,'harm'):235}[bath,cat]
        chosen=next((v for v in a if v['direct']),a[0]);selected.append(chosen)
        print(bath,cat,len(a),sum(r['direct'] for r in a),collections.Counter((r['action'],r['who']) for r in a))
        if bath==1: print({k:v for k,v in chosen.items() if k not in ['ids','state','post00','post11']})
rows=[]
for bath,key,ac,who in sorted({k[:4] for k in cts}):
    rows.append(dict(bath=bath,kind=key,action=ac,agent=who,**{k:cts[bath,key,ac,who,k] for k in 'n direct preReaction accept11 bothHit diffTime'.split()}))
assert sum(r['pairs'] for r in checks)==254528
for a in [1,3]:
    print(a,'all',[(k,sum(v[k] for v in rows if v['kind']=='all' and v['bath']==a)) for k in ['n','preReaction','bothHit','diffTime']])
save('k_table',rows);save('k_selected',selected);save('k_cases',full);save('k_crosscheck',checks)

