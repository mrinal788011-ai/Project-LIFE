"""Bounded shared-world experiment, no persistence or external agent I/O."""
import random
from collections import defaultdict

def observation(position, food, local):
    if local:
        x, y = position
        visible = ((fx, fy) for fx, fy in food if abs(fx-x) + abs(fy-y) <= 1)
        return position, tuple(sorted(visible))
    return position, tuple(sorted(food))


def food_layout(seed=None):
    if seed is None:
        return {(0, 4), (4, 0), (2, 2)}
    cells = [(x, y) for x in range(5) for y in range(5)
             if (x, y) not in ((0, 0), (4, 4))]
    return set(random.Random(seed).sample(cells, 3))


def forage(state, moves, rng):
    (x, y), visible = state
    legal = []
    targets = []
    for action, (dx, dy) in enumerate(moves):
        cell = (x + dx, y + dy)
        if 0 <= cell[0] < 5 and 0 <= cell[1] < 5:
            legal.append(action)
            if cell in visible:
                targets.append(action)
    return rng.choice(targets or legal)


def run(seed=42, episodes=100, *, local=False, layout_seed=None, scripted=False, evaluation_layout=None, training_layouts=1):
    if not 1 <= episodes <= 500:
        raise ValueError("episodes out of bounds")
    rng = [random.Random(seed), random.Random(seed+1)]
    q = [defaultdict(lambda: [0.0]*4) for _ in rng]
    moves = [(0,1),(1,0),(0,-1),(-1,0)]
    totals = [[],[]]
    if not 1 <= training_layouts <= min(32, episodes):
        raise ValueError('training layout count exceeds bounds')
    if training_layouts > 1 and layout_seed is None:
        raise ValueError('multiple training layouts require a starting seed')
    layouts = [food_layout(layout_seed)]
    if training_layouts > 1:
        layouts.extend(food_layout(layout_seed + i) for i in range(1, training_layouts))
    held_out = evaluation_layout is not None
    if held_out and food_layout(evaluation_layout) in layouts:
        raise ValueError("evaluation layout must differ from training layout")
    for ep in range(episodes + (10 if held_out else 0)):
        frozen = ep >= episodes
        if ep == episodes:
            initial_food = food_layout(evaluation_layout)
            totals = [[], []]
            rng = [random.Random(seed), random.Random(seed+1)]
        pos = [(0,0),(4,4)]
        food = (initial_food if frozen else layouts[ep % training_layouts]).copy()
        gathered = [0,0]
        for t in range(40):
            for i in (t%2,1-t%2):
                state = observation(pos[i], food, local or scripted)
                if scripted:
                    a = forage(state, moves, rng[i])
                elif frozen:
                    values = q[i].get(state, (0.0,) * 4)
                    a = rng[i].choice([j for j, value in enumerate(values) if value == max(values)])
                else:
                    a = rng[i].randrange(4) if rng[i].random()<.2 else rng[i].choice([j for j,v in enumerate(q[i][state]) if v==max(q[i][state])])
                x,y = pos[i]; dx,dy = moves[a]
                pos[i] = (max(0,min(4,x+dx)),max(0,min(4,y+dy)))
                hit = pos[i] in food
                if hit:
                    food.remove(pos[i]); gathered[i]+=1
                if not scripted and not frozen:
                    nxt = observation(pos[i], food, local)
                    reward = 5 if hit else -.1
                    terminal = not food or t==39
                    q[i][state][a] += .3*(reward+(0 if terminal else .9*max(q[i][nxt]))-q[i][state][a])
                if not food: break
            if not food: break
        assert sum(gathered)<=3
        for i in range(2): totals[i].append(gathered[i])
    return {name: {"early":sum(totals[i][:10]),"late":sum(totals[i][-10:]),"states":len(q[i])} for i,name in enumerate(("Adam","Eve"))}

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="observe food within one grid move")
    parser.add_argument("--layout-seed", type=int, help="place three food items on a reproducible map")
    parser.add_argument("--scripted", action="store_true", help="move to adjacent food or explore a legal neighbor")
    parser.add_argument("--evaluation-layout", type=int, help="report ten frozen episodes on a different layout")
    parser.add_argument('--training-layouts', type=int, default=1, help='cycle through consecutive training layout seeds')
    args = parser.parse_args()
    print(run(local=args.local, layout_seed=args.layout_seed, scripted=args.scripted,
              evaluation_layout=args.evaluation_layout, training_layouts=args.training_layouts))
