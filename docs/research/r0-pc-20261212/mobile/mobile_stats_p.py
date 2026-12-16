from mobile_stats import *
def run():
    D=defaultdict(dict);W=[];summary=[];metadata=[];S=defaultdict(Counter)
    for a in [1,3]:
        for sd in range(12644001,12644033):
            lab=f'{sd}_{a}'
            frames=list(read('p_orig_'+lab))
            meta,=read('p_ledger_'+lab)
            assert len(frames)==4*int(meta['origins'])
            paired=[r for r in frames if int(r['ok'])]
            stage=dict(outer=len(frames),met=sum(int(r['meet'])>0 for r in frames),transferred=sum(int(r['carriers'])>0 for r in frames),isolated=sum(int(r['at'])>0 for r in frames),matched=len(paired))
            S[a].update(stage)
            for q in frames:
                j=int(q['site'])
                if j<0:assert q['ok']=='0' and q['at']=='0';continue
                g=[int(x,16) for x in q['state']]
                ix=list(map(int,q['ids'].split()))
                assert 1<=g[j]<=4 and ix[j] not in [int(q['oldIds'].split()[int(q[k])]) for k in ('i','t')]
                faces=0
                for d,z in enumerate([j+1,j-8,j-1,j+8]):
                    if not (0<=z<64 and abs(j//8-z//8)+abs(j%8-z%8)==1):continue
                    if 1<=g[z]<=8 and (g[z]-1)%4!=(d+2)%4:
                        faces+=1
                        assert (g[j]-1)%4==d
                assert int(q['ok'])==int(not faces)
            block=defaultdict(Counter);cnt=Counter();rows=0
            for row in read('p_data_'+lab):
                r={k:int(v) for k,v in row.items()};snap=paired[rows//32];d=r['d']
                assert r['seed']==sd and r['bath']==a and r['k']==rows//4%8 and r['site']==int(snap['site']) and d==rows%4
                assert r['z']==(sd<<32|a<<28|r['frame']<<12|r['rep']<<8|128|r['k'])
                assert row['frame']==snap['frame'] and row['rep']==snap['rep']
                assert r['E0']==int(snap['E']) and r['E0']+r['bathwork']+r['heat']==r['E']
                assert r['F0']==int(snap['F']) and r['F0']+r['addF']-r['lostF']-r['F1']==r['fwd']-r['rev']
                assert r['fresh']<=r['need']<=r['n'] and bool(r['need'])==bool(r['firstNeed'])
                assert not (r['beyond'] and r['equalFirst'])
                if not d:orig=r
                else:
                    assert r['rng']==orig['rng']
                    if not r['beyond']:
                        assert orig['need']==r['need'] and orig['net']==r['fwd']-r['rev']
                        S[a]['same_macro_n_diff']+=orig['n']!=r['n']
                        S[a]['same_macro_contact_diff']+=orig['back']!=r['back']
                    S[a]['rotate']+=1
                    S[a]['gain']+=bool(orig['need']) and not r['need']
                    S[a]['loss']+=bool(r['need']) and not orig['need']
                    S[a]['beyond']+=r['beyond']>0
                    S[a]['coalesced']+=bool(r['equalFirst'])
                r['net']=r['fwd']-r['rev']
                sc={k:int(r[k]>0) for k in 'back active first firstNeed self gone fresh beyond equalFirst same2048 same8192'.split()}
                sc.update(earlyNeed=int(0<r['firstNeed']<=2048),number=r['n'],nNeed=r['need'],nself=r['self'],net=r['net'],fwd=r['fwd'],rev=r['rev'])
                for layer in ['all','edge' if r['layer']==0 else 'internal']:
                    arm='other' if d else 'keep'
                    cnt[layer,arm]+=1;block[layer,arm].update(sc)
                rows+=1
            assert rows==len(paired)*32
            inside=cnt['internal','keep']//8
            S[a]['internal']+=inside
            metadata.append(dict(**meta,**stage,inside=inside))
            for (l,k),b in block.items():
                n=cnt[l,k];v={key:w/n for key,w in b.items()}
                W.append(dict(bath=a,seed=sd,layer=l,arm=k,n=n,**v))
                for c,w in v.items():D[a,l,k,c][sd]=w
    for l in ['all','edge','internal']:
        for c in sc:
            if c in ['beyond','equalFirst','same2048','same8192']:continue
            for a in (1,3):D[a,l,'delta',c]=sub(D[a,l,'keep',c],D[a,l,'other',c])
            D[13,l,'delta',c]=sub(D[1,l,'delta',c],D[3,l,'delta',c])
    for (a,l,k,c),v in sorted(D.items()):
        if len(v)<2:continue
        result=ci(v)
        summary.append(dict(bath=a,layer=l,arm=k,metric=c,**result))
        if (l=='all' and (k=='delta' and (a==1 or c in ['firstNeed','first','net']) or k=='other' and a==1 and c in ['beyond','equalFirst','same2048','same8192'])) or l!='all' and c=='firstNeed' and k=='delta' and a==1:
            print(a,l,k,c,len(v),*[round(st.mean(D[a,l,x,c].values()),7) for x in ('keep','other') if a!=13 and k=='delta'],*[round(result[z],7) if result[z]!='' else '-' for z in ('mean','lo','hi')])
    save('p_stages',metadata);save('p_worlds',W);save('p_summary',summary);save("p_counts",[dict(bath=a,**v) for a,v in S.items()])
    print(S)
if __name__=='__main__':run()

