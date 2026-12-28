"""Learning Before Learning | an artificial four-cue world. Pure Python, no optimizer."""
import math
import random
from statistics import mean

# GEN counts populations, including the founders. Generation 1 has no parents.
N, GEN, ROUNDS = 40, 60, 6
MODES = ('tides', 'stable', 'drift')
# Every row has two nutritious kinds. Neighbouring rows are opposite.
MAPS = ((1,1,-1,-1), (-1,-1,1,1), (1,-1,1,-1),
        (-1,1,-1,1), (1,-1,-1,1), (-1,1,1,-1))
DEFAULT = 241224
SEEDS = tuple(range(73501, 73525))
ALGAE = ('青环', '金芒', '紫羽', '绯珠')


def tape(rng):
    """Each round contains each cue once. Random coins are independent of feedback."""
    seq = []
    for _ in range(ROUNDS):
        order = list(range(4))
        rng.shuffle(order)
        seq.extend((i, round(rng.random(), 9)) for i in order)
    return seq


def update(old, reward, gene):
    """Only the active synapse changes. Genes encode the four coefficients."""
    a,b,c,d = gene[4:]
    return max(-5., min(5., old + a + b*old + c*reward + d*old*reward))


def life(gene, plan, food, mode='live', reverse=False, record=False):
    # The score is correct eat/avoid decisions. A skip gives no information to the agent.
    w = list(gene[:4])
    first = end = right = 0
    rows = []
    a,b,c,d = gene[4:]
    for t,(i,coin) in enumerate(plan):
        v = w[i]
        prob = 1/(1+math.exp(-v))
        eat = coin < prob
        answer = -food[i] if reverse and t>=12 else food[i]
        reward = answer if eat else 0
        ok = eat == (answer>0)
        right += ok
        if t<4: first += ok
        if t>=20: end += ok
        if mode != 'frozen':
            y = 0 if mode=='silent' else reward
            # Equivalent to update(), inlined for the batched CPU runs.
            z = v + a + b*v + c*y + d*v*y
            w[i] = -5. if z < -5. else 5. if z>5. else z
        if record:
            rows.append(dict(step=t+1, cue=i, before=v, prob=prob, eat=eat,
                             reward=reward, correct=ok, after=w[i]))
    if record:
        return rows
    return right,first,end


def mutate(g, rng):
    # Mutate initial synapses more gently than the weight of a direct reward signal.
    widths = (.42,.42,.42,.42,.24,.13,.55,.17)
    bounds = (4.,4.,4.,4.,2.,1.,5.,1.5)
    out=[]
    for x,sd,cap in zip(g,widths,bounds):
        if rng.random()<.38:
            x = max(-cap,min(cap,x+rng.gauss(0,sd)))
        out.append(round(x,6))
    return tuple(out)


def histories(seed, mode):
    """Only birth genes and ancestry pass to offspring. Each season includes two copies."""
    assert mode in MODES
    init=random.Random(11*seed+1)
    env=random.Random(11*seed+2)
    change=random.Random(11*seed+3)
    pick=random.Random(11*seed+4)
    lottery=random.Random(11*seed+5)
    pop=[tuple(round(init.uniform(-1.,1.),6) for _ in range(4))+(0.,)*4 for _ in range(N)]
    parents=[-1]*N
    roots=list(range(N))
    for k in range(1,GEN+1):
        # Two complementary assignments during training, or two copies of the fixed map.
        pair = 2*env.randrange(3)
        maps = [0,0] if mode=='stable' else [pair,pair+1]
        plans = tape(env),tape(env)
        scores=[sum(life(g,pl,MAPS[m])[0] for m,pl in zip(maps,plans)) for g in pop]
        yield dict(generation=k, genes=pop, parents=parents, roots=roots, fitness=scores, maps=maps)
        if k==GEN:break
        # A random permutation breaks ties. Drift uses the very same sampling intensity.
        rank=list(range(N))
        lottery.shuffle(rank)
        if mode!='drift':
            rank.sort(key=lambda j:scores[j],reverse=True)
        keep=rank[:N//5]
        parents=keep+[pick.choice(keep) for _ in range(N-len(keep))]
        pop=[pop[j] if n<len(keep) else mutate(pop[j],change) for n,j in enumerate(parents)]
        roots=[roots[j] for j in parents]


def testing(seed, repeats=1):
    """Separate stream. Same order and coins for the two opposite diets in every pair."""
    rng=random.Random(11*seed+6)
    pairs=[]
    for _ in range(repeats):
        for j in range(0,6,2):
            pl=tape(rng)
            pairs.extend([(pl,MAPS[j]),(pl,MAPS[j+1])])
    return pairs


def score(pop, trials, mode='live', reverse=False):
    count=len(pop)*len(trials)
    all_ok = first = end = 0
    for g in pop:
        for pl,food in trials:
            a,b,c=life(g,pl,food,mode,reverse)
            all_ok+=a; first+=b; end+=c
    return dict(accuracy=all_ok/(24*count),first=first/(4*count),last=end/(4*count))


def run(seed):
    trials=testing(seed)
    out={'seed':seed, 'algae':ALGAE, 'maps':MAPS,
         'tapes':[trials[i][0] for i in (0,2,4)], 'runs':{}}
    for key in MODES:
        track=[]
        for state in histories(seed,key):
            pop=state['genes']
            state['score']=score(pop,trials)
            # Balanced opposite pairs have exactly 50% pooled accuracy when frozen.
            state['families']=len(set(state['roots']))
            state['reward_weight']=round(mean(g[6] for g in pop),6)
            track.append(state)
        out['runs'][key]=track
    return out
