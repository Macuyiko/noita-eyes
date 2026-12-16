"""Shared trigger-map domain propagation for saved R3 trigger trees."""

import hashlib
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAPS = HERE.parent/"r3_gap_signature"
sys.path.insert(0,str(GAPS))
from anchored import observations, panel_marks, verdict
from run import CORPUS, EARLY, SOURCES, cohort, tape_tree


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def turn(m,offset,n):
    return cohort.moved(m,offset,n)


def read_frames(rows,route,n,k,s,landing):
    flags = defaultdict(int)
    for t,ps in route:
        flags[t] |= ps
    ids = {():0}
    frames = [{}]
    incoming = []
    full = (1<<n)-1
    ordinary = (1<<k)-2
    for p,row in enumerate(rows):
        current,start,history = 0,1,()
        for t,c in enumerate(row[1:],1):
            head_zero = flags[t] >> p & 1
            offset = (t-start)*s % n
            allowed = turn(1 if head_zero else ordinary,offset,n)
            f = frames[current]
            f[c] = f.get(c,full) & allowed
            if head_zero:
                history = (*history,t)
                if history not in ids:
                    ids[history] = len(frames)
                    frames.append({c:landing})
                    incoming.append((current,offset))
                current,start = ids[history],t+1
    return ids,frames,incoming


def relative_components(rows,route,n,s,ids):
    constraints = observations(rows,panel_marks(rows,route),n,s)
    components = []
    for history,records in constraints.items():
        graph = defaultdict(list)
        for a,b,shift,*_ in records:
            graph[a].append((b,-shift))
            graph[b].append((a,shift))
        caught = {}
        for root in graph:
            if root in caught:
                continue
            queue = [root]
            caught[root] = 0
            slots = {0}
            for c in queue:
                for other,arc in graph[c]:
                    dest = (caught[c]+arc)%n
                    if other in caught:
                        if caught[other] != dest:
                            return None
                    else:
                        if dest in slots:
                            return None
                        slots.add(dest)
                        caught[other] = dest
                        queue.append(other)
            if len(queue)>1:
                components.append((ids[history],tuple((c,caught[c]) for c in queue)))
    return components


def prune_components(frames,components,n,full):
    removed = 0
    for frame,items in components:
        f = frames[frame]
        allowed = full
        for c,offset in items:
            allowed &= turn(f.get(c,full),-offset,n)
        if not allowed:
            return None,(frame,items)
        for c,offset in items:
            prior = f.get(c,full)
            place = turn(allowed,offset,n)
            removed += prior.bit_count()-place.bit_count()
            f[c] = place
    return removed,None


def singletons(frame):
    pinned = 0
    for region in frame.values():
        if not region:
            return None
        if region.bit_count() == 1:
            if pinned & region:
                return None
            pinned |= region
    removed = 0
    for c,region in frame.items():
        if region.bit_count() > 1:
            after = region & ~pinned
            if not after:
                return None
            removed += region.bit_count()-after.bit_count()
            frame[c] = after
    return removed


def propagate(rows,route,n,k,s,land,round_cap=30,seconds=25):
    started = monotonic()
    full = (1<<n)-1
    identities,frames,incoming = read_frames(rows,route,n,k,s,land)
    relative = relative_components(rows,route,n,s,identities)
    native = len(frames)
    if relative is None:
        return dict(status="relative_cycle",frames=native)
    removed,evidence = prune_components(frames,relative,n,full)
    if removed is None:
        return dict(status="relative_embedding",frames=native,evidence=evidence)
    if any(cohort.matching(f,n) is None for f in frames):
        return dict(status="local_matching",frames=native)

    # Materialize only paths to labels observed somewhere in a subtree.
    for i,(p,_) in reversed(list(enumerate(incoming,1))):
        for c in frames[i]:
            frames[p].setdefault(c,full)
    gamma = {i: full if i else land for i in range(n)}
    traversals = [(i,p,offset,tuple(frames[i])) for i,(p,offset) in enumerate(incoming,1)]
    original_budget = sum(d.bit_count() for d in frames[0].values())
    removed_total = removed
    checks = 0

    def status(name,r,evidence=None):
        out = dict(status=name,frames=native,rounds=r,checks=checks,removed=removed_total,
                   root_edges=sum(d.bit_count() for d in frames[0].values()),root_initial=original_budget,
                   gamma_edges=sum(d.bit_count() for d in gamma.values()),
                   landing=gamma[0],evidence=evidence,seconds=monotonic()-started)
        if name in ("retained","cap"):
            out["root"] = frames[0]
            out["gamma"] = gamma
        return out

    for r in range(round_cap):
        if monotonic()-started >= seconds:
            return status("cap",r)
        change,evidence = prune_components(frames,relative,n,full)
        if change is None:
            return status("transport_relative",r,evidence)
        for i,frame in enumerate([*frames,gamma]):
            count = singletons(frame)
            if count is None:
                return status("transport_pins",r,i)
            change += count
        in_gamma = gamma.copy()
        related = {}
        for i,p,offset,labels in traversals:
            left,right = frames[p],frames[i]
            for c in labels:
                aa,bb = left[c],right[c]
                if aa == bb == full:
                    continue
                a = turn(aa,-offset,n)
                key = a,bb
                if key not in related:
                    allowed_a,allowed_b = 0,0
                    for head in bits(a):
                        allowed = in_gamma[head] & bb
                        if allowed:
                            allowed_a |= 1<<head
                            allowed_b |= allowed
                    related[key] = allowed_a,allowed_b
                aa2,b = related[key]
                checks += 1
                if not aa2:
                    return status("transport_arc",r,(i,p,c,offset,aa,bb))
                if aa2.bit_count() == 1:
                    head = aa2.bit_length()-1
                    gamma[head] &= b
                if b.bit_count() == 1:
                    for head in bits(full ^ aa2):
                        gamma[head] &= ~b
                left[c],right[c] = turn(aa2,offset,n),b
                change += aa.bit_count()+bb.bit_count()-aa2.bit_count()-b.bit_count()
        change += sum(t.bit_count()-gamma[i].bit_count() for i,t in in_gamma.items())
        removed_total += change
        if not change:
            for i,f in enumerate([*frames,gamma]):
                if cohort.matching({c:m for c,m in f.items() if m!=full},n) is None:
                    return status("transport_matching",r,i)
            return status("retained",r+1)
    return status("cap",round_cap)


