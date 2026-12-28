"""Retrospective enumeration; no dynamics or simulator."""
import argparse, csv, json, platform, sys
from pathlib import Path
from collections import defaultdict, Counter
from check_inputs import np, role, validate, frozen, sha

class Book:
    def __init__(self,D,T,H):
        self.T,self.H=T,H
        self.bt={};self.dt={};self.ac={};self.pa={};self.mat={};self.mt={}
        self.F={};self.R={};self.g={};self.loc={};self.row={};self.dr={};self.fr={};self.ar={}
        self.parents={'G':self.ac,'M':self.mat}
        self.children={p:defaultdict(list) for p in 'GM'}
        self.post=[]
        h,ev,flux=D['lineage.bin'],D['events.bin'],D['flux.bin']
        for idx,(t,k,c,site,a,p,g,r) in enumerate(h.tolist(),1):
            if k==2:
                self.dt[c]=t;self.dr[c]=idx;continue
            self.bt[c]=t;self.dt[c]=H;self.F[c]=int(role(r));self.R[c]=r;self.g[c]=g
            self.loc[c]=site;self.row[c]=idx
            if k==1:
                self.ac[c]=a;self.pa[c]=p
                if t>=T:self.post.append(c)
        self.new=set(self.F.values())-{self.F[i] for i in self.F if self.bt[i]<T}
        self.acts=defaultdict(list)
        for j in np.where(ev[:,1]==0)[0]:
            t=int(ev[j,0]);self.ar[t]=int(j)+1
            self.acts[(int(ev[j,5]),int(ev[j,4]))].append(t)
        for j,row in enumerate(flux.tolist(),1):
            c=row[6];self.mat[c]=row[2];self.mt[c]=row[1];self.fr[c]=j
        for c in self.post:
            for typ in 'GM':
                if self.work(typ,c)>=T:self.children[typ][self.parents[typ][c]].append(c)
    def work(self,p,c):return self.bt[c] if p=='G' else self.mt[c]
    def token(self,p,c):return self.g[c] if p=='G' else self.g[c]//4

def stage(h,seq):
    a,b,c,d=seq
    if not (h.mt[b]>=h.T and h.mt[c]>=h.T and h.mt[d]>h.dt[a]):return 0
    if any(a in (h.ac[z],h.pa[z],h.mat[z]) for z in (c,d)):return 1
    if any(h.R[z]==h.R[h.ac[z]] or (h.pa[z] and h.R[z]==h.R[h.pa[z]]) for z in (b,c,d)):return 2
    if h.R[a]!=h.R[c] or h.R[b]!=h.R[d]:return 3
    if h.g[a]!=h.g[c] or h.g[b]!=h.g[d]:return 4
    return 5

def reverse(h,path):
    # Independently anchor on the last birth and look up the three sources.
    edge,mid,_=path
    out=set()
    for d in h.post:
        c=h.parents[edge][d]
        if c not in h.ac or h.bt[c]<h.T:continue
        b=h.parents[mid][c]
        if b not in h.ac or h.bt[b]<h.T:continue
        a=h.parents[edge][b]
        if len({a,b,c,d})<4:continue
        if not (h.F[a]==h.F[c] and h.F[c]!=h.F[b] and h.F[b]==h.F[d]):continue
        if edge=='G':
            if h.g[b]!=h.g[d]:continue
            t1,t3=h.bt[b],h.bt[d]
        else:
            if (h.g[b]>>2)!=(h.g[d]>>2):continue
            t1,t3=h.mt[b],h.mt[d]
        if t1<h.T or (mid=='M' and h.mt[c]<h.T):continue
        if h.dt[a]>=t3:continue
        if h.dt[a]==h.bt[c]:continue
        out.add((a,b,c,d))
    return out

