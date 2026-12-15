"""Finite shared-world survival experiment. No persistence or agent I/O."""
import random
from collections import defaultdict

def run(seed=42, episodes=200, explore=.2):
    if not 1 <= episodes <= 500 or not 0 <= explore <= 1:
        raise ValueError('invalid bounds')
    rng = [random.Random(seed), random.Random(seed+1)]
    q = [defaultdict(lambda: [0.0]*5) for _ in rng]
    moves = [(0,1),(1,0),(0,-1),(-1,0),(0,0)]
    totals = [[],[]]
    for ep in range(episodes):
        pos = [(0,0),(4,4)] if ep%2==0 else [(4,4),(0,0)]
        needs = [[12,12],[12,12]]
        food, water = {(0,4),(4,0)}, {(0,2),(4,2)}
        counts = [[0,0],[0,0]]
        for t in range(40):
            for i in ((t+ep)%2,1-(t+ep)%2):
                if min(needs[i])==0: continue
                def state(): return (pos[i],tuple(v//4 for v in needs[i]))
                s = state(); values=q[i][s]
                a = rng[i].randrange(5) if rng[i].random()<explore else rng[i].choice([j for j,v in enumerate(values) if v==max(values)])
                x,y=pos[i]; dx,dy=moves[a]
                pos[i]=(max(0,min(4,x+dx)),max(0,min(4,y+dy)))
                reward=-.1
                for k, resource in enumerate((food,water)):
                    needs[i][k]=max(0,needs[i][k]-1)
                    if pos[i] in resource:
                        gain=min(6,12-needs[i][k]); needs[i][k]+=gain
                        counts[i][k]+=1; reward+=gain*.5
                dead=min(needs[i])==0
                if dead: reward-=10
                q[i][s][a]+=.3*(reward+(0 if dead or t==39 else .9*max(q[i][state()]))-q[i][s][a])
                assert all(0<=v<=12 for v in needs[i])
            if all(min(n)==0 for n in needs): break
        for i in range(2): totals[i].append((sum(counts[i]),int(min(needs[i])>0)))
    n=min(20,episodes)
    return {name:{'early_survivals':sum(v[1] for v in totals[i][:n]),'late_survivals':sum(v[1] for v in totals[i][-n:]),'late_visits':sum(v[0] for v in totals[i][-n:]),'states':len(q[i])} for i,name in enumerate(('Adam','Eve'))}

if __name__=='__main__': print(run())
