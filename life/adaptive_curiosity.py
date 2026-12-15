import random
from collections import Counter, defaultdict
MOVES=((0,1),(1,0),(0,-1),(-1,0))
def trial(seed, mode, episodes=100):
    if not 1<=episodes<=500 or mode not in ('none','constant','gated'): raise ValueError('bounds')
    rng=random.Random(seed); q=defaultdict(lambda:[0.]*4); visits=Counter(); coverage=[]; survival=[]
    for ep in range(episodes):
        p=(0,0); energy=12; seen={p}; alive=True
        for t in range(40):
            s=(p,energy//4); v=q[s]
            a=rng.randrange(4) if rng.random()<.2 else rng.choice([i for i,x in enumerate(v) if x==max(v)])
            p=tuple(max(0,min(4,x+d)) for x,d in zip(p,MOVES[a])); seen.add(p)
            energy-=1; reward=-.1
            if p in ((0,4),(4,0)): energy=min(12,energy+6); reward+=2
            visits[p]+=1
            beta=0 if mode=='none' else 1 if mode=='constant' else max(0,(energy-6)/6)
            bonus=beta/(visits[p]**.5); alive=energy>0
            if not alive: reward-=10
            q[s][a]+=.3*(reward+bonus+(0 if not alive or t==39 else .9*max(q[p,energy//4]))-q[s][a])
            if not alive: break
        coverage.append(len(seen)); survival.append(int(alive))
    return sum(coverage)/episodes,sum(survival)/episodes,len(visits)
if __name__=='__main__':
    for mode in ('none','constant','gated'):
        r=[trial(s,mode) for s in range(20)]
        assert r==[trial(s,mode) for s in range(20)]
        print(mode,[round(sum(x[i] for x in r)/len(r),4) for i in range(3)])
