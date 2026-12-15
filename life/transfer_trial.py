"""Frozen-policy transfer test; bounded, no agent I/O."""
import random
from collections import defaultdict
MOVES=((0,1),(1,0),(0,-1),(-1,0),(0,0))
TRAIN=(((0,4),(4,0)),((0,2),(4,2)))
TEST=(((0,0),(4,4)),((2,0),(2,4)))
def experiment(seed=42, episodes=300, relative=False):
    if not 1<=episodes<=500: raise ValueError('episode bound')
    rng=random.Random(seed)
    q=defaultdict(lambda:[0.0]*5)
    def episode(layout, learn, start, random_policy=False):
        p=start; needs=[12,12]
        def state():
            if not relative: return (p,tuple(v//4 for v in needs))
            offsets=tuple(tuple(c-d for c,d in zip(min(sites,key=lambda s:(sum(abs(a-b) for a,b in zip(s,p)),s)),p)) for sites in layout)
            return (offsets,tuple(v//4 for v in needs))
        for t in range(40):
            s=state(); v=q.get(s,[0.0]*5)
            a=rng.randrange(5) if random_policy or (learn and rng.random()<.2) else rng.choice([i for i,x in enumerate(v) if x==max(v)])
            p=tuple(max(0,min(4,x+d)) for x,d in zip(p,MOVES[a]))
            reward=-.1
            for k,sites in enumerate(layout):
                needs[k]=max(0,needs[k]-1)
                if p in sites:
                    gain=min(6,12-needs[k]); needs[k]+=gain; reward+=gain*.5
            dead=min(needs)==0
            if dead: reward-=10
            if learn: q[s][a]+=.3*(reward+(0 if dead or t==39 else .9*max(q.get(state(),[0.0]*5)))-q[s][a])
            if dead: return 0
        return 1
    starts=((0,0),(4,4),(0,4),(4,0))
    for i in range(episodes): episode(TRAIN,True,starts[i%4])
    snapshot={k:tuple(v) for k,v in q.items()}
    results={}
    for name,layout,baseline in [('familiar',TRAIN,False),('unseen',TEST,False),('random_unseen',TEST,True)]:
        rng.seed(seed+10000)
        results[name]=sum(episode(layout,False,starts[i%4],baseline) for i in range(40))
    assert snapshot=={k:tuple(v) for k,v in q.items()}
    return results
if __name__=='__main__':
    for relative in (False,True):
        print(relative,[experiment(s,relative=relative) for s in range(10)])
