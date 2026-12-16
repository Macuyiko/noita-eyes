"""Reconstruct slot matchings and verify every saved full trigger tree."""

import json
from collections import defaultdict, deque
from functools import lru_cache
from itertools import permutations
from pathlib import Path

from run import CORPUS, HERE, PLANTS, PRIOR, ROOT, digest, probe
from tied import SOURCES, ties


def inject(domains):
    positions = {}
    for c in sorted(domains,key=lambda c: len(domains[c])):
        parent = {c:None}
        queue = [c]
        for x in queue:
            free = domains[x] - positions.keys()
            if free:
                slot = min(free)
                while slot is not None:
                    positions[slot] = x
                    slot,x = parent[x] or (None,None)
                break
            for slot in sorted(domains[x]):
                found = positions[slot]
                if found not in parent:
                    parent[found] = slot,x
                    queue.append(found)
        else:
            return None
    return positions


def entrant_support(domains,entrant,n):
    occupied = inject({c:d for c,d in domains.items() if c != entrant})
    assert occupied is not None
    reverse = defaultdict(set)
    for slot,card in occupied.items():
        for alternative in domains[card]:
            reverse[alternative].add(slot)
    free = set(range(n)) - occupied.keys()
    queue = deque(free)
    while queue:
        source = queue.popleft()
        revived = reverse[source]-free
        free.update(revived)
        queue.extend(revived)
    return free & domains[entrant]


def verify_tree(rows,out,witness,conditions):
    n,k,s = (out[h] for h in ("n","k","s"))
    d,mask,events = witness
    flags = defaultdict(int)
    for t,panels in events:
        assert not flags[t] & panels
        assert all(t < len(row) for p,row in enumerate(rows) if panels>>p&1)
        flags[t] |= panels
    for pair,stop in conditions:
        assert all((flags[t] & pair).bit_count() in (0,2) for t in range(1,stop))
    histories = {}
    start = {():{}}
    entrants = {}
    for p,row in enumerate(rows):
        history = ()
        trace = []
        for t,c in enumerate(row[1:],1):
            trace.append(history)
            phase = (t-1-(history[-1] if history else 0))*s
            zero = bool(flags[t] >> p & 1)
            places = {(h+phase)%n for h in ((0,) if zero else range(1,k))}
            f = start[history]
            f[c] = f.get(c,places) & places
            if zero:
                history = (*history,t)
                assert entrants.setdefault(history,c) == c
                start.setdefault(history,{c:set(range(k,n))})
        histories[p] = trace
    feasible = set(range(k,n))
    decks = {}
    for h,domains in start.items():
        want = domains
        if h:
            card = entrants[h]
            support = entrant_support(domains,card,n)
            feasible &= support
            want = domains | {card: domains[card] & {d}}
        assigned = inject(want)
        assert assigned is not None
        others = iter(sorted(set(range(n)).difference(assigned.values())))
        decks[h] = [assigned[x] if x in assigned else next(others) for x in range(n)]
    assert d in feasible and sum(1<<a for a in feasible) == mask
    for p,row in enumerate(rows):
        q = decks[()].copy()
        for t,c in enumerate(row[1:],1):
            h = q.index(c)
            flag = flags[t] >> p & 1
            assert (h == 0) == bool(flag) and h < k
            q = decks[(*histories[p][t-1],t)].copy() if flag else q[s:]+q[:s]
    return len(start),sum(len(r)-1 for r in rows)


def verify_result(rows,out,conditions=()):
    merged = frames = cells = 0
    for w in out["witnesses"]:
        f,c = verify_tree(rows,out,w,conditions)
        frames += f
        cells += c
        merged |= w[1]
    assert merged == out["possible"]
    assert out["possible"] | out["failed"] | out["unknown"] == out["admitted"]
    assert not out["possible"] & out["failed"] and not out["possible"] & out["unknown"]
    assert not out["failed"] & out["unknown"]
    return frames,cells,len(out["witnesses"])


