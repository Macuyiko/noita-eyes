"""Search for a joint nine-panel history in the common-landing relaxation."""

import hashlib
import importlib.util
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HELPERS = HERE.parent / "r3_trigger_reuse"
SPEC = importlib.util.spec_from_file_location("r3_slot_tools",HELPERS/"run.py")
slots = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(slots)
matching, moved, slot_support = slots.matching, slots.moved, slots.slot_support

CORPUS = ROOT / "data/corpus.json"
PRIOR = HERE.parent / "r3_trigger_landing/result.json"
PLANTS = HERE.parent / "r3_second_trigger/result.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length()-1
        mask ^= low


class Capped(Exception):
    pass


class Search:
    def __init__(self,rows,n,k,s,seconds,nodes,use_echo=True,ties=()):
        self.rows = rows
        self.n = n
        self.k = k
        self.s = s
        self.full = (1<<n)-1
        self.outside = self.full ^ ((1<<k)-1)
        self.until = monotonic()+seconds
        self.cap = nodes
        self.count = 0
        self.stop = None
        self.fresh = {}
        self.use_echo = use_echo
        self.ties = ties
        self.end = max(map(len,rows))
        self.live = [sum(1<<p for p,row in enumerate(rows) if i < len(row)) for i in range(self.end+1)]
        self.ordinary = [moved((1<<k)-2,i*s,n) for i in range(self.end)]
        self.zero = [1 << (i*s%n) for i in range(self.end)]

    def step(self):
        if self.count >= self.cap:
            self.stop = "nodes"
            raise Capped
        if self.count % 64 == 0 and monotonic() >= self.until:
            self.stop = "time"
            raise Capped
        self.count += 1

    def start(self,group,at,label,d):
        base = (group,at,label,d)
        if base not in self.fresh:
            self.fresh[base] = self.scan(group,at,at,{label:1<<d} if label is not None else {},d)
        return self.fresh[base]

    def update(self,domains,labels,at,forced):
        result = domains.copy()
        for c in labels:
            region = self.zero[at] if c == forced else self.ordinary[at]
            result[c] = result.get(c,self.full) & region
            if not result[c]:
                return None
        return result if matching(result,self.n) is not None else None

    def scan(self,group,at,origin,domains,d):
        while group & self.live[at]:
            self.step()
            group &= self.live[at]
            by_label = {}
            for p in indices(group):
                card = self.rows[p][at]
                by_label[card] = by_label.get(card,0) | (1<<p)
            need = set()
            if self.use_echo:
                need = {self.rows[p][at] for p in indices(group & self.live[at+1])
                        if self.rows[p][at+1] in by_label}
                if len(need) > 1:
                    return None
            # Try resets first. This gives shorter frames while all branches
            # remain available to the exact search if the first route fails.
            for c in need or by_label:
                triggered = by_label[c]
                if any(at < stop and (triggered & pair).bit_count() == 1 for pair,stop in self.ties):
                    continue
                new = self.update(domains,by_label,at-origin,c)
                if new is None:
                    continue
                sub = self.start(triggered,at+1,c,d)
                if sub is None:
                    continue
                other = self.scan(group ^ triggered,at+1,origin,new,d)
                if other is not None:
                    return ((at,triggered),)+sub+other
            if need:
                return None
            domains = self.update(domains,by_label,at-origin,None)
            if domains is None:
                return None
            at += 1
        return ()

    def supported(self,events):
        schedule = {}
        for t,mask in events:
            assert not schedule.get(t,0) & mask
            schedule[t] = schedule.get(t,0) | mask
        frames = {():{}}
        entrants = {}
        for p,row in enumerate(self.rows):
            history = ()
            for at,c in enumerate(row[1:],1):
                f = frames[history]
                index = at-(history[-1]+1 if history else 1)
                flag = schedule.get(at,0) >> p & 1
                f[c] = f.get(c,self.full) & (self.zero[index] if flag else self.ordinary[index])
                if flag:
                    history = (*history,at)
                    entrants[history] = c
                    frames.setdefault(history,{c:self.outside})
        support = self.outside
        assert matching(frames[()],self.n) is not None
        for h,label in entrants.items():
            support &= slot_support(frames[h],label,self.n)
        return support


def probe(rows,n,k,s,prelim,preferred=None,seconds=25,nodes=100000,use_echo=True,ties=()):
    search = Search(rows,n,k,s,seconds,nodes,use_echo,ties)
    pending = list(prelim)
    if preferred is not None and preferred in pending:
        pending.remove(preferred)
        pending.insert(0,preferred)
    possible = 0
    failed = 0
    witnesses = []
    group = (1<<len(rows))-1
    try:
        for d in pending:
            if possible >> d & 1:
                continue
            # Separate values of d have separate search states.
            search.fresh.clear()
            route = search.start(group,1,None,d)
            if route is None:
                failed |= 1<<d
            else:
                extra = search.supported(route)
                assert extra >> d & 1 and not extra & failed
                possible |= extra
                witnesses.append([d,extra,sorted(route)])
    except Capped:
        pass
    admitted = sum(1<<d for d in prelim)
    assert not possible & ~admitted
    return dict(n=n,k=k,s=s,admitted=admitted,possible=possible,failed=failed,
                unknown=admitted & ~(possible|failed),stop=search.stop,nodes=search.count,witnesses=witnesses)


def main():
    data = json.loads(CORPUS.read_bytes())
    raw = data["full"]
    names = data["names"]
    rows = [raw[p] for p in names]
    assert sum(map(len,rows)) == 1036
    old = json.loads(PRIOR.read_bytes())["target"]
    controls = []
    for f in json.loads(PLANTS.read_bytes())["plants"]:
        k,s,d = f["k"],f["s"],f["g"].index(0)
        out = probe(f["rows"],83,k,s,list(range(k,83)),preferred=d)
        print("plant",k,s,d,out['possible'].bit_count(),out['unknown'].bit_count(),out['stop'],flush=True)
        assert out["possible"] >> d & 1
        controls.append(out)
    target = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {}
        for k,mode in old.items():
            k = int(k)
            for s,entry in mode.items():
                s = int(s)
                allowed = sorted(set.intersection(*(set(entry["panels"][p]["slots"]) for p in names)))
                jobs[pool.submit(probe,rows,83,k,s,allowed)] = str(k),str(s)
        for job in as_completed(jobs):
            k,s = jobs[job]
            out = job.result()
            target.setdefault(k,{})[s] = out
            print(k,s,*[out[x].bit_count() for x in ('possible','failed','unknown')],out['stop'],flush=True)
    paths = (CORPUS,PRIOR,PLANTS,Path(__file__),HERE/"PLAN.md",HELPERS/"run.py")
    out = dict(target=target,controls=controls,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
