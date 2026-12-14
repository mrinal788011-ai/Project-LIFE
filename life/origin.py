"""CPU-only two-agent contextual bandit: learn object affordances."""
import random
from collections import defaultdict, deque

ACTIONS = ('eat', 'inspect', 'avoid')
# World rules, not agent knowledge. Features are observable.
WORLD = {'fruit': (1,0), 'stone': (0,0), 'thorn': (0,1)}
REWARD = {(1,0): (2,0,0), (0,0): (-1,1,0), (0,1): (-2,-1,1)}

class Agent:
    def __init__(self, name, seed):
        self.name = name
        self.rng = random.Random(seed)
        self.values = defaultdict(lambda: [0.0]*3)
        self.counts = defaultdict(lambda: [0]*3)
        self.memory = deque(maxlen=256)
    def choose(self, features, explore=True):
        if explore and self.rng.random() < .2:
            return self.rng.randrange(3)
        scores = self.values[features]
        return self.rng.choice([i for i,v in enumerate(scores) if v == max(scores)])
    def learn(self, features, action, reward, source):
        self.counts[features][action] += 1
        n = self.counts[features][action]
        self.values[features][action] += (reward-self.values[features][action])/n
        self.memory.append((features,ACTIONS[action],reward,source))

def run(seed=42, steps=600):
    if not 0 <= steps <= 100000:
        raise ValueError('steps must be between 0 and 100000')
    rng = random.Random(seed)
    agents = [Agent('Adam',seed),Agent('Eve',seed+1)]
    for agent in agents:
        # One guided demonstration; other affordances are not taught.
        agent.learn((1,0),0,2,'teacher')
    for _ in range(steps):
        for agent in agents:
            f = rng.choice(tuple(WORLD.values()))
            a = agent.choose(f)
            agent.learn(f,a,REWARD[f][a],'experience')
    # New object names with familiar observable features: limited transfer test.
    return {agent.name: {name:ACTIONS[agent.choose(f,False)] for name,f in [('berry',(1,0)),('pebble',(0,0)),('cactus',(0,1))]} for agent in agents}

if __name__ == '__main__':
    import argparse, json
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=42); p.add_argument('--steps',type=int,default=600)
    args=p.parse_args(); print(json.dumps(run(args.seed,args.steps),indent=2))
