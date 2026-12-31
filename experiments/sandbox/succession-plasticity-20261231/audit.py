"""Retrospective event audit; no imports from either simulator. Run with A or B, path, new JSON."""
import csv,json,sys,gzip,itertools,math,statistics
from collections import Counter,defaultdict,deque
from pathlib import Path
assert __debug__
def read(f):return json.loads(next(f))
def verify_a(root):
    slots=['R1','R0','R2','R3']+['W'+str(i) for i in range(8)]+['M']
    outcomes=defaultdict(Counter)
    windows={'early':(17,48),'short':(17,40),'late':(131,146)}
    examples={}
    counts=Counter()
    with (root/'cases.csv').open() as fs,gzip.open(root/'events.jsonl.gz','rt') as f:
        tab=csv.DictReader(fs)
        for i in range(410000,410256):
            tag,d,events,cuts,plan=read(f)
            assert tag=='world' and d['id']==i
            first=[3 if d['uv']=='12' else 4]+list(range(5,17))
            for seq in ['010','101']:
                refname,order,ref,settle,oldtests=read(f)
                assert (refname,order)==('ref',seq)
                for w in ('short','early','late'):
                    lo,hi=windows[w]
                    for mode in ['full','material','energy','both','replace']+(['sham','block'] if w=='late' else []):
                        r=next(tab)
                        assert (int(r['world']),r['order'],r['window'],r['arm'])==(i,seq,w,mode)
                        if mode=='full':
                            if w!='late':continue
                            log,last,passed=ref,settle,oldtests
                        else:
                            qq,ww,mm,log,last,passed=read(f)
                            assert (qq,ww,mm)==(seq,w,mode)
                        assert len(log)==409 and len(passed)==9
                        history={s:deque([(t+48,str(t)+s,str(t))]) for s,t in zip(slots,first)}
                        tokens=deque()
                        wallet=26*64
                        active=turns=prod=calls=changed=0
                        tests=[]
                        for t,(p,money,slot,cost,obs,z) in enumerate(log,17):
                            step,a,hit,paid,unused,stock,reader,writer,value,item,gone,sync=p
                            assert t==step
                            if t==lo:assert len(tokens)==int(r['stock']) and wallet==int(r['wallet'])
                            if t<=130:
                                j=t-17
                                g,bad,dry,luck,_,_=events[j]
                                want=int(a is not None and (a in (g,bad) or luck) and not (dry and seq[sum(j>=x for x in cuts)]=='1'))
                                assert hit==want
                                assert cost==obs[0]+obs[11]+z[6]+8*(obs[4]+obs[12]+z[7]+obs[8])+64*(obs[13]+z[1])+z[0]+z[2]
                            else:
                                if str(t) in plan:goal=plan[str(t)];begin=t
                                assert hit==int(a==goal['EF'[(t-1)%2]])
                                if t-begin==(15 if begin==131 else 17):
                                    tests.append(int(log[t-18][0][2] and hit))
                                if t==149:assert len(tests)==1
                                assert cost==0
                                row=history['R2']
                                assert reader==(row[0][1] if row else None)
                                if a is not None and paid and history['W'+str(a)]:
                                    active_w=history['W'+str(a)][0]
                                    assert writer==active_w[1]
                                    eligible=131<=int(active_w[2].removeprefix('sub'))<=146 and t>180
                                    stop=eligible and mode=='block'
                                    if eligible and mode in ('sham','block'):
                                        calls+=1;changed+=int(not hit)
                                    assert value==(a if hit or stop else (a+1)%8)
                                    if value!=a and t>=163:active+=1
                                else: assert writer is None
                            hit_in=hit and lo<=t<=hi
                            if hit and not(hit_in and mode in ('material','both')):
                                tokens.append(('sub' if hit_in and mode=='replace' else '')+str(t))
                            if hit and not(hit_in and mode in ('energy','both')):wallet+=192
                            prepay=wallet-(z[0]+z[1]*64+z[2]+z[6]+8*z[7] if z else 0)
                            assert paid==int(prepay>=64)
                            wallet-=cost+64*(paid+bool(item)+bool(sync))
                            assert wallet==money and wallet//64==unused
                            candidate=next((s for s in slots if len(history[s])==1 and history[s][0][0]-t<16),'') if history['M'] else ''
                            assert slot==candidate
                            assert bool(item)==bool(slot and tokens and money+64*(bool(item)+bool(sync))>=64)
                            if item:
                                assert item[:5]==[slot,str(t)+slot,history[slot][0][1],history['M'][0][1],tokens.popleft()]
                                if t<=130 and slot=='M':turns+=1
                                if 131<=t<=146 and slot!='M' and item[3] not in ('0M','16M'):prod=1
                                history[slot].append((t+48,item[1],item[4]))
                            assert len(tokens)==stock
                            retired=[q.popleft()[1] for q in history.values() if q and q[0][0]==t]
                            assert sorted(retired)==sorted(gone)
                            if t==130:
                                ready=int(bool(history['M']) and turns>=2)
                                wallet-=last[0]+last[1]*64+last[2]+last[6]+8*last[7]
                            if t==146:
                                intact=all(history[s] for s in slots)
                                nW=sum(bool(history[s]) for s in slots if s.startswith('W'))
                        assert len(tests)==9 and tests==passed
                        assert (ready,prod,ready*prod*int(all(tests)),int(calls),int(changed))==tuple(int(r[x]) for x in ['ready','prod','end','called','edited'])
                        k='ref' if mode=='full' else w+'_'+mode
                        o=outcomes[k]
                        o.update(n=1,joint=ready*prod*int(all(tests)),all_tasks=int(all(tests)),new8=int(all(tests[1:])),
                                 late7=int(all(tests[2:])),last_test=tests[-1],actually_changed=int(active>0),
                                 all_slots_146=int(intact),all_writers_146=int(nW==8),
                                 tasks_no_prod=int(all(tests) and not prod),no_prod_but_intact=int(not prod and intact))
                        if mode=='material':
                            counts['matched_prefix_predictions']+=1
                            cumulative=0;pred=observed=0
                            for x,y in zip(ref,log):
                                p=x[0];u=p[0]
                                if lo<=u<=hi:cumulative+=p[2]
                                if not pred and p[5]<cumulative:pred=u
                                if not observed and bool(p[9])!=bool(y[0][9]): observed=u
                            assert pred==observed==int(r['pred'])
                            if pred and w=='short' and int(r['end']) and all(oldtests) and k not in examples:
                                examples[k]=[i,seq,pred,ref[pred-17][0][9][:2],int(r['writer']),int(r['action'])]
                        counts['events']+=len(log)
            counts['worlds']+=1
        assert not f.readline() and next(tab,None) is None
    return dict(checks=counts,groups=outcomes,examples=examples)

