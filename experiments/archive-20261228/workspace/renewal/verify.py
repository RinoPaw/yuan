from collections import Counter,defaultdict
from pathlib import Path
import csv,json,hashlib
assert __debug__
def rows(n):
 with open(n+'.csv') as f:return list(csv.DictReader(f))
def js(n):return json.loads(Path(n+'.json').read_bytes())
def check():
 sums=Counter();edges=defaultdict(set);counts=Counter();target={}
 q=js('scan')
 for k,v in q.items():
    counts.update(v['counts'])
    for row in csv.reader(open(k+'.records')):
        _,x,a,t,n,r,l,g,h=row;idx=(k,int(x));assert idx not in target
        target[idx]=(int(a),int(t),int(l),int(g),int(h))
        sums['n']+=1;sums['active']+=int(n)>0
        sums['net']+=int(g)-int(l);sums['lose']+=int(l)>int(g);sums['win']+=int(l)<int(g)
    for row in csv.reader(open(k+'.delta')):
        _,x,a,t,action,y,*rest=row
        if action=='lost':
            assert target[k,int(x)][0]==target[k,int(y)][0]==int(a)
            assert target[k,int(x)][1]<target[k,int(y)][1]==int(t)
            edges[k,int(x)].add(int(y))
 assert [sums[c] for c in ['n','active','lose','win','net']]==[78700,38983,784,922,172]
 assert counts['old']==49 and counts['mm']==5 and counts['returns']==532 and counts['three']==9035
 assert len([r for r in rows('trace') if r['arm'] in ('cut1','cut2') and r['Y']==r['Z']=='1'])==10
 orig={(r['branch'],r['A']):r['all_events'] for r in rows('trace') if r['arm']=='original'}
 assert all(orig[r['branch'],r['A']]==r['all_events'] for r in rows('trace') if r['arm'].startswith('cut'))
 chains=[(k,x,y,z) for (k,x),L in edges.items() for y in L for z in edges.get((k,y),set())]
 good=[(k,x,y,z) for k,x,y,z in chains if z in edges[k,x]]
 assert len(chains)==31 and len(good)==18
 assert len({(k,target[k,x][0]) for k,x,y,z in good})==15
 assert sum(all(target[k,v][2]>target[k,v][3] for v in (x,y)) for k,x,y,z in good)==14
 assert {(r['branch'],r['X']['id'],r['Y']['id'],r['Z']['id']) for r in js('chains') if r['strong']}==set(good)
 assert len([r for r in js('results') if r['pairs']])==2
 assert Counter(b['status'] for r in js('results') for b in r['pairs'])=={'alone':2,'no_resource':1}
 assert {r['A'] for r in js('results') if r['pairs']}=={27406,34726}
 case=js('case');r={int(row[3]):row for row in case['life'] if row[2]==1}
 assert r[27406][-1]==r[28954][-1]==r[29618][-1]==1711962 and r[30726][-1]!=1711962
 assert [r[i][5] for i in (28954,29618,30726)]==[27406]*3
 assert not any(i[6]==30726 and i[2]==0 for i in case['events'])
 world=defaultdict(dict)
 for row in rows('directed'):world[int(row['prior']),int(row['cut'])][row['arm']]=row
 assert len(world)==5
 for (prior,c),x in world.items():
    assert all(int(x[h]['unreachable'])>0 for h in ['none','free_out','active_in','both'])
    assert [x[h]['success'] for h in ['none','free_out','active_in','both']]==list('0101')
    assert len({x[h]['energy'] for h in ['none','free_out','active_in','both']})==1
    assert x['none']['free2']==x['active_in']['free2'] and x['none']['active2']==x['free_out']['active2']
    assert x['hold_2']['success']==str(int(c==5775961)) and x['hold_other']['success']=='0'
    if prior:assert x['as_is']['success']=='0' and x['external']['success']=='1'
 a={(int(r['cut']),r['arm']):r for r in rows('access')}
 assert a[0,'as_is']['total']=='4' and a[5775961,'as_is']['total']=='3'
 for t in [5456287,5463017]:
    assert [a[t,s]['total'] for s in ['as_is','hold_one','hold_move','hold_other_move','hold_competition']]==list('22424')
    assert [a[t,s]['first_block'] for s in ['as_is','hold_one']]==['5498569','5536454']
 print('Verified: 78700 interventions / 5 tagged chains / 18 triple losses / 2 pulse cases / 5 local contrasts.')
if __name__=='__main__':check()
def extension():
 rows1=rows('fixed')
 assert len([r for r in rows1 if r['control']=='orig'])==36
 unequal=[r for r in js('chains') if r['strong'] and all(r[c]['rule']!=r['arule'] for c in 'XY')]
 assert [r['A'] for r in unequal]==[38256]
 data=js('case2')
 births={r[3]:r for r in data['lineage'] if r[2]==1}
 assert all(births[i][5]==38256 and births[i][6]==36658 for i in [38376,40117,38976])
 assert births[38256][5]==36658 and births[36658][1]<births[38256][1]
 assert births[40117][-1]==births[38976][-1]
 for r in rows1:
    if r['A']!='38256':continue
    assert int(r['okZ'])==int(r['control']=='orig' or r['rescue']=='1')
    if r['changed_item']=='38376':assert r['okY']==r['okZ']
 types=rows('types');assert len(types)==16
 assert [(r['Xtype'],r['Ytype']) for r in types if int(r['Zexists'])]==[('2','0')]
 assert all((r['Xtype']=='2')==bool(int(r['Yexists'])) for r in types)
 assert all(int(r['Zfree'])==int(r['Zexists']) for r in types)
 matched=rows('match')
 assert len(matched)==18
 for r in matched:
    assert len(r['clock_orig'].split())==len(r['clock_alt'].split())==int(r['paid_each'])
    if r['cap']=='0':assert r['clock_orig']==r['clock_alt']
 caps=[v for v in matched if v['cap']=='0' and int(v['paid_each'])>0]
 assert [(q['id'],q['alt'],q['paid_each'],q['Zorig'],q['Zalt']) for q in caps]==[('38376','0','1','1','0'),('40117','1','2','1','0'),('40117','2','3','0','0')]
 print('Checked rule replacement, output identity, dosage and common clocks for 38256.')
if __name__=='__main__':extension()