def literal(rows,n,k,s,d):
    decks = list(permutations(range(n)))
    reset = {c:[deck for deck in decks if deck[d] == c] for c in range(n)}

    @lru_cache(maxsize=None)
    def playback(group,t,deck):
        live = [p for p in group if t < len(rows[p])]
        if not live:
            return True
        ordinary,active = [],[]
        for p in live:
            head = deck.index(rows[p][t])
            if head >= k:
                return False
            (ordinary if head else active).append(p)
        if ordinary and not playback(tuple(ordinary),t+1,deck[s:]+deck[:s]):
            return False
        return not active or any(playback(tuple(active),t+1,new) for new in reset[deck[0]])

    verdict = any(playback(tuple(range(len(rows))),1,q) for q in decks)
    return verdict,playback.cache_info().currsize


def miniature(source):
    decisions = states = yes = no = 0
    for i,fixture in enumerate(source["tiny"]):
        original = fixture["rows"]
        n,k,s = (fixture[h] for h in ("n","k","s"))
        changed = [r.copy() for r in original]
        # Two conflicting mandatory triggers in one common starting frame.
        changed[0][1:3]=[0,1]
        changed[1][1:3]=[1,0]
        for rows in (original,changed):
            for d in range(k,n):
                exact,steps = literal(rows,n,k,s,d)
                for echo in (True,False):
                    got = probe(rows,n,k,s,list(range(k,n)),preferred=d,use_echo=echo)
                    assert not got["unknown"]
                    assert bool(got["possible"] >> d & 1) == exact
                if exact:
                    yes += 1
                else:
                    no += 1
                decisions += 1
                states += steps
    assert yes and no
    return dict(decisions=decisions,states=states,positive=yes,negative=no)


def main():
    base = HERE/"result.json"
    tied = HERE/"tied.json"
    docs = [json.loads(f.read_bytes()) for f in (base,tied)]
    for doc in docs:
        assert all(digest(ROOT/p) == h for p,h in doc["hashes"].items())
    raw = json.loads(CORPUS.read_bytes())
    names = raw["names"]
    rows = [raw["full"][p] for p in names]
    assert sum(map(len,rows)) == 1036
    prior = json.loads(PRIOR.read_bytes())["target"]
    totals = {}
    audits = []
    for i,doc in enumerate(docs):
        policies = ties(names) if i else ()
        group = {}
        for k,pool in doc["target"].items():
            assert set(pool) == set(prior[k])
            counts = [0,0,0]
            census = defaultdict(int)
            for s,out in pool.items():
                older = prior[k][s]
                expected = older["landings"] if i else set.intersection(*(set(older["panels"][p]["slots"]) for p in names))
                assert out["admitted"] == sum(1<<d for d in expected)
                for j,count in enumerate(verify_result(rows,out,policies)):
                    counts[j] += count
                for label in ("admitted","possible","failed","unknown"):
                    census[label] += out[label].bit_count()
            group[k] = dict(census,frames=counts[0],cells=counts[1],witnesses=counts[2])
        totals["tied" if i else "plain"] = group
    plants = json.loads(PLANTS.read_bytes())
    for f,out in zip(plants["plants"],docs[0]["controls"],strict=True):
        assert out["possible"] >> f["g"].index(0) & 1
        audits.append(verify_result(f["rows"],out))
    for p,out in zip(SOURCES,docs[1]["controls"],strict=True):
        fixture = json.loads(p.read_bytes())
        assert out["possible"] >> fixture["updates"][1].index(0) & 1
        audits.append(verify_result([[0]+fixture["ciphertext"][p] for p in names],out,ties(names)))
    receipt = dict(status="PASS",auditor=digest(Path(__file__)),result=digest(base),tied=digest(tied),
                   mini=miniature(plants),totals=totals,controls=audits)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt,flush=True)


if __name__ == "__main__":
    main()
