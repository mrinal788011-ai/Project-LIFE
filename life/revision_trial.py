"""Bounded knowledge revision benchmark, independent replicas."""
import random
from collections import deque

def trial(seed, mode):
    rng=random.Random(seed); memory=deque(maxlen=64); q=[[0.0]*4 for _ in range(4)]; scores=[]
    for t in range(200):
        cue=rng.randrange(4)
        if rng.random()<.2: action=rng.randrange(4)
        elif mode=='q': action=rng.choice([a for a in range(4) if q[cue][a]==max(q[cue])])
        else:
            records=[e for e in memory if e[0]==cue]
            if mode=='recent': records=records[-8:]
            values=[sum(e[2] for e in records if e[1]==a) / max(1,sum(e[1]==a for e in records)) for a in range(4)]
            action=rng.choice([a for a in range(4) if values[a]==max(values)])
        reward=int(action==(cue+seed+(t>=100))%4)
        memory.append((cue,action,reward)); q[cue][action]+=.3*(reward-q[cue][action]); scores.append(reward)
    assert len(memory)<=64
    return [sum(scores[a:b])/(b-a) for a,b in [(80,100),(100,120),(180,200)]]

if __name__=='__main__':
    for mode in ('recall','recent','q'):
        rows=[trial(s,mode) for s in range(20)]
        assert rows==[trial(s,mode) for s in range(20)]
        print(mode,[round(sum(r[i] for r in rows)/20,4) for i in range(3)])
