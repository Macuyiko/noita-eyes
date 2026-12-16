import itertools
import json
import random
import time

from color import replay
from run import HERE, LABELS, POLICY, inputs, read, sha


ALL = (1 << len(LABELS))-1
BIT = tuple(1 << i for i in LABELS)


class Support:
    def __init__(self,maps):
        self.forward = [0]*len(LABELS)
        self.backward = [0]*len(LABELS)
        self.opposite = [0]*len(LABELS)
        self.fixed = 0
        for p in maps:
            self.push(p)

    def push(self,p):
        for a,b in p.items():
            assert not ((self.forward[a]|self.opposite[a])&BIT[b])
            self.forward[a] |= BIT[b]
            self.backward[b] |= BIT[a]
        for a,b in p.items():
            if a==b:
                self.fixed |= BIT[a]
            elif (c := p[b])!=a:
                assert not ((self.forward[a]|self.backward[a])&BIT[c])
                self.opposite[a] |= BIT[c]
            else:
                assert not self.fixed&BIT[a]


def iter_bits(mask):
    while mask:
        item = mask & -mask
        yield item.bit_length()-1
        mask ^= item


def fill_one(missing,support,rng,deadline):
    rank = rng.sample(LABELS,len(LABELS))
    out = [ALL & ~(support.forward[a]|support.opposite[a]|BIT[a]) for a in LABELS]
    incoming = [ALL & ~(support.backward[a]|support.opposite[a]|BIT[a]) for a in LABELS]
    diagonal = [ALL & ~(support.forward[a]|support.backward[a]|BIT[a]) for a in LABELS]
    exhausted = set()
    nodes = 0

    def visit(mask):
        nonlocal nodes
        if not mask:
            return []
        if mask in exhausted or nodes>=20000 or time.monotonic()>=deadline:
            return None
        nodes += 1
        people = list(iter_bits(mask))
        a = min(people,key=lambda a:(
            (out[a]&mask).bit_count()*(incoming[a]&mask).bit_count()*(diagonal[a]&mask).bit_count(),
            rank[a]))
        placements = 0
        opposites = diagonal[a]&mask
        for c in sorted(iter_bits(opposites),key=lambda c:(
                not bool(support.opposite[a]&BIT[c]),rank[c])):
            seconds = out[a]&incoming[c]&mask&~BIT[c]
            for b in sorted(iter_bits(seconds),key=rank.__getitem__):
                fourth = diagonal[b]&out[c]&incoming[a]&mask&~(BIT[a]|BIT[b]|BIT[c])
                for d in sorted(iter_bits(fourth),key=lambda d:(
                        not bool(support.opposite[b]&BIT[d]),rank[d])):
                    rest = visit(mask ^ (BIT[a]|BIT[b]|BIT[c]|BIT[d]))
                    if rest is not None:
                        return [(a,b,c,d),*rest]
                    placements += 1
                    if placements==128 or nodes>=20000 or time.monotonic()>=deadline:
                        exhausted.add(mask)
                        return None
        exhausted.add(mask)
        return None

    if missing.bit_count()%4==0:
        return visit(missing),nodes
    assert missing.bit_count()%4==2
    free = missing & ~support.fixed
    pairs = [(a,b) for a in iter_bits(free) for b in iter_bits(free & out[a] & incoming[a]) if a<b]
    pairs.sort(key=lambda p:(min(rank[p[0]],rank[p[1]]),max(rank[p[0]],rank[p[1]])))
    for a,b in pairs[:128]:
        rest = visit(missing ^ (BIT[a]|BIT[b]))
        if rest is not None:
            return [(a,b),*rest],nodes
        if time.monotonic()>=deadline or nodes>=20000:
            break
    return None,nodes


def try_fill(partial,seed,deadline):
    start = time.monotonic()
    maps = [p.copy() for p in partial]
    occupied = Support(maps)
    history = []
    rng = random.Random(seed)
    order = rng.sample(range(len(maps)),len(maps))
    order.sort(key=lambda i:len(maps[i]),reverse=True)
    for i in order:
        missing = ALL ^ sum(BIT[a] for a in maps[i])
        cycles,nodes = fill_one(missing,occupied,rng,deadline)
        if cycles is None:
            return dict(status="WALL_LIMIT" if time.monotonic()>=deadline else "UNFILLED",
                        failed_input=i,missing=missing.bit_count(),nodes=nodes,seed=seed,
                        history=history,wall=time.monotonic()-start)
        added = {a:b for cycle in cycles for a,b in zip(cycle,cycle[1:]+cycle[:1])}
        assert maps[i].keys().isdisjoint(added) and len(added)+len(maps[i])==len(LABELS)
        occupied.push(added)
        maps[i].update(added)
        history.append(dict(input=i,cycles=cycles,nodes=nodes))
    return dict(status="FULL",seed=seed,history=history,maps=maps,wall=time.monotonic()-start)


def certify(maps,rows,ties,skips):
    assert all(sorted(p)==list(LABELS) and sorted(p.values())==list(LABELS) for p in maps)
    state = replay(maps,rows,ties,skips)
    assert len(set(state["inputs"]))==len(maps) and len(maps)==37
    for p in maps:
        inv = {b:a for a,b in p.items()}
        for a,b in itertools.permutations(LABELS,2):
            c = p[b] if p[a]==b else p[a]
            earlier = inv[b] if inv[c]==b else inv[c]
            assert a==earlier
    return state


def main():
    artifact = HERE/"color.json"
    old = read(artifact)["cases"]
    ties = read(POLICY)["retained"]
    records = []
    for spec,case in zip(inputs(),old,strict=True):
        name,_,rows,skips,plant = spec
        if not plant and not any(r["complete"] for r in records[:2]):
            break
        start = time.monotonic()
        deadline = start+40
        assert case["fixed"]["status"]=="SAT"
        fixed = [{int(a):b for a,b in row.items()} for row in case["maps"]]
        for i,a in case["fixed"]["assignments"]:
            fixed[i][a] = a
        attempts = []
        for i in range(8):
            if time.monotonic()>=deadline:
                break
            answer = try_fill(fixed,970100+i,deadline)
            if answer["status"]=="FULL":
                answer["replay"] = certify(answer["maps"],rows,ties,skips)
            attempts.append(answer)
            print(name,i,answer["status"],len(answer["history"]),round(answer["wall"],3),flush=True)
            if answer["status"]=="FULL":
                break
        records.append(dict(name=name,complete=any(r["status"]=="FULL" for r in attempts),cases=attempts))
        paths = (artifact,HERE/"fill.py",HERE/"FILL_PLAN.md")
        (HERE/"fill.json").write_text(json.dumps(dict(cases=records,
            hashes={p.name:sha(p) for p in paths}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
