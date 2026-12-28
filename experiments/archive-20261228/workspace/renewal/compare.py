from scan import *
def rows(f):return list(csv.DictReader(open(f+'.csv')))
def check():
 native=rows('native')
 ids={(r['key'],r['part']):r['value'] for r in native if r['event']=='count'}
 original=set();tracks={}
 for key in inputs:
    for r in csv.reader(open(key+'.records')):
        k,b,a,bt,n,h,l,g,d=r
        if (k,b) in ids:assert ids[k,b]==h
        tracks[k,b]=r
    for r in csv.reader(open(key+'.delta')):
        if tuple(r[:2]) in ids:original.add(tuple(r[:6]))
 assert original=={tuple(r.values()) for r in native if r['event']!='count'}
 assert len(ids)==58
 print('confirmed',len(ids),len(original))
 ss=rows('singles');pp=rows('pairs')
 counts=Counter();results=[]
 for case in js('chains'):
    if not case['strong']:continue
    k=case['branch'];a=case['A'];X,Y,Z=[str(case[q]['id']) for q in 'XYZ']
    def match(s):return s['key']==k and s['X']==X and s['Y']==Y and s['Z']==Z
    section=[v for v in ss if match(v)]
    xs=[v for v in section if v['part']==X];ys=[v for v in section if v['part']==Y]
    assert xs and ys
    dx={v['t'] for v in xs if v['okY']=='0' and v['okZ']=='0'}
    dy={v['t'] for v in ys if v['okZ']=='0'}
    good=[r for r in pp if match(r) and r['tX'] in dx and r['tY'] in dy]
    assert len(good)==len(dx)*len(dy)
    for r in good:
        hit=1<<int(r['k']);possible=int(r['menu']);won=int(r['ok'])
        if r['busy']=='1':why='busy'
        elif not possible:why='no_resource'
        elif not won&hit:why='original_failed'
        elif possible==hit:why='alone'
        elif won==hit:why='specific'
        else:why='shared'
        r['status']=why;counts[why]+=1
    results.append(dict(branch=k,A=a,X=X,Y=Y,Z=Z,eligibleX=len(xs),winX=len(dx),eligibleY=len(ys),winY=len(dy),pairs=good))
    print(k,a,Z,len(dx),len(xs),len(dy),len(ys),[v['status'] for v in good])
 print('entries',len(ss),'allPairs',len(pp),'eligible',counts)
 save('results',results)
if __name__=='__main__':check()
