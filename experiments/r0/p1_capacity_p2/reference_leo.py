import itertools
# L2 nodes 0,1,2,3 edges (0,1,d0)(2,3,d0)(0,2,d3)(1,3,d3) dirs E0 N1 W2 S3
EDGES=[(0,1,0),(2,3,0),(0,2,3),(1,3,3)]
def mat(s): return 1<=s<=8
def direction(s): return (s-1)%4
def contact(a,b,d): return mat(a) and mat(b) and direction(a)!=d and direction(b)!=(d+2)%4
def cap(s,model):
    if not mat(s): return 0
    if model=='A2': return 2
    if model=='A3': return 3
    return 3 if s>=5 else 2
for model in ['A','A2','A3']:
    macro=micro=0
    for states in itertools.product(range(11),repeat=4):
        contacts=[e for e in EDGES if contact(states[e[0]],states[e[1]],e[2])]
        for mask in range(1<<len(contacts)):
            chosen=[contacts[k] for k in range(len(contacts)) if mask>>k&1]
            deg=[0]*4
            for i,j,d in chosen: deg[i]+=1; deg[j]+=1
            if any(deg[n]>cap(states[n],model) for n in range(4)): continue
            macro+=1
            g=1
            for n in range(4):
                v=cap(states[n],model)
                for t in range(deg[n]): g*=v-t
            micro+=g
    print(model,macro,micro)
