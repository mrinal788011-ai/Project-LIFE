"""Finite, in-memory learning trial; no persistent world or external I/O."""
import random
from collections import defaultdict

ACTIONS = ((0,1),(1,0),(0,-1),(-1,0))

def trial(seed=42, episodes=200):
    if not 1 <= episodes <= 500:
        raise ValueError('episodes must be 1..500')
    results = {}
    for name, offset in [('Adam',0),('Eve',1)]:
        rng = random.Random(seed + offset)
        q = defaultdict(lambda: [0.0]*4)
        scores = []
        for ep in range(episodes):
            pos = (0,0)
            total = 0
            for step in range(40):
                a = rng.randrange(4) if rng.random()<0.2 else rng.choice([i for i,v in enumerate(q[pos]) if v==max(q[pos])])
                dx,dy = ACTIONS[a]
                nxt = (max(0,min(4,pos[0]+dx)),max(0,min(4,pos[1]+dy)))
                done = nxt == (4,4)
                reward = 10 if done else (-3 if nxt == (2,2) else -1)
                q[pos][a] += .3*(reward + (0 if done else .9*max(q[nxt])) - q[pos][a])
                total += reward
                pos = nxt
                if done: break
            scores.append(total)
        results[name] = {'first_20_mean':sum(scores[:20])/min(20,episodes),'last_20_mean':sum(scores[-20:])/min(20,episodes),'states':len(q)}
    return results

if __name__ == '__main__':
    print(trial())
