"""Necessary orbit constraints for a constant-shuffle interval, inclusive at both ends."""
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from random import Random

here = Path(__file__).parent
corpus = here.parent / "data/corpus.json"
policy = here / "clock_packet_joint.json"
rows = json.loads(corpus.read_bytes())["full"]
weak = json.loads(policy.read_bytes())["results"]["weak"]["edges"]


def examiner(data, ties):
    @lru_cache(None)
    def conflict(lo, hi):
        graph = defaultdict(list)
        for n,i,m,j in ties:
            if lo <= min(i,j) and max(i,j) <= hi:
                a,b = (n,data[n][i]),(m,data[m][j])
                graph[a].append((b,i-j))
                graph[b].append((a,j-i))
        visited = set()
        for root in graph:
            if root in visited:
                continue
            phase = {root:0}
            stack = [root]
            closure = []
            while stack:
                a = stack.pop()
                for b,d in graph[a]:
                    v = phase[a]+d
                    if b in phase:
                        closure.append(v-phase[b])
                    else:
                        phase[b] = v
                        stack.append(b)
            visited.update(phase)
            times = {i+d for (n,c),d in phase.items()
                     for i in range(lo,min(hi+1,len(data[n]))) if data[n][i]==c}
            distinct = [x-y for (n,c),x in phase.items() for (m,e),y in phase.items()
                        if n==m and c<e]
            for period in range(1,84):
                if any(x%period for x in closure) or any(x%period==0 for x in distinct):
                    continue
                residues = {t%period for t in times}
                if all((t+1)%period not in residues for t in residues):
                    break
            else:
                return dict(cards=[[*k,v] for k,v in phase.items()],times=sorted(times))
        return None
    return conflict


def scan(data, ties):
    end = max(map(len,data.values()))-1
    conflict = examiner(data,ties)
    surviving = [s for s in range(1,end+1)
                 if conflict(1,s) is None and conflict(s,end) is None]
    # Greedy longest prefix minimizes interval count for a hereditary condition.
    start = 1
    partition = [start]
    while start<end:
        stop = next((t-1 for t in range(start+1,end+1) if conflict(start,t)),end)
        assert stop>start
        partition.append(stop)
        start = stop
    return dict(switches=surviving,partition=partition,first_conflict=(
        conflict(1,partition[1]+1) if partition[1]<end else None))


def plant():
    rng = Random(1985)
    heads = list(range(37))
    moves = []
    for _ in range(2):
        targets = rng.sample(range(37,83),37)
        rest = sorted(set(range(83))-set(targets))
        rng.shuffle(rest)
        moves.append(targets+rest)
    data = {}
    pt = {}
    for n,row in rows.items():
        deck = rng.sample(range(83),83)
        data[n] = [row[0]]
        pt[n] = [None]
        for t in range(1,len(row)):
            h = heads[(3*t)%37] if t%3 else rng.choice(heads)
            pt[n].append(h)
            data[n].append(deck[h])
            move = moves[int(t>=78)]
            deck = [deck[j] for j in sorted(range(83),key=move.__getitem__)]
    ties = [[n,i,m,j] for n,i,m,j in weak if pt[n][i]==pt[m][j]]
    for n,i,m,j in weak:
        hit = next((k for k in range(max(1,j-20),min(len(pt[m]),j+21))
                    if pt[n][i]==pt[m][k]),None)
        if hit is not None:
            ties.append([n,i,m,hit])
    r = scan(data,ties)
    assert 78 in r["switches"]
    return dict(true_switch=78,ties=len(ties),survivors=len(r["switches"]))


if __name__=="__main__":
    withheld = [e for e in weak if e not in [["E4",73,"E5",74],["E4",77,"E5",78]]]
    assert len(withheld)==35
    results = {label:scan(rows,edges) for label,edges in [("without_two",withheld),("all",weak)]}
    out = dict(results=results,plant=plant(),coordinates="Raw zero-based inclusive constant-move intervals, overlapping at switch read; all body cells available, retrospective; necessary only.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (corpus,policy,Path(__file__))})
    print(out)
    Path(__file__).with_suffix(".json").write_text(json.dumps(out,indent=2))
