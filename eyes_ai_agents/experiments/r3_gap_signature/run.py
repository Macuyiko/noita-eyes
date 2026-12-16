"""Constrain joint reset trees by their global trigger gap histories."""

import hashlib
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from relations import Positions

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
TREE = HERE.parent/"r3_cohort_tree"
EARLY = HERE.parent/"r3_second_trigger/result.json"
SOURCES = [HERE.parent/"r3_shape_recovery"/f"{i}.json" for i in range(2)]
SPEC = importlib.util.spec_from_file_location("cohort_search",TREE/"run.py")
cohort = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cohort)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gaps(times):
    return tuple(b-a for a,b in zip(times,times[1:]))


def tree_events(rows,tree):
    flags = {}
    for t,mask in tree:
        flags[t] = flags.get(t,0) | mask
    for p,row in enumerate(rows):
        times = []
        for t,card in enumerate(row[1:],1):
            if flags.get(t,0) >> p & 1:
                times.append(t)
                yield tuple(times),card


def conflicts(rows,tree,n,s):
    known = {}
    violations = set()
    for times,card in tree_events(rows,tree):
        key = gaps(times),card
        phase = (times[0]-1)*s % n
        if known.setdefault(key,phase) != phase:
            violations.add(key)
    return len(violations)


class Signatures(cohort.Search):
    def disjoint_prefixes(self,active):
        histories = [f[3] for f in active]
        if any(not h for h in histories):
            return False
        annotated = [(h[0] if self.relations else (h[0]-1)*self.s % self.n,gaps(h)) for h in histories]
        return all(left == right or any(a != b for a,b in zip(x,y))
                   for i,(left,x) in enumerate(annotated) for right,y in annotated[:i])

    def solve(self,d):
        first = ((1<<len(self.rows))-1,1,{},())
        pins = {}
        representative = {}
        layout = Positions(self.n)
        route = []

        def column(at,active):
            if not active:
                return True
            if self.shortcut and at < self.first_end and self.disjoint_prefixes(active):
                self.detached += 1
                ending = []
                for group,origin,domains,_ in active:
                    sub = self.scan(group,at,origin,domains,d)
                    if sub is None:
                        return False
                    ending.extend(sub)
                self.finished = at if self.finished is None else min(self.finished,at)
                route.extend(ending)
                return True
            following = []

            def choose(index):
                if index == len(active):
                    return column(at+1,following)
                self.step()
                group,origin,domains,history = active[index]
                group &= self.live[at]
                if not group:
                    return choose(index+1)
                labels = {}
                for p in cohort.indices(group):
                    card = self.rows[p][at]
                    labels[card] = labels.get(card,0) | (1<<p)
                need = {self.rows[p][at] for p in cohort.indices(group & self.live[at+1])
                        if self.rows[p][at+1] in labels}
                if len(need) > 1:
                    return False
                modes = tuple(need) if need else (None,*labels)
                next_history = (*history,at)
                phase = (next_history[0]-1)*self.s % self.n
                pattern = gaps(next_history)
                for card in modes:
                    triggered = labels.get(card,0)
                    if triggered and any(at < stop and (triggered & pair).bit_count() == 1
                                         for pair,stop in self.ties):
                        continue
                    key = pattern,card
                    old = pins.get(key)
                    if card is not None and old is not None and old != phase:
                        self.pruned += 1
                        continue
                    update = self.update(domains,labels,at-origin,card)
                    if update is None:
                        continue
                    anchor = representative.get(pattern) if self.relations and triggered else None
                    token = None
                    if anchor:
                        token = layout.add(card,anchor[0],phase-anchor[1])
                        if token is False:
                            self.relation_prunes += 1
                            continue
                    length = len(following)
                    if (still := (group ^ triggered) & self.live[at+1]):
                        following.append((still,origin,update,history))
                    if triggered:
                        if (continuing := triggered & self.live[at+1]):
                            following.append((continuing,at+1,{card:1<<d},next_history))
                        route.append((at,triggered))
                        if old is None:
                            pins[key] = phase
                        if self.relations and anchor is None:
                            representative[pattern] = card,phase
                    if choose(index+1):
                        return True
                    del following[length:]
                    if triggered:
                        route.pop()
                        if old is None:
                            del pins[key]
                        if self.relations and anchor is None:
                            del representative[pattern]
                        layout.undo(token)
                return False

            return choose(0)

        return sorted(route) if column(1,[first]) else None


