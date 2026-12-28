"""Follow-up after primary 59574db. Freeze before running. Python stdlib.
Question: is protecting difficult items still helpful when both simple
and complex strategies have free recording? Is the event-gated retrieval
effect visible on fresh streams? Keep all previous negative results.
Fresh paired development set only. Same switch generator, new independent
IDs 200000..200383, independently balanced starting order. Both settings
use the locked reference lookup, update and upkeep prices. Only the
per-copy fee for storing a tag can be waived. Exogenous diagnostic,
not an autonomous achievement. Compare:
- miss vs hold at normal prices;
- hard vs hold at normal prices and zero store fee (same lookup rule);
- hard vs easy and hard vs miss at zero store fee;
- reserve vs miss with normal fees.
Gate for evidence: paired difference over two SE. If the disadvantage
persists at zero store cost, slot writes alone cannot explain it. If no
clear difference from the inverse rule, do not call the search streak an
indicator of value. No adaptive retuning or independent verification.
Use the same joint endpoint and no exclusions. No formal seeds. Usage:
python3 -B price_check.py ENGINE_DIR NEW_OUTPUT_DIR SWITCH_DIR
"""
import selectivity as trial
import sys,random,gzip,json,csv,itertools
from pathlib import Path
from collections import Counter
N=384
modes=('miss','hold','reserve','hard','easy','miss_0','hold_0','hard_0','easy_0')
pairs=(('miss','hold'),('hard','hold'),('hard_0','hold_0'),('hard_0','easy_0'),
       ('hard_0','miss_0'),('reserve','miss'),('hard','easy'),('hard','miss'))
orig=trial.Priced.store
def free_storage(self,cue):
    # The pre-existing gift flag affects only the fee at this call site.
    # Restore the actual policy before the next decision.
    actual=self.arm
    try:
        self.arm='gift'
        return orig(self,cue)
    finally:
        self.arm=actual
def main(out):
    out.mkdir()
    starts=[0,1]*(N//2)
    random.Random('fee-followup-v1-balancing').shuffle(starts)
    results={}
    with gzip.open(out/'events.jsonl.gz','wt',compresslevel=2) as f,(out/'cases.csv').open('w',newline='') as g:
        def save(x): f.write(json.dumps(x,separators=(',',':'))+'\n')
        w=csv.writer(g)
        w.writerow(['unit','place','mode']+trial.KEYS)
        for i in range(N):
            d=trial.prev.draw(200000+i,starts[i])
            b=trial.engine.fork(d['uv'])
            pre=trial.engine.span(b,'abundant',dict(zip('UV',map(int,d['uv']))),1,16)
            save(['unit',d,pre])
            for place in trial.PLACES:
                tape=list(trial.prev.world(d,place,2))
                save(['world',place,tape])
                controls={}
                for m in modes:
                    mode=m.split('_')[0]
                    zero=m.endswith('_0')
                    trial.Priced.store=free_storage if zero else orig
                    s,trace,tail=trial.simulate(b,d,tape,mode,1)
                    trial.Priced.store=orig
                    if zero:
                        assert s['log_fee']==0 and not s['refused']
                        # Paired actions/logical tags match until the first write is charged.
                        before=controls[mode]
                        for x,y in zip(trace,before):
                            assert x[0]==y[0] and x[1]==y[1] and x[2]==y[2]
                            if y[3] or y[5]: break
                        if mode=='hard' and i<8:
                            r=trial.simulate(b,d,tape,'gift',1)
                            assert (s,trace,tail)==r
                    else:
                        assert s['log_fee']==64*s['writes']
                        controls[mode]=trace
                    assert s['total']==s['log_fee']+8*(s['reads']+s['updates'])+s['upkeep']
                    w.writerow([i,place,m]+[s[k] for k in trial.KEYS])
                    save(['arm',m,trace,tail])
                    results[place,m,i]=s
            if (i+1)%96==0: print('done',i+1,flush=True)
    summary={}
    for place in trial.PLACES:
        data={m:[results[place,m,i] for i in range(N)] for m in modes}
        summary[place]=dict(totals={m:{k:sum(s[k] for s in data[m]) for k in trial.KEYS} for m in modes},
            paired={a+' vs '+b:trial.prev.delta([u['joint']-v['joint'] for u,v in zip(data[a],data[b])]) for a,b in pairs})
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('complete',len(results))
if __name__=='__main__': main(Path(sys.argv[2]))
