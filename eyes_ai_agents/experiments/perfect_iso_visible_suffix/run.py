import hashlib
import itertools
import json
import time
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PRIOR = HERE.parent/"perfect_iso_state/TUPLE_RESULTS.md"
H1 = ("E2",39,"E2",74,32)
H2 = ("E4",57,"E5",58,33)
H3 = ("E4",68,"W4",71,34)
STUTTER = ("E1",33,"W1",33,17)
H5 = ("W1",29,"E2",34,28)
POLICIES = {
    "H3_H5": (H3,H5),
    "main": (H1,H2,H3),
    "main_stutter": (H1,H2,H3,STUTTER),
}
LIMIT = 20000


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def window_maps(rows,windows,trim):
    forward = []
    for pa,i,pb,j,l in windows:
        links = list(zip(rows[pa][i+trim:i+l],rows[pb][j+trim:j+l],strict=True))
        m = dict(links)
        assert all(m[a]==b for a,b in links) and len(set(m.values()))==len(m)
        forward.append(m)
    return forward + [{v:k for k,v in m.items()} for m in forward]


def known_orbit(anchor,ops):
    arcs = {}
    pending = deque([anchor])
    seen = {anchor}
    while pending:
        here = pending.popleft()
        stubs = []
        for step,m in enumerate(ops):
            dest = tuple(m.get(a,-1) for a in here)
            if -1 in dest:
                continue
            stubs.append((step,dest))
            if dest not in seen:
                seen.add(dest)
                pending.append(dest)
        arcs[here] = stubs
        if len(seen)>LIMIT:
            return None
    return arcs


def stabilizer(anchor,ops,n,limit=LIMIT):
    transitions = known_orbit(anchor,ops)
    if transitions is None:
        return dict(size=1,probe=None,images=[],capped=True)
    best = dict(size=1,probe=None,images=[],capped=False)
    if not transitions[anchor]:
        return best
    assigned = set()
    scanned = 0
    for probe in range(n):
        root = (anchor,probe)
        if root in assigned or probe in anchor:
            continue
        seen = {root:None}
        queue = deque([root])
        while queue:
            a,b = queue.popleft()
            scanned += 1
            for step,d in transitions[a]:
                c = ops[step].get(b,-1)
                after = (d,c)
                if c>=0 and after not in seen:
                    queue.append(after)
                    seen[after] = ((a,b),step)
            if scanned>=limit:
                break
        reached = sorted((b,(a,b)) for a,b in seen if a==anchor)
        if len(reached)>best["size"]:
            paths = []
            for b,state in reached:
                path = []
                while seen[state] is not None:
                    state,k = seen[state]
                    path.append(k)
                paths.append(dict(image=b,word=list(reversed(path))))
            best.update(size=len(reached),probe=probe,images=paths)
        assigned.update(seen)
        if scanned>=limit:
            best["capped"] = True
            break
    return best


def choose_suffixes(rows):
    candidates = {size:{} for size in range(1,9)}
    for panel,row in rows.items():
        for end in range(4,len(row)+1):
            for size in range(1,min(8,end-3)+1):
                start = end-size
                suffix = tuple(row[start:end])
                anchors = tuple(sorted(set(suffix)))
                candidates[size].setdefault(anchors,(panel,start,end,suffix))
    return candidates


def scan(rows,ops):
    deadline = time.monotonic()+30
    cases = choose_suffixes(rows)
    cache = {}
    complete = []
    for size, candidates in cases.items():
        checked,capped = 0,0
        best = dict(bound=1,length=size,first=None)
        for anchors,(p,s,e,suffix) in candidates.items():
            if time.monotonic()>=deadline:
                break
            if anchors not in cache:
                cache[anchors] = stabilizer(anchors,ops,83)
            result = cache[anchors]
            checked += 1
            capped += result["capped"]
            if result["size"]>best["bound"]:
                best.update(first=result,bound=result["size"],anchors=anchors,site=(p,s,e),suffix=suffix)
        if best["first"]:
            extra = stabilizer(tuple(sorted((*best["anchors"],best["first"]["probe"]))),ops,83)
            best.update(second=extra,bound=best["bound"]*extra["size"])
        best.update(checked=checked,total=len(candidates),capped=capped)
        complete.append(best)
    return complete


def positive():
    ops = [{a:(i+1 if a==i else i if a==i+1 else a) for a in range(4)}
           for i in range(3)]
    first = stabilizer((0,),ops,4)
    second = stabilizer((0,first["probe"]),ops,4)
    assert first["size"]*second["size"]==6
    states = list(itertools.permutations(range(4)))
    heads = [0,1,3]
    shuffles = [(0,2,1,3),(1,0,2,3),(1,2,3,0)]
    from_root = {(0,1,2,3)}
    stack = list(from_root)
    while stack:
        deck = stack.pop()
        for move in shuffles:
            state = tuple(deck[i] for i in move)
            if state not in from_root:
                from_root.add(state)
                stack.append(state)
    assert len(from_root)==24
    tails = set()
    for deck in states:
        values = []
        state = deck
        for _ in range(8):
            values.append(state[heads[0]])
            state = tuple(state[i] for i in shuffles[0])
        if values==[0]*8:
            tails.add(state)
    assert len(tails)==6
    return dict(first=first,second=second,physical_states=len(tails),heads=heads,shuffles=shuffles)


def negative():
    shifts = [{a:(a+s)%83 for a in range(83)} for s in (1,2,-1,-2)]
    for anchor in ((0,),(0,4),(13,41,50)):
        assert stabilizer(anchor,shifts,83)["size"]==1
    return True


def main():
    rows = read(CORPUS)["full"]
    assert sum(map(len,rows.values()))==1036
    plant,clock = positive(),negative()
    outcomes = []
    for policy,windows in POLICIES.items():
        for trim in (0,1):
            start = time.monotonic()
            ops = window_maps(rows,windows,trim)
            result = scan(rows,ops)
            print(policy,trim,[c["bound"] for c in result],
                  [c.get("site") for c in result if c["bound"]>1],
                  round(time.monotonic()-start,3),flush=True)
            outcomes.append(dict(policy=policy,windows=windows,trim=trim,cases=result,
                                 wall=time.monotonic()-start))
    files = (CORPUS,PRIOR,HERE/"PLAN.md",Path(__file__))
    receipt = dict(cases=outcomes,plant=plant,clock=clock,
                   hashes={p.relative_to(ROOT).as_posix():sha(p) for p in files})
    with (HERE/"result.json").open("x",encoding="utf-8") as out:
        json.dump(receipt,out,separators=(",",":"))


if __name__=="__main__":
    main()