def forward(h,path):
    p,q,_=path
    s=Counter({k:0 for k in ('first','two','different','return_F','exit_seen','exit_later_alive',
        'exit_later_censored','exit_later_deadfirst','gap','any_post','same_B','exact_triples','complete',
        'founders','fresh','detached','noncopy','same_rule','same_type','gap_complete','overlap_repeat',
        'repeat_strict','repeat_both_old_gone','matched_n','pre','post','pre_only','post_only','both','post_ticks',
        'new_A','new_B','genuine_reuse_earlier','same_location','without_A0_partner','pre_T_A0','newly_active_M')})
    rows=[]; exact=set();result=set();repeats=[]
    for a,first in h.children[p].items():
        for b in first:
            s['first']+=1
            for c in h.children[q].get(b,()):
                assert a<b<c and h.bt[b]<=h.work(q,c)
                s['two']+=1
                if h.F[a]==h.F[b]:continue
                s['different']+=1
                if h.F[c]!=h.F[a]:continue
                s['return_F']+=1
                death=h.dt[a]
                if death==h.H:s['exit_later_censored']+=1;continue
                s['exit_seen']+=1
                assert death!=h.bt[c]
                gap=death<h.bt[c]
                if gap:s['gap']+=1
                elif death>=h.dt[c]:s['exit_later_deadfirst']+=1;continue
                else:s['exit_later_alive']+=1
                children=h.children[p].get(c,())
                later=[d for d in children if h.work(p,d)>death]
                same=[d for d in later if h.F[d]==h.F[b]]
                matches=[d for d in same if h.token(p,d)==h.token(p,b)]
                if not gap:
                    s['any_post']+=bool(later);s['same_B']+=bool(same);s['exact_triples']+=bool(matches)
                    s['post_ticks']+=h.dt[c]-death-1
                    w=min(death-h.bt[c]-1,h.dt[c]-death-1)
                    if w>0:
                        # Same action, equal exposure on either side of the observed exit.
                        def good(d):return h.F[d]==h.F[b] and h.token(p,d)==h.token(p,b)
                        pre=any(death-w<=h.work(p,d)<death and good(d) for d in children)
                        post=any(death<h.work(p,d)<=death+w and good(d) for d in children)
                        s['matched_n']+=1;s['pre']+=pre;s['post']+=post
                        s['pre_only']+=pre and not post;s['post_only']+=post and not pre;s['both']+=post and pre
                for d in matches:
                    assert c<d and h.work(p,d)<h.dt[c]
                    seq=(a,b,c,d);level=stage(h,seq)
                    rows.append((seq,gap,level))
                    if gap:s['gap_complete']+=1;continue
                    s['complete']+=1;exact.add(a);result.add(seq)
                    for j,v in enumerate(['fresh','detached','noncopy','same_rule','same_type'],1):s[v]+=level>=j
                    s['new_A']+=h.F[c] in h.new;s['new_B']+=h.F[d] in h.new
                    s['genuine_reuse_earlier']+=any(h.work(p,x)<death and h.F[x]==h.F[b] and h.token(p,x)==h.token(p,b) for x in children)
                    s['same_location']+=h.loc[a]==h.loc[c];s['without_A0_partner']+=h.pa[c]!=a
                    s['pre_T_A0']+=h.bt[a]<h.T
                    if p=='M':s['newly_active_M']+=not any(t<death for t in h.acts.get((c,h.g[b]//4),[]))
    s['founders']=len(exact)
    assert len(rows)==len({i for i,_,_ in rows})
    assert {i for i,_,_ in rows}==reverse(h,path),(path,'backward join disagrees')
    assert s['return_F']==s['exit_later_censored']+s['exit_later_deadfirst']+s['exit_later_alive']+s['gap']
    nxt=defaultdict(list)
    for i in result:nxt[i[:2]].append(i)
    for i in sorted(result):
        a,b,c,d=i
        for j in sorted(nxt[c,d]):
            e,f=j[2:];s['overlap_repeat']+=1
            strict=min(stage(h,i),stage(h,j))>=3
            both=h.dt[b]<h.work(p,f)
            s['repeat_strict']+=strict;s['repeat_both_old_gone']+=both
            repeats.append((a,b,c,d,e,f,int(strict),int(both)))
    return dict(s),rows,repeats

def evidence(h,path,seq,gap,level):
    a,b,c,d=seq
    out={'branch':'gap' if gap else 'overlap','level':level,'A0':a,'B0':b,'A1':c,'B1':d}
    for name,z in zip(('A0','B0','A1','B1'),seq):
        for k,v in [('born',h.bt[z]),('gone',h.dt[z] if h.dt[z]!=h.H else ''),('F',h.F[z]),('rule',h.R[z]),('kind',h.g[z]),('site',h.loc[z]),('line',h.row[z]),('deathline',h.dr.get(z,''))]:
            out[name+'_'+k]=v
    for j,(p,z) in enumerate(zip(path,seq[1:]),1):
        for k,v in [('work',h.work(p,z)),('assembler',h.ac[z]),('partner',h.pa[z]),('supply',h.mat[z]),
                    ('activation',h.mt[z]),('fluxrow',h.fr[z]),('actrow',h.ar[h.mt[z]]),
                    ('same_actor_rule',int(h.R[h.ac[z]]==h.R[z])),('same_partner_rule',int(bool(h.pa[z]) and h.R[h.pa[z]]==h.R[z]))]:
            out[f'e{j}_'+k]=v
    return out

def csvout(p,rows,cols=None):
    with p.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols or list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

def main(root,dest):
    frozen(root)
    assert not dest.exists()
    dest.mkdir()
    inputs=[];table=[];examples=[];repeat=[]
    for L in (32,64):
        pref={}
        for arm in 'SCJ':
            D,s=validate(root,L,arm,pref);inputs.append(s)
            world=s['world'];T,H=s['ticks']
            h=Book(D,T,H)
            for path in ['GGG','GMG','MGM','MMM']:
                stats,rows,rep=forward(h,path)
                if arm=='C' and path=='GGG':assert stats['different']==0
                if arm=='C':assert stats['noncopy']==0
                table.append(dict(world=world,path=path,**stats))
                for seq,gap,level in rows:
                    examples.append(dict(world=world,path=path,**evidence(h,path,seq,gap,level)))
                for row in rep:repeat.append(dict(world=world,path=path,**dict(zip('A0 B0 A1 B1 A2 B2 strict both'.split(),row))))
            print('verified',world,'births',s['all_births'],'activations',s['all_activations'],flush=True)
    csvout(dest/'counts.csv',table)
    csvout(dest/'paths.csv',examples,list(examples[0]) if examples else ['world','path','branch','level','A0','B0','A1','B1'])
    csvout(dest/'repeats.csv',repeat,'world path A0 B0 A1 B1 A2 B2 strict both'.split())
    meta=dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),
              inputs=inputs,plan=sha(Path(__file__).with_name('PLAN.md')),source=sha(Path(__file__)),check=sha(Path(__file__).with_name('check_inputs.py')),
              outputs={p.name:sha(p) for p in sorted(dest.glob('*.csv'))})
    (dest/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('All 24 paths agree in forward and backward joins;',len(examples),'observations;',len(repeat),'extensions.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path);p.add_argument('new_output',type=Path)
    args=p.parse_args()
    main(args.archive.resolve(),args.new_output.resolve())
