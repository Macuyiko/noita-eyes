from collections import deque
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def canonical(active,n):
    return min(tuple(sorted((v-a)%n for v in active)) for a in active)


def adjacent(active,n):
    return any((a+1)%n in active for a in active)


def move(active,selected,n,reverse=False):
    end = n//2+1
    out = []
    for v in active:
        d = (v-selected)%n
        if reverse:
            target = 3 if d==end else d+1 if 3<=d<end else d
        else:
            target = end if d==3 else d-1 if 3<d<=end else d
        out.append(target)
    return canonical(out,n)


def literal(active,selected,n):
    old = [int(x in active) for x in range(n)]
    rotated = old[selected:]+old[:selected]
    shifted = rotated[1:]+rotated[:1]
    shifted.insert(n//2,shifted.pop(2))
    return canonical([i for i,x in enumerate(shifted) if x],n)


def graph(n,k):
    states = {canonical((0,*rest),n) for rest in combinations(range(1,n),k-1)}
    danger = {state for state in states if adjacent(state,n)}
    distance = dict.fromkeys(danger,0)
    queue = deque(sorted(danger))
    while queue:
        state = queue.popleft()
        for selected in state:
            prev = move(state,selected,n,True)
            assert prev in states
            if prev not in distance:
                distance[prev] = distance[state]+1
                queue.append(prev)
    return states,danger,distance


def main():
    for n in (7,9,11):
        for k in (2,3):
            states,_,_ = graph(n,k)
            for s in states:
                for a in s:
                    t = move(s,a,n)
                    assert t==literal(s,a,n)
                    assert s in {move(t,b,n,True) for b in t}
    corpus = ROOT/"data/corpus.json"
    assert sum(map(len,json.loads(corpus.read_bytes())["full"].values()))==1036
    results = {}
    for k in (2,3,4):
        states,danger,dist = graph(N,k)
        safe = states-dist.keys()
        start = max(dist,key=lambda s:(dist[s],s))
        path = []
        current = start
        while dist[current]:
            selected = next(a for a in current if dist.get(move(current,a,N))==dist[current]-1)
            target = literal(current,selected,N)
            path.append([current,selected,target])
            current = target
        assert adjacent(current,N)
        results[k] = dict(states=len(states),initial_danger=len(danger),safe=len(safe),
                          sample_safe=sorted(safe)[:8],path=path,max_depth=dist[start])
        print(k,len(states),len(danger),len(safe),dist[start],flush=True)
        if not safe:
            break
    paths = (corpus,HERE/"PLAN.md",Path(__file__),
             ROOT/"experiments/coupled_alphabets/run.py")
    hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
    (HERE/"result.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")


if __name__ == "__main__":
    main()
