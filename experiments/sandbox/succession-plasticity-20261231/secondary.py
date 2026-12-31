"""Analysis of the two locked follow-ups. Run on completed output directories."""
import csv,gzip,json,math,statistics,sys
from pathlib import Path
from collections import defaultdict,Counter
from statistics import mean,stdev
def pair(rows,fun):
    by=defaultdict(list)
    for r in rows:by[r['world']].append(fun(r))
    d=list(map(mean,by.values()))
    return [round(mean(d),7),round(stdev(d)/math.sqrt(len(d)),7)]

def calendar(root):
    out={}
    rows=list(csv.DictReader((root/'calendar.csv').open()))
    table={(int(r['world']),r['order'],r['mode']):r for r in rows}
    assert len(rows)==len(table)==512
    for mode in ('full','material'):
        group=[{k:int(v) for k,v in r.items() if k not in ('mode','order')} for r in rows if r['mode']==mode]
        assert len(group)==256
        totals={k:sum(r[k] for r in group) for k in group[0] if k!='world'}
        for metric in ('block_old','block_shift'):
            totals[metric+'_lost']=sum(r['Y']>r[metric] for r in group)
            totals[metric+'_gained']=sum(r['Y']<r[metric] for r in group)
        totals['rescored']=sum(r['shift']>r['old'] for r in group)
        totals['removed']=sum(r['shift']<r['old'] for r in group)
        totals['miss_and_actual']=sum(r['actual'] and not r['old'] for r in group)
        totals['miss_actual_loss']=sum(r['actual'] and not r['old'] and not r['block_shift'] for r in group)
        a,b=pair(group,lambda r:r['block_old']-r['block_shift'])
        x,y=pair(group,lambda r:r['shift']-r['old'])
        out[mode]=dict(n=256,counts=totals,extra_loss=[a,b],gain=[x,y])
        if mode=='material':out[mode]['gate']=(a>=.1 and a>2.5*b and x>=.1)
    # Rebuild the unblocked and both delayed outcomes from actions and identify first changed writes.
    checks=Counter()
    with gzip.open(root/'events.jsonl.gz','rt') as stream:
        def take():return json.loads(next(stream))
        for i in range(430000,430128):
            tag,d,*_=take()
            assert tag=='unit' and i==d['id']
            for q in ('010','101'):
                for mode in ('full','material'):
                    r=table[i,q,mode]
                    seq,m,k,trace,last,marks,touches=take()
                    assert (seq,m,k)==(q,mode,'monitor')
                    for gate in ('monitor','old','shift'):
                        if gate!='monitor':
                            seq,m,k,after,marks,touches=take()
                            assert (seq,m,k)==(q,mode,gate)
                            log=trace[:164]+after
                        else:log=trace
                        bits=[int(log[u-17][0][2] and log[u-16][0][2]) for u in [145,179]+[197+35*j for j in range(7)]]
                        assert bits==marks and int(all(bits))==int(r['Y' if gate=='monitor' else 'block_'+gate])
                        for t,writer,birth,a,v in touches:
                            p=log[t-17][0]
                            blocked=gate=='old' and 131<=birth<=146 or gate=='shift' and 148<=birth<=163
                            assert p[1]==a and p[7]==writer and p[8]==(a if blocked else v)
                            assert log[birth-17][0][9][1]==writer
                            checks['writes']+=1
                        checks['histories']+=1
        assert not stream.readline()
    out['audit']=dict(checks)
    return out

def burst(root):
    rows=list(csv.DictReader((root/'burst.csv').open()))
    assert len(set((r['family'],r['world'],r['skip'],r['n']) for r in rows))==len(rows)==1920
    out={}
    for fam in ['ring','tail']:
        for n in ['5','8']:
            group=[r for r in rows if r['family']==fam and r['n']==n]
            assert len(group)==480 and len(set(r['world'] for r in group))==96
            gain,se=pair(group,lambda r:float(r['iid_mae'])-float(r['burst_mae']))
            summary={k:round(mean(float(r[k]) for r in group),7) for k in group[0] if '_' in k}
            out[fam+n]=dict(stats=summary,better_by=[gain,se],n=480,hits=sum(int(r['hits']) for r in group))
            if n=='8':out[fam+n]['gate']=gain>=.01 and gain>2.5*se
    # Enumerate all 2^7 paths as a check on the transition model.
    import itertools
    prob={}
    for h in (4,7):
        law=Counter()
        for mask in itertools.product((0,1),repeat=h):
            p=.2 if mask[0] else .8
            for a,b in zip(mask,mask[1:]):
                drop=.8 if a else .05
                p*=drop if b else 1-drop
            law[mask.count(0)]+=p
        prob[h]=[sum(v for k,v in law.items() if k>=d) for d in range(9)]
    body=events=0
    with gzip.open(root/'events.jsonl.gz','rt') as f:
        for line in f:
            tag,*x=json.loads(line)
            if tag=='world':
                fam,i,labels,targets,tasks,masks=x
                topo=(1,2,3,4,5,6,7,0) if fam=='ring' else (1,2,3,6,7,2,4,5)
                continue
            skip,rows0,plans,traces=x
            edges={labels[u]:labels[v] for u,v in enumerate(topo) if u!=skip}
            for j,((cue,s,v),z,t) in enumerate(zip(tasks,masks,traces)):
                p=s;d=0
                while p!=v and d<8:
                    p=edges.get(p,p);d+=1
                for h in (4,7):
                    assert abs(plans[str(h+1)]['burst'][j]-prob[h][d])<1e-11
                for lost,step in zip(z,t):
                    assert step[0]==s and step[1]==int(s==v)
                    if s!=v and not lost:s=edges.get(s,s)
                    events+=1
            for ix,h in enumerate((5,8)):
                r=rows[2*body+ix]
                assert (r['family'],int(r['world']),int(r['skip']),int(r['n']))==(fam,i,skip,h)
                observed=[t[h-1][1] for t in traces]
                assert sum(observed)==int(r['hits'])
                for key,u in plans[str(h)].items():
                    assert abs(abs(mean(observed)-mean(u))-float(r[key+'_mae']))<1e-11
            body+=1
    assert body==960 and events==430080
    out['audit']=dict(bodies=body,steps=events)
    return out

a,root,dest=sys.argv[1:]
data={'C':calendar,'D':burst}[a](Path(root))
with Path(dest).open('x') as f:json.dump(data,f,sort_keys=True,indent=2);f.write('\n')
