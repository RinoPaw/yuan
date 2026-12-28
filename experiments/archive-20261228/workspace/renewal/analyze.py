from scan import *
def evaluate(k):
 L=int(k[:2]);T=L*L*1024;H=T*2
 born={};end={};by=defaultdict(list)
 for row in load(k,'lineage',8):
    t,op,i,u,a,p,g,r=row
    if op==2:end[i]=t
    else:
        born[i]=row
        if t>=T:by[a].append(i)
 source={r[6]:r[2] for r in load(k,'flux',10) if r[0]>=T}
 activity=Counter()
 for t,op,x,y,c,i,g,r in load(k,'events',8):
    if t>=T and op==0 and born[i][0]>=T and t<end.get(born[i][4],H):activity[i]+=1
 info={};delta={};lost=defaultdict(dict);gains=defaultdict(list);alt=defaultdict(list)
 s=Counter()
 for row in csv.reader(open(k+'.records')):
    label=row[0];i,a,t,n,j,l,g,d=map(int,row[1:])
    assert label==k and i not in info and born[i][0]==t and born[i][4]==a and n==activity[i] and (n>0)==(j>0)
    info[i]=(a,t,n,j,l,g,d)
    s.update(dict(made=1,active=int(n>0),some_loss=int(l>0),some_gain=int(g>0),net_loss=int(l>g),net_gain=int(l<g),tie=int(l==g),shift=int(l==g and l>0),lost=l,gain=g,rule=d))
 assert len(info)==len(source)
 for row in csv.reader(open(k+'.delta')):
    label=row[0];name=row[4];i,a,t,j,target,eo,vo,fo,ea,va,fa=map(int,row[1:4]+row[5:])
    assert label==k and a==info[i][0] and info[i][1]<t<end.get(a,H)
    if name=='gain':
        assert not j and min(eo,vo,fo)==0 and min(ea,va,fa)>0;gains[i].append(t);continue
    assert born[j][4]==a and born[j][0]==t and born[j][3]==target and min(eo,vo,fo)>0
    if name=='rule':alt[i].append(t);continue
    assert name=='lost' and min(ea,va,fa)==0 and j not in lost[i]
    lost[i][j]=[ea,va,fa]
    s['tagged_lost']+=source[j]==i
    s['noactive']+=bool(ea and fa and not va)
 for i,q in info.items():assert q[-3:]==(len(lost[i]),len(gains[i]),len(alt[i]))
 def item(i):
    return dict(id=i,born=born[i][0],site=born[i][3],opposite=born[i][5],kind=born[i][6],rule=born[i][7],exit=end.get(i),from_id=source.get(i),off=info.get(i,[]),lost=lost.get(i,{}),gained=gains.get(i,[]))
 rows=[]
 for a,ls in by.items():
    for x in ls:
        for y in lost[x]:
            for z in lost[y]:
                assert born[x][0]<born[y][0]<born[z][0]
                all3=z in lost[x]
                both=info[x][-3]>info[x][-2] and info[y][-3]>info[y][-2]
                just=all3 and all(u[0] and not u[1] and u[2] for u in (lost[x][y],lost[x][z],lost[y][z]))
                rows.append(dict(branch=k,A=a,site=born[a][3],exit=end.get(a),arule=born[a][7],X=item(x),Y=item(y),Z=item(z),strong=all3,both_lower=both,missing_active=just,all_items=ls))
                s.update(dict(weak=1,strong=int(all3),strict_decrease=int(all3 and both),only_active=int(just)))
 s['weak_actors']=len(set(r['A'] for r in rows));s['strong_actors']=len(set(r['A'] for r in rows if r['strong']))
 return s,rows
if __name__=='__main__':
 rr=[];s=Counter();cs={}
 for k in inputs:
    c,r=evaluate(k);cs[k]=dict(c);rr+=r;s.update(c);print(k,c['weak'],c['strong'],c['strict_decrease'])
 print(s)
 for r in rr:
    if r['strong']:print(r['branch'],r['A'],[(r[q]['id'],r[q]['from_id'],r[q]['off'][2:6]) for q in 'XYZ'],r['missing_active'])
 save('summary',dict(counts=dict(s),branches=cs));save('chains',rr)
