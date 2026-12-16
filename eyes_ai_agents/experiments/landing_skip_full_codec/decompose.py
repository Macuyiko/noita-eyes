import itertools
import json
import runpy
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
check = runpy.run_path(str(HERE/"check.py"))
core = runpy.run_path(str(HERE.parent/"landing_skip_low_rank/run.py"))
P = 83


def can_decode(q,book,word):
    a,b,c = (q[i] for i in word)
    if -1 in (a,b,c):
        return True
    ordinary,half = (c-a)%P,(c-b)%P
    return ordinary in book or half in book and (b-half)%P==a


def fill(q,words,book,stats,limit):
    missing = {i for i,v in enumerate(q) if v<0}
    vacant = set(range(P))-set(q)
    near = {i:[w for w in words if i in w] for i in missing}

    def recurse():
        if time.monotonic()>=limit:
            raise TimeoutError
        stats["rank_nodes"] += 1
        if not missing:
            return list(q)
        best = None
        for label in sorted(missing):
            options = []
            for pos in sorted(vacant):
                q[label] = pos
                if all(can_decode(q,book,w) for w in near[label]):
                    options.append(pos)
            q[label] = -1
            if not options:
                return None
            if best is None or len(options)<len(best[1]):
                best = label,options
        label,slots = best
        missing.remove(label)
        for pos in slots:
            q[label] = pos
            vacant.remove(pos)
            candidate = recurse()
            if candidate:
                return candidate
            vacant.add(pos)
        q[label] = -1
        missing.add(label)
        return None
    return recurse()


def find(source,ties):
    words,pairs,labels,available,ids = core["OLD"]["prepare"](source["rows"],ties)
    known_ring,known_book,_ = check["anchored"](source)
    _,source_modes = check["decode"](source["rows"],ties,known_ring,known_book)
    selected = tuple(i for i,w in enumerate(available) if source_modes[w])
    tied = {w:source_modes[w] for pair in pairs for w in pair}
    y = core["OLD"]["coefficients"](pairs,labels,available,ids,selected)
    active = sorted(set(labels)|{17,36})
    cols = {x:i for i,x in enumerate(active)}
    matrix = np.zeros((len(y)+2,len(active)+1),dtype=np.int64)
    matrix[:len(y),[cols[x] for x in labels]] = y
    matrix[-2,cols[17]] = 1
    matrix[-1,cols[36]] = matrix[-1,-1] = 1
    form,_,pivots = core["reduce"](matrix)
    assert len(active) not in pivots
    free = sorted(set(range(len(active)))-set(pivots))
    assert len(free)<=2
    cover = sorted({w for w in words.values() if set(w)<=set(active)})
    unseen = sorted(set(words.values())-set(cover))
    exclusion = [[-u-1,-(2*u%P)-1] for u in range(1,P)]+[[1]]
    stats = dict(active_placements=0,distinct_active=0,compatible_books=0,rank_nodes=0,saturated_book_caps=0)
    start = time.monotonic()
    limit = start+60
    result = dict(status="DONE_NO_WITNESS",active=len(active),free=len(free),counts=stats,
                  known_modes_sha256=check["sha"](bytes(w in set(selected) for w in range(len(ids)))))
    try:
        for values in itertools.product(range(83),repeat=len(free)):
            if time.monotonic()>=limit:
                raise TimeoutError
            stats["active_placements"] += 1
            coords = np.zeros(len(active),dtype=np.int64)
            coords[free] = values
            coords[pivots] = (form[:len(pivots),-1]-form[:len(pivots),free]@coords[free])%P
            if len(set(coords))!=len(coords):
                continue
            stats["distinct_active"] += 1
            q = [-1]*P
            for symbol,position in zip(active,coords,strict=True):
                q[symbol] = int(position)
            options = set()
            for w in cover:
                a,b,c = (q[i] for i in w)
                ordinary,half = (c-a)%P,(b-a)%P
                if w in tied:
                    options.add((half if tied[w] else ordinary,))
                elif (c-b)%P==half:
                    options.add(tuple(sorted((ordinary,half))))
                else:
                    options.add((ordinary,))
            forced = {o[0] for o in options if len(o)==1}
            if any(u and 2*u%P in forced for u in forced):
                continue
            cnf = exclusion+[[x+1 for x in o] for o in sorted(options)]
            with Solver(name="g4",bootstrap_with=cnf) as solver:
                for _ in range(64):
                    if not solver.solve():
                        break
                    stats["compatible_books"] += 1
                    assignments = solver.get_model()
                    book = {u-1 for u in assignments if u>0}
                    rank_end = fill(q[:],unseen,book,stats,limit)
                    if rank_end is None:
                        solver.add_clause([-u for u in assignments])
                        continue
                    ring = sorted(range(P),key=rank_end.__getitem__)
                    code = sorted(book)
                    decoded,skips = check["decode"](source["rows"],ties,ring,code)
                    assert all(skips[w]==condition for w,condition in tied.items())
                    result.update(status="RECOVERED",ring=ring,book=code,
                        key_matches=sum(a==b for a,b in zip(ring,known_ring,strict=True)),
                        book_matches=code==known_book,used=len(set(decoded.values())),
                        inputs_sha256=check["sha"](bytes(decoded.values())),
                        active_only_cells=sum(all(q[c]>=0 for c in w) for w in words.values()))
                    break
                else:
                    stats["saturated_book_caps"] += 1
            if result["status"]=="RECOVERED":
                break
    except TimeoutError:
        result["status"] = "UNKNOWN_TIME"
    if result["status"]=="DONE_NO_WITNESS" and stats["saturated_book_caps"]:
        result["status"] = "UNKNOWN_BOOK_CAP"
    result["wall"] = time.monotonic()-start
    return result


def main():
    out = HERE/"decompose.json"
    assert not out.exists()
    src = HERE.parent/"suffix_ring_landing_skip/sources.json"
    policy = HERE.parent/"suffix_ring_all_inside/result.json"
    loc = check["read"](policy)["retained"]
    sources = check["read"](src)
    cases = []
    for i,source in enumerate(sources):
        assert sum(map(len,source["rows"].values()))==1036
        outcome = find(source,loc)
        cases.append(outcome)
        print(i,outcome["status"],outcome.get("key_matches"),outcome["counts"],round(outcome["wall"],3),flush=True)
    files = [src,policy,HERE/"DECOMPOSE_PLAN.md",HERE/"check.py",Path(__file__).resolve(),
             HERE.parent/"landing_skip_low_rank/run.py"]
    report = dict(cases=cases,hashes={p.relative_to(ROOT).as_posix():check["sha"](p.read_bytes()) for p in files})
    out.write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    main()
