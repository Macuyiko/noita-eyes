"""Keep one head-zero landing slot across all trigger-delimited segments."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
PRIOR = HERE.parent/"r3_shape_recovery"
P = 83
OPENINGS = (("E1","W1",49),("E4","E5",43))


def bits(mask):
    while mask:
        bit = mask&-mask
        yield bit.bit_length()-1
        mask -= bit


def matching(dom,n):
    if 0 in dom.values():
        return None
    owner = [-1]*n
    for c in sorted(dom,key=lambda x:(dom[x].bit_count(),x)):
        seen = 0

        def put(a):
            nonlocal seen
            for r in bits(dom[a]&~seen):
                bit = 1<<r
                if seen&bit:
                    continue
                seen |= bit
                if owner[r] < 0 or put(owner[r]):
                    owner[r] = a
                    return True
            return False

        if not put(c):
            return None
    return owner


def support(dom,n,mark):
    owner = matching(dom,n)
    if owner is None:
        return 0
    if mark is None:
        return (1<<n)-1
    reachable = sum(1<<r for r,c in enumerate(owner) if c < 0 or c == mark)
    todo = [(1<<r,dom[c]) for r,c in enumerate(owner) if c >= 0 and c != mark]
    while True:
        extend = 0
        pending = []
        for r,m in todo:
            if m&reachable:
                extend |= r
            else:
                pending.append((r,m))
        if not extend:
            break
        reachable |= extend
        todo = pending
    return dom[mark]&reachable


def census(cols,k,s,n=P,witnesses=False):
    full = (1<<n)-1
    landing = full^((1<<k)-1)
    count = len(cols)
    reachable = [landing]+[0]*count
    phase = [sum(1<<((t*s+h)%n) for h in range(1,k)) for t in range(n)]
    terminal = 0
    counts = [0,0,0]
    records = []
    for start in range(count+1):
        admissible = reachable[start]
        if not admissible:
            continue
        counts[0] += 1
        if start == count:
            terminal |= admissible
            break
        mark = cols[start-1][0] if start else None
        domains = {mark:admissible} if start else {}
        for t in range(start,count):
            variable = (t-start)%n
            col = cols[t]
            if len(col) == 1:
                c = col[0]
                forced = domains | {c:domains.get(c,full)&(1<<((variable*s)%n))}
                good = admissible&support(forced,n,mark)
                if good:
                    reachable[t+1] |= good
                    counts[1] += 1
                if witnesses:
                    records.append([start,t+1,"trigger",good])
            for c in col:
                domains[c] = domains.get(c,full)&phase[variable]
            if t == count-1:
                good = admissible&support(domains,n,mark)
                terminal |= good
                if witnesses:
                    records.append([start,t+1,"ordinary",good])
            elif matching(domains,n) is None:
                break
            counts[2] += 1
    return dict(slots=list(bits(terminal)),frontier=reachable,counts=counts,segments=records)


def gather(rows):
    for name,row in rows.items():
        yield name,[[c] for c in row]
    for a,b,last in OPENINGS:
        yield f"{a}-{b}",[sorted(set(c)) for c in zip(rows[a][:last],rows[b][:last],strict=True)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    raw = json.loads(CORPUS.read_bytes())
    rows = {p:raw["full"][p][1:] for p in raw["names"]}
    assert sum(map(len,rows.values())) == 1027
    result = {}
    for k in (27,37):
        family = {}
        for s in [s for s in range(1,P) if all((h-s)%P >= k for h in range(1,k))]:
            projections = {p:census(cols,k,s) for p,cols in gather(rows)}
            common = sorted(set.intersection(*(set(v["slots"]) for v in projections.values())))
            family[s] = dict(landings=common,panels=projections)
        result[k] = family
        print(k,len(family),sum(len(r["landings"]) for r in family.values()),
              [(s,len(g["landings"])) for s,g in family.items()],flush=True)
    controls = []
    for i in range(2):
        prior = json.loads((PRIOR/f"{i}.json").read_bytes())
        landing = prior["updates"][1].index(0)
        panels = dict(gather(prior["ciphertext"]))
        probes = {p:census(cols,37,37,witnesses=True) for p,cols in panels.items()}
        for p,grid in probes.items():
            tape = prior["tapes"][p.split("-")[0]][:len(panels[p])]
            ends = [r+1 for r,h in enumerate(tape) if h == 0]
            current = 0
            reachable = {(a,b,f):m for a,b,f,m in grid["segments"]}
            for end in ends:
                assert reachable[current,end,"trigger"] >> landing & 1
                current = end
            if current < len(tape):
                assert reachable[current,len(tape),"ordinary"] >> landing & 1
            assert landing in grid["slots"]
            # Remove verbose segment witnesses after checking the true path.
            del grid["segments"]
        controls.append(dict(landing=landing,projections=probes))
    files = (CORPUS,Path(__file__),HERE/"PLAN.md",PRIOR/"0.json",PRIOR/"1.json")
    payload = dict(target=result,controls=controls,
                   hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files})
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
