"""Chronological trigger search with sound prefix pruning."""

import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from learn import CORPUS, HERE, ROOT, TRANSPORT, at_cut, digest
from local import pattern
from main import cohort, propagate


MODES = ("cohort","learned","transport")
SETTINGS = ((27,29),(27,39),(27,52),(37,40),(37,46))
OPEN = {"retained","cap"}


def bit_flags(times):
    return sum(1 << t for t in times)


def get_rules(rows,k,s,target,learned,local):
    result = defaultdict(list)
    for r in learned:
        if not target or (r["k"],r["s"]) != (k,s) or len(r["panels"]) == 1:
            continue
        mask = (1 << (r["cut"]+1))-2
        tests = [(p,mask,bit_flags(v)) for p,v in zip(r["panels"],r["flags"],strict=True)]
        result[r["cut"]].append((r["land"],tests))
    for r in local.values():
        if (r["width"],r["stride"]) != (k,s):
            continue
        sig = tuple(r["pattern"])
        for p,row in enumerate(rows):
            for at in range(1,len(row)-len(sig)+1):
                if pattern(row[at:at+len(sig)]) != sig:
                    continue
                mask = ((1<<len(sig))-1) << at
                flags = bit_flags(at+i-1 for i in r["heads"])
                rule = r["land"],[(p,mask,flags)]
                cut = at+len(sig)-1
                if rule not in result[cut]:
                    result[cut].append(rule)
    return result


class Engine(cohort.Search):
    def explore(self,land,mode,rules,collect=False,every=4,first_check=8):
        counters = dict(peak=0,calls=0,learned_rejections=0,projected_rejections=0,
                        partial=0,projected_peak=0)
        staged = {i:[r[:i+1] for r in self.rows]
                  for i in range(first_check,self.end,every)} if mode == "transport" else {}
        marks = [0]*len(self.rows)
        route = []
        found = []
        witness = None

        def column(raw,cohorts,region):
            nonlocal witness
            done = raw-1
            if mode != "cohort":
                for banned,tests in rules.get(done,()):
                    if all((marks[p]&mask) == wanted for p,mask,wanted in tests):
                        region &= ~banned
                        if not region:
                            counters["learned_rejections"] += 1
                            return False
            if done in staged or raw == self.end and mode == "transport":
                counters["calls"] += 1
                subset = staged.get(done,self.rows)
                proj = propagate(subset,route,self.n,self.k,self.s,region,round_cap=8,seconds=3)
                if proj["status"] not in OPEN:
                    counters["projected_rejections"] += 1
                    if witness is None or done < witness[0]:
                        witness = (done,region,sorted(route))
                    return False
                if proj["status"] == "cap":
                    counters["partial"] += 1
                region = proj["landing"]
                if not region:
                    counters["projected_rejections"] += 1
                    return False
                counters["projected_peak"] = max(counters["projected_peak"],done)
            counters["peak"] = max(counters["peak"],done)
            if raw == self.end:
                trail = sorted(route)
                supported = self.supported(trail) & region
                if supported:
                    found.append([supported,trail])
                    return not collect
                return False
            after = []

            def choices(index):
                if index == len(cohorts):
                    return column(raw+1,after,region)
                self.step()
                branch,origin,slot_domains = cohorts[index]
                branch &= self.live[raw]
                if not branch:
                    return choices(index+1)
                labels = {}
                for p in cohort.indices(branch):
                    c = self.rows[p][raw]
                    labels[c] = labels.get(c,0) | (1<<p)
                mandatory = {self.rows[p][raw] for p in cohort.indices(branch & self.live[raw+1])
                             if self.rows[p][raw+1] in labels}
                if len(mandatory)>1:
                    return False
                options = tuple(mandatory) if mandatory else (None,*labels)
                for selected in options:
                    revised = self.update(slot_domains,labels,raw-origin,selected)
                    if revised is None:
                        continue
                    triggered = labels.get(selected,0)
                    cur_len = len(after)
                    continuing = (branch ^ triggered) & self.live[raw+1]
                    if continuing:
                        after.append((continuing,origin,revised))
                    if triggered:
                        continuing = triggered & self.live[raw+1]
                        if continuing:
                            after.append((continuing,raw+1,{selected:region}))
                        route.append((raw,triggered))
                        for p in cohort.indices(triggered):
                            marks[p] |= 1<<raw
                    if choices(index+1):
                        return True
                    del after[cur_len:]
                    if triggered:
                        route.pop()
                        for p in cohort.indices(triggered):
                            marks[p] ^= 1<<raw
                return False

            return choices(0)

        try:
            column(1,[((1<<len(self.rows))-1,1,{})],land)
        except cohort.Capped:
            pass
        return dict(stop=self.stop,nodes=self.count,counters=counters,schedules=found,example=witness)


def attempt(rows,k,s,landing,mode,rules):
    sys.setrecursionlimit(max(sys.getrecursionlimit(),4000))
    engine = Engine(rows,83,k,s,15,60000)
    result = engine.explore(landing,mode,rules)
    if result["schedules"]:
        [(land,route)] = result["schedules"]
        result["full_projection"] = at_cut(rows,route,max(map(len,rows))-1,k,s,land)
    else:
        result["full_projection"] = None
    return result


def main():
    corpus = json.loads(CORPUS.read_bytes())
    rows = [corpus["full"][p] for p in corpus["names"]]
    assert sum(map(len,rows)) == 1036
    prev = TRANSPORT/"result.json"
    controls = json.loads(prev.read_bytes())["controls"]
    L1,L2 = HERE/"learned.json",HERE/"local.json"
    learned = json.loads(L1.read_bytes())["rules"]
    local = json.loads(L2.read_bytes())["local"]
    tasks = [(f"width{k}_stride{s}",rows,k,s,(1<<83)-(1<<k),True) for k,s in SETTINGS]
    tasks += [(f"plant{i}",f["rows"],f["k"],f["s"],1<<f["g"].index(0),False) for i,f in enumerate(controls)]
    data = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {}
        for name,r,k,s,d,target in tasks:
            rules = get_rules(r,k,s,target,learned,local)
            data[name] = dict(k=k,s=s,landing=d,target=target,rules=sum(map(len,rules.values())),outcomes={})
            for mode in MODES:
                jobs[pool.submit(attempt,r,k,s,d,mode,rules)] = name,mode
        for job in as_completed(jobs):
            name,mode = jobs[job]
            result = job.result()
            data[name]["outcomes"][mode] = result
            c = result["counters"]
            print(name,mode,result["stop"],result["nodes"],c["peak"],c["projected_peak"],
                  c["learned_rejections"],c["projected_rejections"],bool(result["schedules"]),flush=True)
    paths = (CORPUS,prev,L1,L2,Path(__file__),HERE/"learn.py",HERE/"local.py",HERE/"PLAN.md",HERE/"LOCAL_PLAN.md",TRANSPORT/"main.py")
    out = dict(tasks=data,hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"search.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
