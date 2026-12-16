import hashlib
import itertools
import json
import runpy
from collections import Counter
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
record = runpy.run_path(str(HERE/"run.py"))
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sparse_add(a,b,factor):
    result = dict(a)
    for i,v in b.items():
        w = (result.get(i,0)+factor*v)%P
        if w:
            result[i] = w
        else:
            result.pop(i,None)
    return result


def row(terms):
    out = Counter()
    for c,v in terms:
        out[c] += v
    return {i:x%P for i,x in out.items() if x%P}


def feed(state,terms):
    value = dict(terms)
    for i,previous in state.items():
        if i in value:
            value = sparse_add(value,previous,-value[i])
    if value:
        j = min(value)
        inv = pow(value[j],-1,P)
        state[j] = {i:x*inv%P for i,x in value.items()}


def profiles(state):
    row = {i:{i:1} for i in range(P) if i not in state}
    for p in reversed(state):
        vec = {}
        for i,v in state[p].items():
            if i!=p:
                vec = sparse_add(vec,row[i],-v)
        row[p] = vec
    return row


def transition_row(trip,selected,identifiers):
    a,_,c = trip
    s = 42 if identifiers.get(trip) in selected else 1
    return row([(a,-s),(c,s)])


def displacement(left,right):
    return [row([(a,1),(b,-1),(c,-1),(d,1)])
            for (a,b),(c,d) in zip(itertools.pairwise(left),itertools.pairwise(right),strict=True)]


def test(entry,rows,windows,structure):
    pos = {v:j for j,v in enumerate(structure["available"])}
    i,j = entry["offsets"]
    first,second = windows[2]["cells"]
    a,b = [rows[p][start+i:start+j+1] for p,start,_ in (first,second)]
    assert a[0]==a[-1] and b[0]==b[-1] and 8<=j-i<=13
    pairs = [tuple(tuple(s[t-2:t+1]) for s in (a,b)) for t in range(2,len(a))]
    needed = sorted({pos[w] for p in pairs for w in p if w in pos})
    assert needed==entry["scope"]
    previous = []
    for table in structure["scopes"]:
        start,end = table["relative"]
        if table["window"]==2 and i<=start<=end<=j:
            previous.append((set(table["flags"]),{frozenset(mask["on"]) for mask in table["cases"][0]["accepted"]}))
    forced = set(needed)&structure["units"]
    choices = []
    for p in pairs:
        options = [set()]
        for w in p:
            if w in pos and pos[w] not in forced and p.count(w)==1:
                options.append({pos[w]})
        choices.append((set(pos[w] for w in p if w in pos),options))
    known_ranks = {}
    x,y = [rows[p][s:e] for p,s,e in windows[0]["cells"]]
    for delta in displacement(x,y):
        feed(known_ranks,delta)
    possible = {frozenset()}
    already = set()
    for labels,opts in choices:
        frontier = set()
        must_agree = labels&already
        for old in possible:
            for option in opts:
                if old&must_agree==option&must_agree:
                    frontier.add(old|option)
        possible = frontier
        already.update(labels)
    filtered = [s for s in possible if all(s&variables in masks for variables,masks in previous)]
    all_counts = Counter()
    survives = set()
    needed_gaps = displacement(a,b)
    for mask in filtered:
        active = known_ranks.copy()
        for w,v in pairs:
            feed(active,sparse_add(transition_row(w,mask,pos),transition_row(v,mask,pos),-1))
        for k in sorted(mask):
            x,y,z = structure["available"][k]
            feed(active,row([(x,1),(y,-2),(z,1)]))
        rank = profiles(active)
        if len({tuple(sorted(v.items())) for v in rank.values()})<P:
            all_counts["rank_collision"] += 1
        else:
            for r in needed_gaps:
                function = {}
                for x,v in r.items():
                    function = sparse_add(function,rank[x],v)
                if not function:
                    all_counts["state_collision"] += 1
                    break
            else:
                all_counts["survives"] += 1
                survives.add(mask)
    assert dict(all_counts)==entry["counts"]
    assert survives=={frozenset(x) for x in entry["survives"]}
    for c in entry["clauses"]:
        assert 1<=len(c)<=3 and all(abs(v)-1 in needed for v in c)
        assert all(any((abs(v)-1 in m)==(v>0) for v in c) for m in survives)
    return len(filtered)


def main():
    path = HERE/"result.json"
    saved = read(path)
    for rel,digest in saved["hashes"].items():
        assert sha(ROOT/rel)==digest
    rows = read(ROOT/"data/corpus.json")["full"]
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    windows = read(HERE.parent/"landing_skip_translation_states/result.json")["cases"][-1]["windows"]
    init = record["prepare"](rows,loc,windows)
    (p,a,b),(q,c,d) = windows[2]["cells"]
    pair = list(zip(rows[p][a:b],rows[q][c:d],strict=True))
    assert [e["offsets"] for e in saved["entries"]]==[[i,j] for i,j in itertools.combinations(range(len(pair)),2)
        if 8<=j-i<=13 and pair[i]==pair[j]]
    tests = [test(e,rows,windows,init) for e in saved["entries"]]
    pool = sorted({tuple(c) for e in saved["entries"] for c in e["clauses"]})
    with Solver(name="g4",bootstrap_with=init["clauses"]) as solver:
        assert solver.solve()
        fresh = [list(c) for c in pool if solver.solve(assumptions=[-v for v in c])]
    assert fresh==saved["gained"]
    audit = dict(status="PASS",tested=tests,new=len(fresh),result_sha256=sha(path),
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
