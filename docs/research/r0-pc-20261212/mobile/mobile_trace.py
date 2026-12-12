"""Independent reconstruction of every pre-tagged N work event and its control.

The physical sampler uses the V2 transition probabilities. History labels live in
sets of material IDs. The graph is rebuilt from observed orientations, not read
from the C++ observer. Reported checkpoint values are checked against the
archived L/M branches as well as the new observations.
"""
import csv
import math
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
MASK = (1 << 64) - 1
TIMES = (32768, 65536, 131072, 262144)
BATHS = {1: {9: 24, 10: -12}, 3: {9: 6, 10: 6}}


def read(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def adjacent(i):
    y, x = divmod(i, 8)
    return tuple(r * 8 + c if 0 <= r < 8 and 0 <= c < 8 else -1
                 for r, c in ((y, x+1), (y-1, x), (y, x-1), (y+1, x)))


DIR = tuple(adjacent(i) for i in range(64))
NB = tuple({v: d for d, v in enumerate(row) if v >= 0} for row in DIR)
EDGES = tuple((i, j, d) for i in range(64) for j, d in NB[i].items() if i < j)


def joined(a, b, d):
    return (1 <= a <= 8 and 1 <= b <= 8 and (a-1) % 4 != d
            and (b-1) % 4 != (d+2) % 4)


@lru_cache(maxsize=None)
def pair(a, b, d):
    if not a or not b:
        return 0
    if max(a, b) >= 9:
        return -2 * (min(a, b) <= 8)
    if not joined(a, b, d):
        return -3
    return -3 - (25 if min(a, b) >= 5 else 13)


def energy(g, nodes):
    total = 0
    for i in nodes:
        a = g[i]
        total += 12 if 5 <= a <= 8 else -4 if a == 10 else 0
        for v, d in NB[i].items():
            if v > i or v not in nodes:
                total += pair(a, g[v], d)
    return total


def propagate(graph, old):
    # Climb all paths starting at previously tagged material IDs which
    # currently have a contact. A single isolated node is not a component.
    reached = old.intersection(graph)
    todo = list(reached)
    while todo:
        unseen = graph[todo.pop()] - reached
        todo.extend(unseen)
        reached.update(unseen)
    return reached


def forward_rate(k):
    assert 0 <= k <= 3
    return (k + 1) / 4 * math.exp(min(0., (12*k - 8)/20))


def replay(study, branch):
    seed, bath, frame, rep, rng, mode = (int(branch[k]) for k in
                                       ('seed', 'bath', 'frame', 'rep', 'z', 'mode'))
    meta = {key: int(branch[key]) for key in ('seed','bath','frame','rep','z','mode')}
    prefix = 'j' if study == 'l' else 'm'
    label = f"{seed}_{bath}.csv"
    snap, = (r for r in read(f'contact_{prefix}_starts_{label}') if int(r['frame']) == frame)
    old = {int(r['u']): r for r in read(f'contact_{study}_long_{label}')
           if int(r['z']) == rng and int(r['mode']) == mode}
    assert tuple(old) == TIMES
    assert rng == ((seed << 32) | (bath << 28) | (frame << 8) | rep)
    g = [int(s, 16) for s in snap['state']]
    ids = list(map(int, snap['ids'].split()))
    assert energy(g, range(64)) == int(snap['E'])
    I, T, F, initial = [int(snap[k]) for k in ('i', 't', 'f', 'serial')]
    idI, idT = ids[I], ids[T]
    assert joined(g[I], g[T], NB[I][T])
    g[I] = 5 + NB[I][T]
    serial = initial
    e0 = E = energy(g, range(64))
    work = hist = 0
    ct = Counter()
    func = set()

    def rand64():
        nonlocal rng
        rng = (rng + 0x9e3779b97f4a7c15) & MASK
        x = rng
        for r, m in [(30, 0xbf58476d1ce4e5b9), (27, 0x94d049bb133111eb)]:
            x = ((x ^ (x >> r)) * m) & MASK
        return x ^ (x >> 31)

    def propose(t):
        nonlocal E, work, hist, serial
        a = rand64()
        b = rand64()
        while b < 2:
            b = rand64()
        u = (rand64() >> 11) / (1 << 53)
        i, k, d = a % 64, a // 64 % 8, a // 512 % 4
        j = DIR[i][d] if k == 0 or 3 <= k <= 6 else -1
        z = g[i]
        rate = 1.
        w = 0
        callers = ()
        if k == 0 and j >= 0 and z and g[j] == 0:
            change = {i: 0, j: z}
        elif k == 1 and 1 <= z <= 8 and (z - 1) % 4 != d:
            change = {i: 1 + d + 4*(z > 4)}
        elif k == 2 and 1 <= z <= 8:
            change = {i: 1 + (z + 3) % 8}
        elif (3 <= k <= 6 and j >= 0 and
              ((1 <= z <= 4 and g[j] == 9) or (5 <= z <= 8 and g[j] == 10))):
            if mode == 0 and t <= 2048 and i == T and j == F:
                return
            k = 3
            callers = tuple(v for v, direction in NB[i].items()
                            if 5 <= g[v] <= 8 and joined(z, g[v], direction))
            rate = (1 + len(callers)) / 4
            change = {i: 1 + (z + 3) % 8, j: 19 - g[j]}
        elif k == 7 and len(NB[i]) < 4 and z in (0, 1, 2, 3, 4, 9, 10):
            k = 4
            target = (0, 1, 2, 3, 4, 9, 10)[b % 7]
            if bool(target) == bool(z):
                return
            w = (-1 if z else 1) * BATHS[bath].get(z or target, -20)
            change = {i: target}
        else:
            return
        saved = {v: g[v] for v in change}
        before = energy(g, change)
        for v, val in change.items():
            g[v] = val
        delta = energy(g, change) - before
        if k == 3 and z <= 4:
            assert delta == 8 - 12*len(callers)
        if u >= rate * math.exp(min(0., (w-delta)/20)):
            for v, val in saved.items():
                g[v] = val
            return
        E += delta
        work += w
        if k == 0:
            ids[i], ids[j] = 0, ids[i]
        elif k == 4:
            if ids[i] == idI:
                ct['igone'] = t
            if ids[i] == idT:
                ct['tgone'] = t
            if 1 <= g[i] <= 4:
                serial += 1
                ids[i] = serial
            else:
                ids[i] = 0
            ct['outF'] += z == 9
            ct['inF'] += g[i] == 9
        elif k == 3:
            ct['fwd' if z <= 4 else 'rev'] += 1
        hist = (hist*1000003 + ((400000+t) << 24) + (i << 18)
                + ((j+1) << 10) + (g[i] << 5) + (g[j] if j >= 0 else 0)) & MASK
        return k, i, j, z, u, callers

    # F and W are states of the same token. Track both provenance levels.
    resource = {i: dict(token=i+1, original='F' if x==9 else 'W', entered=0,
                        source='stock' if x==9 else '', donor=0, created=0,
                        source_position=i, uses=0)
                for i, x in enumerate(g) if x >= 9}
    nres = 64
    dates = {x:0 for x in ids if x}
    live = set()            # diagnostic requiring uninterrupted active spells
    lineage = {}            # current ID -> episode index, distinct on reacquisition
    episodes = []
    links = []
    histories = defaultdict(list)
    work_rows = []
    used_at = Counter()

    def activation(t, person, i, z, now, channel, j, token):
        record = dict(tick=t, actor=person, site=i, was=z, state=now,
                      channel=channel, res_site=j, token=token,
                      became_active=int(5<=now<=8))
        histories[person].append(record)
        if not record['became_active']:
            live.discard(person)

    def fuel_info(t, i, j, u, supporters, necessary):
        k = len(supporters)
        info = resource[j]
        assert info['source'] in ('stock','inflow','reverse')
        return dict(u=u, k=k, pk=forward_rate(k), pkm1=forward_rate(k-1) if k else '',
                    necessary=int(necessary), f_site=j, **info,
                    age=t-info['created'], self_recycled=int(info['donor']==ids[i]),
                    all_supporters=' '.join(str(v) for v in sorted(supporters)),
                    all_support_sites=' '.join(str(supporters[v]) for v in sorted(supporters)),
                    marked_supporters=' '.join(str(v) for v in sorted(supporters.keys() & func)))

    def link(t, node, use_as, person, pos, rank):
        from_ep = lineage[person]
        source = episodes[from_ep-1]
        assert not source['lost'] and source['tick'] < t
        flips = [v for v in histories[person] if source['tick'] < v['tick'] < t]
        downs = [v for v in flips if not v['became_active']]
        ups = [v for v in flips if v['became_active']]
        links.append(dict(tick=t, target=node, role=use_as, rank=rank,
                          source=from_ep, actor=person, site=pos, marked=source['tick'],
                          delay=t-source['tick'], initially_active=source['active'],
                          n_off=len(downs), n_on=len(ups),
                          last_off=downs[-1]['tick'] if downs else '',
                          last_on=ups[-1]['tick'] if ups else '',
                          uninterrupted=int(source['active'] and not downs),
                          off_ticks=' '.join(str(v['tick']) for v in downs),
                          on_ticks=' '.join(str(v['tick']) for v in ups)))

    def acquire(t, i, kind, parents, data):
        person = ids[i]
        assert person not in lineage
        used_at[person] += 1
        ident = len(episodes)+1
        for rank, donor in enumerate(sorted(parents),1):
            link(t, ident, 'transfer', donor, parents[donor], rank)
        node = dict(episode=ident, tick=t, kind=kind, actor=person, site=i, entry=dates[person],
                    initial_id=int(person<=initial), active=int(5<=g[i]<=8),
                    round=used_at[person], lost=0, loss_type='', n_parents=len(parents),
                    chosen_parent=lineage[min(parents)] if parents else '',
                    all_parent_episodes=' '.join(str(lineage[a]) for a in sorted(parents)),
                    **data)
        episodes.append(node)
        lineage[person] = ident
        func.add(person)
        if kind!='transfer' and node['active']:
            live.add(person)

    def contacts(t):
        if not ct['recover']:
            if t > 2048 or ids[I] != idI or ids[T] != idT or not joined(g[I],g[T],NB[I][T]):
                return
            ct['recover'] = t
            acquire(t,I,'seed_I',{}, {})
            acquire(t,T,'seed_T',{}, {})
        if not func:
            return
        retained=set()
        for left, right, direction in EDGES:
            if joined(g[left],g[right],direction):
                retained.add(ids[left])
                retained.add(ids[right])
        for person in sorted(func-retained):
            node=episodes[lineage.pop(person)-1]
            node.update(lost=t,loss_type='isolated' if person in ids else 'exit')
            func.remove(person)
            live.discard(person)
        if not func:
            ct['lostR'] = t

    for t in range(1, TIMES[-1]+1):
        ev = propose(t)
        if ev is not None:
            k, i, j, z, u, callers = ev
            if k==0 and z>=9:
                resource[j] = resource.pop(i)
            elif k==4:
                if z>=9:
                    del resource[i]
                if g[i]>=9:
                    nres+=1
                    resource[i] = dict(token=nres,original='F' if g[i]==9 else 'W',entered=t,
                                       source='inflow' if g[i]==9 else '',donor=0,created=t,
                                       source_position=i,uses=0)
                if ids[i]:
                    dates[ids[i]]=t
            if k in (0,1,4):
                contacts(t)
            if k in (2,3):
                person=ids[i]
                activation(t,person,i,z,g[i],('passive' if k==2 else ('forward' if z<=4 else 'reverse')),
                           j,resource[j]['token'] if k==3 else '')
                if k==3 and z>4:
                    assert not resource[j]['source']
                    resource[j].update(source='reverse',donor=person,created=t,source_position=j)
                elif k==3:
                    assert u < forward_rate(len(callers))
                    need = bool(callers) and u>=forward_rate(len(callers)-1)
                    support = {ids[v]:v for v in callers}
                    fresh = {p for p in support if p>initial}
                    parents = {p:v for p,v in support.items() if p in func}
                    fresh_marked = fresh & func
                    # Count before this event transmits any R marker.
                    if t>2048 and ct['igone'] and ct['tgone'] and person>initial and fresh:
                        ct['any']+=1
                        if need and fresh_marked:
                            ct['anyNeed']+=1
                        if person in func and fresh_marked:
                            if not ct['anyR']:
                                ct['anyFirstR']=t
                            ct['anyR']+=1
                            ct['anyRF']+=resource[j]['source']=='inflow'
                            ct['anyRW']+=resource[j]['source']=='reverse'
                            workid='work'+str(ct['anyR'])
                            link(t,workid,'worker',person,i,1)
                            for rank,p in enumerate(sorted(fresh_marked),1):
                                link(t,workid,'support',p,support[p],rank)
                            work_rows.append(dict(work=workid,tick=t,actor=person,site=i,entry=dates[person],
                                            episode=lineage[person],chosen_support=min(fresh_marked),
                                            support_episode=lineage[min(fresh_marked)],
                                            support_site=support[min(fresh_marked)],
                                            eligible_marked=' '.join(map(str,sorted(fresh_marked))),
                                            live_support=int(bool(fresh_marked & live)),
                                            **fuel_info(t,i,j,u,support,need)))
                    if need and parents:
                        if person not in func:
                            acquire(t,i,'transfer',parents,fuel_info(t,i,j,u,support,need))
                        if live & parents.keys():
                            live.add(person)
                    resource[j]['source']=''
                    resource[j]['uses']+=1
            assert set(lineage)==func and live<=func
            if ct['recover'] and not live and not ct['activeGone']:
                ct['activeGone']=t
            if func and not ct['quiet'] and not any(ids[h] in func and 5<=g[h]<=8 for h in range(64)):
                ct['quiet']=t
        if t in old:
            assert all((g[i]>=9)==(i in resource) for i in range(64))
            assert all((g[x]==9)==bool(tok['source']) for x,tok in resource.items())
            assert energy(g,range(64))==E
            vals=dict(E0=e0,E=E,h=hist,rng=rng,bathwork=work,heat=E-e0-work,F1=g.count(9))
            for name in ['igone','tgone','recover','fwd','rev','inF','outF']:
                vals[name]=ct[name]
            for name,value in vals.items():
                assert value==int(old[t][name]),(meta,t,name,value,old[t][name])
    assert ct['igone'] and ct['tgone']
    result={k:ct[k] for k in ('recover','igone','tgone','lostR','any','anyR','anyFirstR','anyNeed','anyRF','anyRW')}
    result.update(hash=hist,rng=rng)
    for name,value in result.items():
        assert int(branch[name])==value,(meta,name,value,branch[name])
    result.update(idI=idI,idT=idT,I=I,T=T,F=F,initial_max_id=initial,
                  activeGone=ct['activeGone'],quiet=ct['quiet'],episodes=len(episodes),
                  unique_ids=len(used_at))
    # Preserve the whole witness DAG as well as the canonical ID-ordered paths.
    seen = set()
    todo = [v['source'] for v in links if v['target']=='work1']
    while todo:
        node = todo.pop()
        if node not in seen:
            seen.add(node)
            todo.extend(a['source'] for a in links if a['target']==node)
    for node in episodes:
        node['ancestor']=int(node['episode'] in seen)
    for a in links:
        a['ancestor']=int(a['target']=='work1' or a['target'] in seen)
    order=[]
    if work_rows:
        for role in ('worker','support'):
            edge=next(v for v in links if v['target']=='work1' and v['role']==role and v['rank']==1)
            path=[]
            while edge:
                n=episodes[edge['source']-1]
                step=dict(n,role_in_work=role,sends_at=edge['tick'],sends_from=edge['site'],
                          n_off=edge['n_off'],n_on=edge['n_on'],last_off=edge['last_off'],last_on=edge['last_on'])
                path.append(step)
                edge=next((v for v in links if v['target']==n['episode'] and v['rank']==1),None)
            for pos,step in enumerate(reversed(path)):
                order.append(dict(index=pos,**step))
    flips=[]
    for n in episodes:
        for v in histories[n['actor']]:
            if n['tick'] < v['tick'] <= (n['lost'] or 262144):
                flips.append(dict(episode=n['episode'],ancestor=n['ancestor'],**v))
    result.update(n_ancestors=len(seen),n_multi=sum(n['n_parents']>1 for n in episodes if n['ancestor']))
    return {name:[dict(**meta,**r) for r in data] for name,data in
            [('branches',[result]),('work',work_rows),('episodes',episodes),('edges',links),
             ('paths',order),('activity',flips)]}


def tasks():
    queue=[]
    for study,low in [('l',12642001),('m',12643001)]:
        for seed in range(low,low+64):
            for bath in (1,3):
                infile=f'mobile_n_{seed}_{bath}.csv'
                rows=list(read(infile))
                for rnd in sorted({r['z'] for r in rows if int(r['anyR'])}):
                    pair=[r for r in rows if r['z']==rnd]
                    assert {r['mode'] for r in pair}=={'0','3'},(infile,rnd,'missing control')
                    queue.extend((study,r) for r in pair)
    return queue


def worker(args):
    return replay(*args)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    from concurrent.futures import ProcessPoolExecutor
    jobs=tasks()
    allrows=defaultdict(list)
    with ProcessPoolExecutor(max_workers=min(6,len(jobs))) as pool:
        for result in pool.map(worker,jobs):
            for name,data in result.items():
                allrows[name].extend(data)
    for name,rows in allrows.items():
        cols=dict.fromkeys(k for r in rows for k in r)
        with (ROOT / f'mobile_trace_{name}.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(cols))
            writer.writeheader()
            writer.writerows(rows)
    # This appendix describes the fixed historical dataset, not future runs.
    assert len(jobs)==8 and len(allrows['work'])==6
    assert all(not w['live_support'] and w['source']=='reverse' for w in allrows['work'])
    assert sum(w['necessary'] for w in allrows['work'])==5
    assert all(not r['n_multi'] for r in allrows['branches'])
    assert all(0 < r['activeGone'] < r['anyFirstR'] for r in allrows['branches'] if r['anyR'])
    chosen=next(w for w in allrows['work'] if w['seed']==12642016)
    assert (chosen['tick'],chosen['actor'],chosen['chosen_support'],chosen['necessary'])==(59747,4520,4440,0)
    (ROOT/'mobile_trace_notes.txt').write_text("""阿原 · N 的严格接手事件复核 · 2026-12-12

检查范围
读取全部 256 份 mobile_n_种子_外浴.csv，按随机流 z 去重后，收集至少一侧有 anyR 的全部配对。共 4 对、8 条分支，每支重放 262,144 步。核对 L、M 的 4 个原始检查点和 N 的恢复、退出、R 归零、any、anyR、anyNeed、首次命中时刻、燃料来源、末态散列与随机流。6 条分支各有一次 anyR，均来自 L，M 无命中。这里是稀有案例诊断，不能拿这 8 条作总体分母。

结论
1　6 次命中都依靠可以暂时失活的材料保持标记。所有分支按“任何一次失活都结束该材料的本次活跃传递”重新追踪，活跃链均在终点之前很早消失。这个更严的观察规则只允许沿实际达到 R 必要阈值的反应传递。
2　终点消耗的 6 份燃料均由最近的逆反应产生。以同一随机数检查，5 次终点反应需要一份活跃支持，1 次即使少一份支持也会发生。5 次中 4 次来自两对完全相同的平衡组轨迹，另 1 次来自驱动组临时暂停侧。驱动正常侧唯一命中属于余下的 1 次。
3　“终点事件需要活跃支持”“使用者和支持者在终点之前都已带 R 标记”“任意一方先前获标时需要活跃支持”是不同问题。标记获自满足局部反事实的早先事件，标记随材料编号保留，期间只要求没有完全孤立。物理规则不读取标记。下列路径是逐事件的标记见证，不能证明一条连续工作的因果链。

驱动组正例，种子 12642016，第 406 帧，重复 1，mode 3
两块旧材料为 3906 与 4346，原位为 13、14。第 144 步接回时两者起标。只允许活跃期连续传递的路径第 810 步已断。第 1,388 步带标者仍存在，却都不活跃。两块旧材料分别在 58,525 与 39,980 步退出。
第 39,967 步　3906 在 12 格支持 13 格的 4440。此前从起标算起，3906 已失活 32 次，激活 33 次。4440 使用 14 格燃料，来自自己在 39,931 步的逆反应。u=0.269703，唯一支持者使接受率由 0.167580 升至 0.5，4440 获标。
第 59,515 步　4440 在 12 格支持 4 格的 4520。4440 此次获标后已经失活 15 次并重启 15 次。资源 132 在 55,608 步以废料进入，56,041 步由 3556 逆转成燃料。4520 用掉 3 格这份燃料，u=0.353943，失去这份支持则不会接受。4520 此刻才获标，所以这一步满足 anyNeed，却不满足事前双标 anyR。
第 59,579 步　4520 失活，把资源 132 转回燃料。
第 59,747 步　4520 再次使用自己的回转燃料，资源仍在 3 格。此时 4440 仍在 12 格提供支持，双方事前都带标。u=0.032734，已低于无支持时的 0.167580，所以这一步计入 anyR，却不计入 anyNeed。
第 60,117 步　4520 完全孤立而丧失标记。最后的 R 标记在 73,553 步消失。
同一初态的 mode 0 也在第 144 步接回，但 42,865 步已无 R 标记，最后一块旧材料到第 159,507 步才退出。因此两支有接替机会的时间也不同。

反向配对和平衡组
驱动 12642027，第 994 帧，重复 0。只有 mode 0 命中，第 98,035 步由 9543 支持 9557 使用 9714 逆转的燃料。u=0.466802，本步需要支持。代表路径 9415→8531→9543→9557。8531 在初始标记失去后重新获得标记。mode 3 的 R 在 75,230 步清空，最后一个旧编号于 209,987 步才退出。
平衡 12642004 和 12642039。每对 mode 0 与 3 的整段历史散列相同。分别在第 61,615 和 39,415 步命中，前者由 8856 支持 8932，后者由 880 支持 898。两项都通过本步必要性检查。

表格说明
branches 为各分支汇总。activeGone 为额外要求活跃期不中断时标记集合首次清空的时刻。quiet 为 R 标记非空但所有 R 持有者均不活跃的首个时刻。
work 为 anyR 终点。necessary 表示 p(k−1) ≤ u < p(k)。k 为所有有效活跃支持者数。all_supporters 与 all_support_sites 按编号一一对应。eligible_marked 仅列其中有效的新带标支持者。source 是最近来源，stock 为分支开始时库存，inflow 为外来，reverse 为逆转。token 为本次分支内追踪的资源流水号，original 为初始或进入时状态，entered 为进入时刻，0 表示分支开始时已有。
episodes 记录每一次从无标变为有标，含原始两位及重新获标的材料。episode 在单个分支内编号，round 是同一材料第几次获得标记。lost 为孤立或离场时刻。ancestor=1 表示在该分支首次 anyR 的完整上游图内。
edges 保留全部合格父标记，source 是父标记序号，target 为子标记序号或终点工作。paths 分别给出首次工作的使用者和支持者代表路径。若同时有多个带标父节点，按最小实际材料编号取代表，其余父节点仍在 edges 表中。6 次工作的上游首次获标事件均没有多个带标候选父节点。n_off、n_on 只数获得标记之后、传出或计分之前的状态切换，不计两个端点。activity 保留每次持标期间的激活与失活，passive 为无燃料状态变换，forward 为燃料正反应，reverse 为逆反应。所有坐标按左上角 0 行主序排列。
""",encoding='utf-8-sig')
    print('Verified complete paired trajectories:',len(jobs))
    for name in allrows:
        print(name,len(allrows[name]))
    for r in allrows['branches']:
        print(*(r[k] for k in ['seed','mode','anyR','anyFirstR','activeGone','quiet','lostR','episodes','n_ancestors','n_multi']))


if __name__=='__main__':
    main()