def verify_b(root):
    results=defaultdict(Counter); stats=defaultdict(list)
    with gzip.open(root/'events.jsonl.gz','rt') as f,(root/'bodies.csv').open() as fs,(root/'predictions.csv').open() as fp:
        tab=csv.DictReader(fs);pred=csv.DictReader(fp)
        for fam in ('ring','tail'):
            for seed in range(420000,420128):
                tag,family,i,labels,goals,tasks,masks=read(f)
                assert (tag,family,i)==('world',fam,seed)
                assert len(set(tuple(t) for t in tasks))==56
                topology=(1,2,3,4,5,6,7,0) if fam=='ring' else (1,2,3,6,7,2,4,5)
                for loss in ['3','4','5','6','7','full']:
                    kind,k,rows,edges,p,blind,local,y,trials=read(f)
                    r=next(tab);pr=next(pred)
                    assert all(r[a]==pr[a] for a in pr)
                    assert k==loss==r['skip'] and r['family']==fam and int(r['seed'])==seed
                    graph={labels[u]:labels[v] for u,v in enumerate(topology) if str(u)!=loss}
                    assert {int(a):b for a,b in edges.items()}==graph
                    assert all(e[3] for e in rows[113:121]+rows[130:])
                    assert len(y)==len(trials)==56 and sum(y)==int(r['hits'])
                    assert abs(statistics.mean(p)-float(r['graph']))<1e-12
                    reach=0
                    for j,(c,a,v) in enumerate(tasks):
                        # Compute absorbing distribution recursively, without path lengths.
                        state=a;probs={a:1.}
                        for t,row in enumerate(trials[j]):
                            assert row[:3]==[state,int(state==v),1]
                            if state!=v and not masks[j][t]:state=graph.get(state,state)
                            if t<7:
                                new=defaultdict(float)
                                for x,u in probs.items():
                                    new[x]+=.2*u
                                    new[x if x==v else graph.get(x,x)]+=.8*u
                                probs=new
                        assert y[j]==trials[j][-1][1]
                        oracle=probs.get(v,0.)
                        assert abs(p[j]-oracle)<1e-11
                        reach+=int(oracle>0)
                    results[fam].update(bodies=1,trials=56,steps=448)
                    if k!='full':
                        stats[fam].append(abs(reach/56-sum(y)/56))
        assert not f.readline() and next(tab,None) is None and next(pred,None) is None
    return dict(checks=results,posthoc_reachability_mae={k:statistics.mean(v) for k,v in stats.items()})
if __name__=='__main__':
    a,b,c=sys.argv[1:]
    result={'A':verify_a,'B':verify_b}[a](Path(b))
    with Path(c).open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
