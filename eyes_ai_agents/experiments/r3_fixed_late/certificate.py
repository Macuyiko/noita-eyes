"""Try to rule out the width-27 late branch even with fresh reset decks."""

import json
from pathlib import Path

from run import HERE, ROOT, digest


def matching(allowed):
    match = {}
    for start in sorted(allowed,key=lambda c: len(allowed[c])):
        previous = {start: None}
        pending = [start]
        for label in pending:
            remaining = allowed[label] - match.keys()
            if remaining:
                slot = min(remaining)
                while slot is not None:
                    match[slot] = label
                    slot,label = previous[label] or (None,None)
                break
            for slot in allowed[label]:
                bumped = match[slot]
                if bumped not in previous:
                    previous[bumped] = slot,label
                    pending.append(bumped)
        else:
            return False
    return True


def test(case):
    n,k,s,rows,desc = (case[p] for p in ("n","k","s","rows","schedule"))
    t,c,u,a,b,v,landings = desc
    frames = {(): {}}
    entrants = {}
    latest = {}

    def read(frame,history,raw,label,heads):
        started = history[-1]+1 if history else 1
        slots = {((raw-started)*s+h) % n for h in heads}
        frame[label] = frame.get(label,slots) & slots

    for p,row in enumerate(rows):
        history = ()
        for raw in range(1,v):
            label = row[raw]
            flag = (raw == t and label == c) or (raw == u and label == (b if history else a))
            read(frames[history],history,raw,label,(0,) if flag else range(1,k))
            if flag:
                history = (*history,raw)
                entrants[history] = label
                frames.setdefault(history,{})
        latest.setdefault(history,[]).append(p)

    rows_of_support = []
    for d in landings:
        accepts_earlier_frames = all(matching(f | {entrants[h]:f.get(entrants[h],{d}) & {d}})
                                    for h,f in frames.items() if h and h not in latest)
        for extended in (False,True):
            options = {}
            for h,panels in latest.items():
                legal = []
                for head_zero in (None,*sorted({rows[p][v] for p in panels})):
                    f = frames[h].copy()
                    if h:
                        c_entered = entrants[h]
                        f[c_entered] = f.get(c_entered,{d}) & {d}
                    new = {} if head_zero is None else {head_zero:{d}}
                    for p in panels:
                        label = rows[p][v]
                        flag = label == head_zero
                        read(f,h,v,label,(0,) if flag else range(1,k))
                        if extended:
                            read(new if flag else f,(*h,v) if flag else h,v+1,rows[p][v+1],range(k))
                    if matching(f) and matching(new):
                        legal.append(head_zero)
                options[str(h)] = legal
            valid = accepts_earlier_frames and all(options.values()) and any(
                h is not None for opts in options.values() for h in opts)
            rows_of_support.append(dict(d=d,includes_next=extended,possible=valid,per_frame=options))
    return rows_of_support


def local_proof(case, corpus):
    assert case["rows"] == [corpus["full"][p] for p in corpus["names"]]
    n,k,s = (case[p] for p in ("n","k","s"))
    t,c,u,a,b,v,_ = case["schedule"]
    left, right = (corpus["full"][p] for p in ("E1","W2"))
    assert left[t] != c and right[t] != c and left[u] == right[u] == a
    assert right[v-2] == right[v] and v-2 > u
    after_two = sorted((head-2*s)%n for head in range(1,k))
    assert 0 not in after_two
    assert left[v] == right[v+1]
    after_one = sorted((head-s)%n for head in range(k))
    assert min(after_one) >= k
    return dict(panels=["E1","W2"], repeated_card=right[v], needed_card=left[v],
                repeated_card_possible_positions=after_two, needed_card_positions_after_one=after_one,
                contradiction_at=v+1)


if __name__ == "__main__":
    base = HERE/"result.json"
    corpus = ROOT/"data/corpus.json"
    case = json.loads(base.read_bytes())["cases"]["eyes27"]["case"]
    outcomes = test(case)
    proof = local_proof(case,json.loads(corpus.read_bytes()))
    assert all(r["possible"] != r["includes_next"] for r in outcomes)
    print(proof,flush=True)
    files = (base,corpus,Path(__file__),HERE/"BOUNDARY_PLAN.md")
    out = dict(outcomes=outcomes,local_proof=proof,hashes={str(p.relative_to(ROOT)):digest(p) for p in files})
    (HERE/"certificate.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
