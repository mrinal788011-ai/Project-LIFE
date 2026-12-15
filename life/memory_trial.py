"""Bounded episodic recall ablation; independent agent replicas."""
import random
from collections import deque

def trial(seed, recall, episodes=100):
    if not 1 <= episodes <= 500: raise ValueError('episode bound')
    rng=random.Random(seed); memory=deque(maxlen=64); scores=[]
    for t in range(episodes):
        cue=rng.randrange(4)
        # Stable but initially unknown cue/action relationship.
        matches=[e for e in memory if e[1]==cue]
        successful=[e for e in matches if e[3]>0]
        action=rng.choice(successful)[2] if recall and successful and rng.random()>=.2 else rng.randrange(4)
        reward=int(action==(cue+seed)%4)
        memory.append((t,cue,action,reward))
        scores.append(reward)
    assert len(memory)<=64
    return sum(scores)/episodes

if __name__=='__main__':
    for recall in (False,True):
        results=[trial(s,recall) for s in range(20)]
        assert results==[trial(s,recall) for s in range(20)]
        print(recall,sum(results)/20)
