import json
import random
import time

from run import HERE, LABELS, anchored, closure, helpers, inputs, map_bits, observations, read, sha


q = helpers["q"]


class Packing:
    def __init__(self,maps,owner,bits):
        self.maps = dict(enumerate(maps))
        self.owner = owner.copy()
        self.bits = bits.copy()

    def proposal(self,cycle):
        directed = list(zip(cycle,cycle[1:]+cycle[:1]))
        owners = {self.owner[e] for e in directed if e in self.owner}
        assert owners
        while True:
            p = closure([*directed,*((a,b) for i in owners for a,b in self.maps[i].items())])
            if p is None:
                return None
            joined = owners | {self.owner[e] for e in p.items() if e in self.owner}
            if joined == owners:
                break
            owners = joined
        flags = dict(map_bits(p))
        if any(self.bits.get(k,x)!=x for k,x in flags.items()):
            return None
        return owners,p,flags

    def install(self,info):
        owners,p,flags = info
        code = min(owners)
        for i in owners:
            del self.maps[i]
        self.maps[code] = p
        self.owner.update((e,code) for e in p.items())
        self.bits.update(flags)

    def remaining(self):
        paths = []
        for i,p in self.maps.items():
            for a in set(p)-set(p.values()):
                b = p[a]
                path = (a,b,p[b]) if b in p else (a,b)
                paths.append((i,path))
        return paths

    def complete(self,span,rng):
        a,b,*tail = span
        c_try = tail or rng.sample(LABELS,len(LABELS))
        d_try = rng.sample(LABELS,len(LABELS))
        best = None
        viable = 0
        for c in c_try:
            if c==a or c==b or self.bits.get(q(a,c)) is False or self.bits.get(q(b,c)) is True:
                continue
            for d in d_try:
                if d in (a,b,c):
                    continue
                if self.bits.get(q(b,d)) is False or self.bits.get(q(c,d)) is True or self.bits.get(q(a,d)) is True:
                    continue
                cycle = (a,b,c,d)
                info = self.proposal(cycle)
                if info is None:
                    continue
                good = info[1]
                score = (sum(edge not in self.owner for edge in good.items()),
                         sum(v and j not in self.bits for j,v in info[2].items()))
                if best is None or score<best[0]:
                    best = (score,cycle,info)
                viable += 1
                if viable>=128 or score==(0,0):
                    return best
        return best


def report(pack,history,status,started):
    pending = pack.remaining()
    degrees = [0]*len(LABELS)
    for p in pack.maps.values():
        for a in p:
            degrees[a] += 1
    return dict(status=status,history=history,remaining=len(pending),wall=time.monotonic()-started,
                first_edges=len(pack.owner),groups=len(pack.maps),peak_degree=max(degrees),
                failed_path=list(pending[0][1]) if pending else None)


def trial(maps,owner,bits,start,seed,deadline):
    rng = random.Random(seed)
    moment = time.monotonic()
    pack = Packing(maps,owner,bits)
    history = []
    for cycle in start:
        proposal = pack.proposal(cycle)
        assert proposal
        pack.install(proposal)
        history.append(cycle)
    while time.monotonic()<deadline:
        open_paths = pack.remaining()
        if not open_paths:
            assert all(set(p)==set(p.values()) for p in pack.maps.values())
            return report(pack,history,"COMPLETE",moment)
        longest = max(len(p) for i,p in open_paths)
        candidates = sorted(p for i,p in open_paths if len(p)==longest)
        span = rng.choice(candidates)
        complete = pack.complete(span,rng)
        if not complete:
            return report(pack,history,"NO_GREEDY_MOVE",moment)
        _,cycle,info = complete
        pack.install(info)
        history.append(cycle)
    return report(pack,history,"WALL_LIMIT",moment)


def main():
    base = HERE/"result.json"
    checked = read(base)["cases"]
    records = []
    for spec,record in zip(inputs(),checked,strict=True):
        name,groups,rows,skips,plant = spec
        if not plant and not any(item["complete"] for item in records[:2]):
            break
        assert name==record["name"] and record["status"]=="JOINT_PASS"
        maps,owner,bits = anchored(groups,observations(rows,skips))
        start = [(*record["paths"][j][1:],d) for j,d in record["chosen"]]
        results = []
        limit = time.monotonic()+30
        for i in range(8):
            if time.monotonic()>=limit:
                break
            answer = trial(maps,owner,bits,start,970000+i,limit)
            answer["seed"] = 970000+i
            results.append(answer)
            print(name,i,answer["status"],answer["remaining"],len(answer["history"]),
                  answer["peak_degree"],round(answer["wall"],3),flush=True)
            if answer["status"]=="COMPLETE":
                break
        complete = bool(results and results[-1]["status"]=="COMPLETE")
        records.append(dict(case=name,complete=complete,runs=results))
        refs = (base,HERE/"PACK_PLAN.md",HERE/"pack.py")
        (HERE/"pack.json").write_text(json.dumps(dict(cases=records,
            hashes={p.name:sha(p) for p in refs}),separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
