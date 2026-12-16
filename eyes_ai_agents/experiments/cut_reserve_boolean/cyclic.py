from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N,K,WIDTH,CAP = 83,39,14,20_000


def edges(rows):
    prefixes = sorted({tuple(row[:i]) for row in rows for i in range(1,WIDTH+1)},
                      key=lambda p:(len(p),p))
    ids = {prefix:i for i,prefix in enumerate([()]+prefixes)}
    return [(ids[p[:-1]],ids[p],p[-1],len(p)) for p in prefixes]


def search(forks,deck,shift,position_transport=False):
    children = [[] for _ in range(1+len(forks))]
    for parent,child,eye,_ in forks:
        children[parent].append((child,eye))
    immediate = [[eye for _,eye in children[node]] for node in range(len(children))]
    following = [{eye for child,_ in children[node] for _,eye in children[child]}
                 for node in range(len(children))]
    layouts = [None]*(1+len(forks))
    layouts[0] = [deck.index(card) for card in range(N)] if position_transport else deck
    classes = [-1]*K
    visits = depth = 0

    def visit(i):
        nonlocal visits,depth
        visits += 1
        if i==len(forks):
            depth = forks[-1][3]
            return True
        parent,child,eye,level = forks[i]
        depth = max(depth,level-1)
        layout = layouts[parent]
        head = layout[eye] if position_transport else layout.index(eye)
        if head>=K:
            return False
        old = classes[head]
        for bit in (0,1) if old<0 else (old,):
            if visits>=CAP:
                break
            classes[head] = bit
            if position_transport:
                cut = [(p+shift)%N for p in layout]
                layouts[child] = [N+K-1-p if bit and p>=K else p for p in cut]
            else:
                cut = layout[-shift:]+layout[:-shift]
                layouts[child] = cut[:K]+cut[K:][::-1] if bit else cut
            state = layouts[child]
            locate = state.__getitem__ if position_transport else state.index
            if any(locate(x)>=K for x in immediate[child]):
                continue
            if any((locate(x)+shift)%N>=K for x in following[child]):
                continue
            if visit(i+1):
                return True
        classes[head] = old
        return False

    found = visit(0)
    return ("SAT" if found else "UNKNOWN" if visits>=CAP else "UNSAT",depth)


def plants(deck):
    rng = Random(56183)
    classes = [rng.randrange(2) for _ in range(K)]
    for shift in (39,40,41):
        stem = [rng.randrange(K) for _ in range(10)]
        rows = []
        for _ in range(9):
            layout = deck.copy()
            row = []
            for head in stem+[rng.randrange(K) for _ in range(WIDTH-len(stem))]:
                row.append(layout[head])
                layout = layout[-shift:]+layout[:-shift]
                if classes[head]:
                    layout[K:] = reversed(layout[K:])
            rows.append(row)
        for engine in (False,True):
            status = search(edges(rows),deck,shift,engine)
            assert status==("SAT",WIDTH),(shift,status)
    return sha256(bytes(deck+classes)).hexdigest()


source = ROOT/"data/corpus.json"
wand = ROOT/"experiments/launch_wand_order/result.json"
rankings = {tuple(view["ranks"]) for pair in json.loads(wand.read_bytes())["members"].values()
            for view in pair}
assert len(rankings)==1
ranks = list(rankings.pop())
assert sorted(ranks)==list(range(N))
inverse = [ranks.index(i) for i in range(N)]
plant_hash = plants(ranks[13:]+ranks[:13])
raw = json.loads(source.read_bytes())["full"]
assert sum(map(len,raw.values()))==1036
results = {}
for first in (0,1):
    forks = edges([row[first:] for row in raw.values()])
    for name,order in (("numeric",list(range(N))),("ranks",ranks),("inverse",inverse)):
        counts = Counter()
        maxima = Counter()
        for orientation,cycle in ((0,order),(1,order[::-1])):
            for rotation in range(N):
                deck = cycle[rotation:]+cycle[:rotation]
                for shift in (39,40,41):
                    status,_ = search(forks,deck,shift)
                    assert status==search(forks,deck,shift,True)[0]
                    counts[status] += 1
                    if status=="UNKNOWN":
                        continue
                    lo,hi = 0,WIDTH+1 if status=="SAT" else WIDTH
                    while hi-lo>1:
                        mid = (lo+hi)//2
                        prefix = [edge for edge in forks if edge[3]<=mid]
                        shorter,_ = search(prefix,deck,shift)
                        assert shorter==search(prefix,deck,shift,True)[0]!="UNKNOWN"
                        if shorter=="SAT":
                            lo = mid
                        else:
                            hi = mid
                    maxima[lo] += 1
        assert sum(counts.values())==498
        results[f"{first},{name}"] = dict(counts=counts,depths=maxima)
        print(first,name,dict(counts),dict(sorted(maxima.items())),flush=True)
paths = (source,wand,HERE/"CYCLIC_PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"cyclic_result.json").write_text(json.dumps(dict(results=results,hashes=hashes,
    plant_hash=plant_hash),indent=2)+"\n")
