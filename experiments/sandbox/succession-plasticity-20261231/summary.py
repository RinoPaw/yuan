"""Paired estimates, standard errors and failure counts from saved case tables."""
from common import *
from collections import defaultdict,Counter
from statistics import mean,stdev
from math import sqrt

def estimate(groups):
    v=[mean(z) for z in groups.values()]
    return [round(mean(v),7),round(stdev(v)/sqrt(len(v)),7)]

def a_table(root):
    rows=list(csv.DictReader((root/'cases.csv').open()))
    R={(int(r['world']),r['order'],r['window'],r['arm']):r for r in rows}
    assert len(R)==len(rows)==256*2*17
    out={}
    for w in ('short','early','late'):
        out[w]={}
        for arm in ('full','material','energy','both','replace')+(('block','sham') if w=='late' else ()):
            counts=Counter(); by=defaultdict(list); byorder=Counter(); gaps=[]
            for i in range(410000,410256):
                for q in ('010','101'):
                    z=R[i,q,w,arm];ref=R[i,q,w,'full']
                    expected=int(ref['end']);got=int(z['end'])
                    by[i].append(expected-got)
                    byorder[q]+=got
                    counts.update(dict(end=got,loss=int(expected>got),gain=int(got>expected),
                        build_keep=int(int(z['build'])!=0 and expected and got),
                        changed_loss=int(int(z['build'])!=0 and expected and not got)))
                    for key in 'joint ready prod last_test build action unpaid different writer called edited'.split():
                        counts[key]+=int(int(z[key])!=0)
                    if arm=='material':
                        assert z['build']==z['pred']
                        gaps.append(int(z['margin']))
            diff,se=estimate(by)
            out[w][arm]=dict(counts,n=512,order=dict(byorder),loss_se=[diff,se],
                       **({'pass_gate':diff>=.05 and diff>2.5*se} if w=='early' and arm=='material' else {}),
                       **({'min_margin':min(gaps),'max_margin':max(gaps)} if gaps else {}))
    return out

def b_table(root):
    rows=list(csv.DictReader((root/'bodies.csv').open()))
    R={(int(r['seed']),r['family'],r['skip']):r for r in rows}
    assert len(R)==len(rows)==128*2*6
    out={}
    for family in ('ring','tail'):
        d=defaultdict(lambda:defaultdict(list))
        separate=defaultdict(list)
        matched=old=0
        for i in range(420000,420128):
            comparison=set()
            for k in ('3','4','5','6','7','full'):
                r=R[i,family,k]
                y=int(r['hits'])/56
                separate[k].append(y)
                old+=int(r['old'])
                if k=='full':continue
                comparison.add(tuple(r[f] for f in 'stock energy prev_hits builds writers old'.split()))
                for f in 'graph count onehop'.split():
                    d[f][i].append(abs(float(r[f])-y))
                for f in 'brier base_brier local_brier'.split():
                    d[f][i].append(float(r[f]))
                for f in 'count onehop'.split():
                    d['gain_'+f][i].append(d[f][i][-1]-d['graph'][i][-1])
            matched+=len(comparison)==1
        metrics={k:estimate(v) for k,v in d.items()}
        delta,se=metrics['gain_onehop']
        out[family]=dict(metrics=metrics,pass_gate=delta>=.05 and delta>2.5*se,
            old=old,bodies=768,matched=matched,n=128,
            by_slot={k:round(mean(v),7) for k,v in separate.items()},
            ok=sum(round(56*y) for k,v in separate.items() if k!='full' for y in v),
            n_probes=128*5*56)
    return out

if __name__=='__main__':
    section,src,dest=sys.argv[1:]
    with Path(dest).open('x') as f:
        json.dump({'A':a_table,'B':b_table}[section](Path(src)),f,indent=2,sort_keys=True)
        f.write('\n')