def gather(rows):
    unique = {}
    manifest = []
    for variant in ("result","shortcut","relations"):
        doc = json.loads((GAPS/f"{variant}.json").read_bytes())
        for policy,widths in doc["target"].items():
            for k,settings in widths.items():
                for s,case in settings.items():
                    for i,(_,land,tree) in enumerate(case["witnesses"]):
                        if verdict(rows,tree,83,int(s))[0] is not None:
                            continue
                        folded = defaultdict(int)
                        for t,p in tree:
                            folded[t] |= p
                        key = int(k),int(s),tuple(sorted(folded.items()))
                        if key not in unique:
                            unique[key] = [0,[]]
                        unique[key][0] |= land
                        unique[key][1].append([variant,policy,i,land])
                        manifest.append([variant,policy,k,s,i])
    return unique,manifest


def main():
    raw = json.loads(CORPUS.read_bytes())
    names = raw["names"]
    rows = [raw["full"][p] for p in names]
    assert sum(map(len,rows)) == 1036
    cases,members = gather(rows)
    old = json.loads(EARLY.read_bytes())
    controls = []
    for f in old["plants"]:
        controls.append(dict(rows=f["rows"],tapes=f["tapes"],root=f["root"],g=f["g"],k=f["k"],s=f["s"]))
    for source in SOURCES:
        f = json.loads(source.read_bytes())
        controls.append(dict(rows=[[0]+f["ciphertext"][p] for p in names],tapes=[f["tapes"][p] for p in names],
                             root=f["key"],g=f["updates"][1],k=37,s=37))
    print("saved memberships",len(members),"distinct schedules",len(cases),flush=True)
    assessed = []
    with ProcessPoolExecutor(max_workers=6) as pool:
        jobs = {}
        for i,c in enumerate(controls):
            k,s = c["k"],c["s"]
            route = tape_tree(c["tapes"])
            land = ((1<<83)-1)^((1<<k)-1)
            hand = pool.submit(propagate,c["rows"],route,83,k,s,land)
            jobs[hand] = ["plant",i,k,s,land,route,None]
        for i,((k,s,route),(land,origin)) in enumerate(sorted(cases.items())):
            hand = pool.submit(propagate,rows,route,83,k,s,land)
            jobs[hand] = ["eyes",i,k,s,land,route,origin]
        for hand in as_completed(jobs):
            record = jobs[hand]
            result = hand.result()
            if record[0] == "plant":
                fixture = controls[record[1]]
                assert result["status"] in {"retained","cap"}
                assert all(d >> fixture["root"].index(c) & 1 for c,d in result["root"].items())
                assert all(d >> fixture["g"].index(c) & 1 for c,d in result["gamma"].items())
            assessed.append([record,result])
            print(*record[:4],result["status"],result.get("rounds"),result.get("evidence"),flush=True)
    paths = [CORPUS,EARLY,*SOURCES,Path(__file__),HERE/"PLAN.md",GAPS/"anchored.py",GAPS/"run.py",GAPS/"relations.py",
             cohort.HERE/"run.py",*(GAPS/f"{name}.json" for name in ("result","shortcut","relations"))]
    out = dict(results=sorted(assessed,key=lambda e:e[0][:2]),controls=controls,members=members,
               hashes={str(p.relative_to(ROOT)):digest(p) for p in paths})
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