def probe(rows,n,k,s,admitted,policies,preferred=None,seconds=25,nodes=100000,shortcut=False,relations=False):
    sys.setrecursionlimit(max(sys.getrecursionlimit(),4000))
    model = Signatures(rows,n,k,s,seconds,nodes,ties=policies)
    model.pruned = 0
    model.shortcut = shortcut
    model.first_end = min(map(len,rows))
    model.detached = 0
    model.finished = None
    model.relations = relations
    model.relation_prunes = 0
    tested = list(cohort.indices(admitted))
    if preferred in tested:
        tested.remove(preferred)
        tested.insert(0,preferred)
    possible = failed = 0
    witnesses = []
    try:
        for d in tested:
            if possible >> d & 1:
                continue
            model.fresh.clear()
            trace = model.solve(d)
            if trace is None:
                failed |= 1<<d
            else:
                assert not conflicts(rows,trace,n,s)
                extra = model.supported(trace) & admitted
                assert extra >> d & 1 and not extra & failed
                possible |= extra
                witnesses.append([d,extra,trace])
    except cohort.Capped:
        pass
    return dict(n=n,k=k,s=s,admitted=admitted,possible=possible,failed=failed,
                unknown=admitted & ~(possible|failed),stop=model.stop,nodes=model.count,
                gap_prunes=model.pruned,witnesses=witnesses,detach_attempts=model.detached,
                earliest_completed_detach=model.finished,relation_prunes=model.relation_prunes)


def tape_tree(tapes):
    return [(t,1<<p) for p,tape in enumerate(tapes) for t,h in enumerate(tape,1) if h == 0]


def main():
    use_relations = "--relations" in sys.argv[1:]
    use_shortcut = use_relations or "--shortcut" in sys.argv[1:]
    raw = json.loads(CORPUS.read_bytes())
    names = raw["names"]
    rows = [raw["full"][p] for p in names]
    assert sum(map(len,rows)) == 1036
    previous = {p:json.loads((TREE/f"{p}.json").read_bytes()) for p in ("result","tied")}
    policies = [tuple(x) for x in previous["tied"]["conditions"]]
    controls = []
    for f in json.loads(EARLY.read_bytes())["plants"]:
        controls.append((f["rows"],f["tapes"],f["k"],f["s"],f["g"].index(0),()))
    for p in SOURCES:
        f = json.loads(p.read_bytes())
        controls.append(([[0]+f["ciphertext"][name] for name in names],[f["tapes"][name] for name in names],
                         37,37,f["updates"][1].index(0),policies))
    audit = {p:{k:{s:[conflicts(rows,r[2],83,int(s)) for r in rec["witnesses"]] for s,rec in setting.items()}
                for k,setting in doc["target"].items()} for p,doc in previous.items()}
    target = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        pending = []
        for control,tapes,k,s,d,ties in controls:
            assert not conflicts(control,tape_tree(tapes),83,s)
            pending.append(pool.submit(probe,control,83,k,s,1<<d,ties,preferred=d,shortcut=use_shortcut,relations=use_relations))
        plants = [job.result() for job in pending]
        for p in plants:
            print("plant",p["k"],p["s"],p["possible"].bit_count(),p["stop"],flush=True)
        jobs = {}
        for scope,results in previous.items():
            target[scope] = {}
            for k,settings in results["target"].items():
                target[scope][k] = {}
                for s,r in settings.items():
                    if not r["possible"]:
                        continue
                    f = pool.submit(probe,rows,83,int(k),int(s),r["possible"],policies if scope=="tied" else (),shortcut=use_shortcut,relations=use_relations)
                    jobs[f] = scope,k,s
        for job in as_completed(jobs):
            scope,k,s = jobs[job]
            out = job.result()
            target[scope][k][s] = out
            print(scope,k,s,*[out[x].bit_count() for x in ("possible","failed","unknown")],out["stop"],flush=True)
    sources = (CORPUS,EARLY,*SOURCES,Path(__file__),HERE/"relations.py",HERE/"PLAN.md",HERE/"SHORTCUT_PLAN.md",HERE/"RELATIONS_PLAN.md",TREE/"run.py",TREE/"result.json",TREE/"tied.json")
    output = dict(baseline_conflicts=audit,target=target,plants=plants,
                  hashes={str(p.relative_to(ROOT)):digest(p) for p in sources})
    (HERE/("relations.json" if use_relations else "shortcut.json" if use_shortcut else "result.json")).write_text(
        json.dumps(output,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
