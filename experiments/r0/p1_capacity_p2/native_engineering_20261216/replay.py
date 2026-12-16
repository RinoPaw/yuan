"""Independent deterministic replay: no calls into C++ proposal generator or RNG."""
import sys
from pathlib import Path
L=8; N=64
edge=[]; nb={}; eid={}
for i in range(N):
    for d,j in [(0,i+1 if i%8<7 else -1),(3,i+8 if i//8<7 else -1)]:
        if j<0: continue
        e=len(edge);edge.append((i,j,d));nb[i,d]=j;nb[j,(d+2)%4]=i
        eid[i,d]=eid[j,(d+2)%4]=e
def mat(s):return 1<=s<=8
def act(s):return 5<=s<=8
def cap(m,s):return (2+act(s) if m==0 else m+1) if mat(s) else 0
def inside(i):return int(0<i%8<7 and 0<i//8<7)
def cnt(s):return [int(mat(s)),int(s==9),int(s==10),int(act(s))]
def plus(a,b,k=1):return [x+k*y for x,y in zip(a,b)]
def contact(a,b,d):return mat(a) and mat(b) and (a-1)%4!=d and (b-1)%4!=(d+2)%4
def scan(s,b,m):
    M=[0]*4; reg=[0]*4; E=K=B=port=pair=legal=0; occupied=[set() for _ in s]
    for i,z in enumerate(s):
        M=plus(M,cnt(z));reg=plus(reg,cnt(z),inside(i));E+=12*act(z)-4*(z==10)
    for e,(i,j,d) in enumerate(edge):
        a,z=s[i],s[j];c=contact(a,z,d);K+=c
        if mat(a) and mat(z):E-=3+c*(13+12*(act(a) and act(z)))
        elif (mat(a) and z>=9) or (mat(z) and a>=9):E-=2
        if b[e]:
            p,q=divmod(b[e]-1,3);assert c and p<cap(m,a) and q<cap(m,z)
            assert p not in occupied[i] and q not in occupied[j]
            occupied[i].add(p);occupied[j].add(q);B+=1
    assert sum(map(len,occupied))==2*B
    for e,(i,j,d) in enumerate(edge):
        if b[e] or not(mat(s[i]) and mat(s[j])):continue
        p=cap(m,s[i])-len(occupied[i]);q=cap(m,s[j])-len(occupied[j])
        port+=p*q;pair+=int(p*q>0);legal+=p*q*contact(s[i],s[j],d)
    return E,K,B,M,reg,port,pair,legal,sum(len(o)==3 for o in occupied)
def transition(s,b,k,m):
    a,i,o,u=k;z=s[i];y=s[:];c=b[:];car=[]
    if a==0:
        j=nb[i,o];assert z and s[j]==0;y[i]=0;y[j]=z;car=[(i,j)]
    elif a==1:
        assert mat(z) and (z-1)%4!=o;y[i]=(5 if act(z) else 1)+o
    elif a==2:
        assert mat(z);y[i]=z-4 if act(z) else z+4;car=[(i,i)]
    elif a==3:
        j=nb[i,o]
        if mat(z) and not act(z) and s[j]==9:y[i]=z+4;y[j]=10
        else:assert act(z) and s[j]==10;y[i]=z-4;y[j]=9
        car=[(i,i),(j,j)]
    elif a==4:
        assert not inside(i)
        if o<6:assert not z;y[i]=o+1 if o<4 else 9 if o==4 else 10
        else:assert o==6 and (1<=z<=4 or z>=9);y[i]=0
    elif a==5:
        df,dv=divmod(o,4);assert df!=dv;j,t=nb[i,df],nb[i,dv]
        if mat(z) and not act(z):
            assert s[j]==9 and s[t]==0;y[i],y[j],y[t]=10,0,z+4;car=[(i,t),(j,i)]
        else:
            assert z==10 and s[j]==0 and act(s[t]);y[i],y[j],y[t]=s[t]-4,9,0;car=[(t,i),(i,j)]
    elif a==6:
        j=nb[i,o];e=eid[i,o];p,q=divmod(u,3);assert p<cap(m,z) and q<cap(m,s[j]) and contact(z,s[j],o)
        code=1+(3*p+q if edge[e][0]==i else 3*q+p)
        if b[e]:assert b[e]==code;c[e]=0
        else:c[e]=code
    else:raise AssertionError(a)
    return y,c,car
def run(pre,m,drive):
    lines=[l.split() for l in Path(pre+'.physical').read_text().splitlines()]
    tr=[tuple(map(int,l.split())) for l in Path(pre+'.trace').read_text().splitlines()]
    exp=list(map(int,Path(pre+'.observer').read_text().split()))
    s=[0]*N;b=[0]*len(edge);p=scan(s,b,m);X=[0]*4;cross=[0]*4;react=[0]*4
    C=S=W=Q=K=birth=death=accepted=tri=0;slots=[0]*8
    pt=pair=legal=0;dp=[0]*8;dl=[0]*8;last=0;pos=0
    for line in lines:
        t=int(line[0])
        while pos<len(tr) and tr[pos][0]<=t:
            tick,a,i,o,u=tr[pos];assert last<tick<=t;dur=tick-last;last=tick
            pt+=p[5]*dur;pair+=p[6]*dur;legal+=p[7]*dur
            y,c,car=transition(s,b,(a,i,o,u),m);v=scan(y,c,m)
            if a in (2,3,5):dp[a]+=v[5]-p[5];dl[a]+=v[7]-p[7]
            db=v[2]-p[2];birth+=db>0;death+=db<0;assert (abs(db)==1)==(a==6)
            d=plus(v[3],p[3],-1);dx=d if a==4 else [0]*4;dc=(1 if mat(s[i]) and not act(s[i]) else -1) if a in (3,5) else 0
            ds=(1 if not act(s[i]) else -1) if a==2 else 0;assert d==[dx[0],dx[1]-dc,dx[2]+dc,dc+ds]
            X=plus(X,dx);C+=dc;S+=ds;w=-20*dx[0]+(24 if drive else 6)*dx[1]+(-12 if drive else 6)*dx[2];W+=w;Q+=v[0]-p[0]-w;K+=v[1]-p[1]
            cx=[0]*4;rr=[0]*4
            for src,dst in car:
                a0,b0=inside(src),inside(dst);u0,v0=cnt(s[src]),cnt(y[dst]);cx=plus(cx,plus(u0,v0),b0-a0);rr=plus(rr,plus(v0,u0,-1),a0+b0)
            assert plus(cx,rr)==[2*z for z in plus(v[4],p[4],-1)]
            cross=plus(cross,cx);react=plus(react,rr)
            slots[a]+=1;accepted+=1;tri=max(tri,v[8]);s,b,p=y,c,v;pos+=1
        pack=''.join(format(z,'x') for z in s+b);assert line[1]==pack
        target=[p[0],p[1],p[2],*p[3],*p[4],*X,C,S,W,Q,K,birth,death,accepted,tri,*cross,*react,*slots]
        assert list(map(int,line[2:42]))==target,(t,line[2:42],target)
    assert pos==len(tr)
    total=int(lines[-1][0]);dur=total-last;pt+=p[5]*dur;pair+=p[6]*dur;legal+=p[7]*dur
    assert exp==[total,pt,pair,legal,birth,*dp,*dl],(exp,[total,pt,pair,legal,birth,*dp,*dl])
    print(pre,"replay PASS",accepted,"checkpoints",len(lines),"Phi_match",birth/pt if pt else "NA","Phi_legal",birth/legal if legal else "NA","Phi_prop",birth/(42*legal/(8*64*84*9)) if legal else "NA")
if __name__=="__main__":run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
