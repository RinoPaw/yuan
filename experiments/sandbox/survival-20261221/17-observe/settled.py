import math,csv,itertools
import numpy as np
F=math.sqrt(164)-1.5
states=list(itertools.product([4.,7.,10.,11.3],[3.,7.,11.],[0.,2.,5.]))
def home(x,turn):
    d,e,q=x
    length=(d-turn)+(F-turn)
    E=e-length/20
    rest=20-length/2
    assert rest>=2 and E>0
    skip=E-rest/240
    meal=min(12,E-(rest-2)/240-1/60-.2+q)
    return max(skip,meal)-e
def tree(x,y):
    d,e,_=x
    first=d-1.5;last=F-1.5
    E=e-first/20-1
    rest=20-5-(first+last)/2
    assert E>0 and rest>=0
    return min(12,E+y)-last/20-rest/240-e
def branch(x,y,turn,seen):
    # same onward decision for all variants. Missing fruit always means returning
    return tree(x,y) if seen>0 and tree(x,seen)>home(x,turn) else home(x,turn)
def options(x,y,seen):
    return [home(x,x[0]),branch(x,y,1.5,seen),branch(x,y,3,seen),branch(x,y,x[0],y)]
def full():
    rows=[]
    for x in states:
        a=np.mean([options(x,y,y) for y in [0,0,0,1,3,5]],axis=0)
        skip,late,early,free=a
        blind=max(skip,late)
        see=max(blind,early)
        # At 3 m without a cue one can turn back unconditionally or keep going
        assert home(x,3)<=skip+1e-10 and early>=late-1e-10 and free>=see-1e-10
        rows.append([*x,*a,blind,see,see-blind,see-skip,early-late,int(early>skip)])
    return rows
if __name__=='__main__':
    a=np.array(full())
    with open('A.csv','x') as f:
        w=csv.writer(f);w.writerow('d e q home late early free blindBest seeBest earlyInfo visit fixedInfo go'.split());w.writerows(a)
    print(a.mean(0))
    for q in (0,2,5):print('q',q,a[a[:,2]==q].mean(0))
    points=np.array([[116,64],[134,56],[80,72],[44,64],[138,22]])
    print('closest',min(math.dist(p,q) for p,q in itertools.combinations(points,2)))
