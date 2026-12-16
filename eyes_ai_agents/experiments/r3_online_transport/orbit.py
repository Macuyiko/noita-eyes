"""Prune impossible label orbits of equally spaced trigger trains."""

import json
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from learn import CORPUS, HERE, ROOT, TRANSPORT, digest
from search import SETTINGS, attempt, bit_flags, get_rules


def rules_for(rows):
    output = []
    for p,row in enumerate(rows):
        for gap in range(1,(len(row)-2)//2+1):
            earlier = {}
            for start in range(len(row)-1-2*gap,0,-1):
                successors, predecessors = {},{}
                for end in range(start+gap,len(row),gap):
                    before,after = row[end-gap],row[end]
                    valid = successors.setdefault(before,after) == after and predecessors.setdefault(after,before) == before
                    if not valid:
                        if earlier.get(start+gap,len(row))>end:
                            output.append([p,start,end,gap])
                        earlier[start] = end
                        break
    return output


def add_orbits(rules,clauses,k):
    result = defaultdict(list,{cut:entries.copy() for cut,entries in rules.items()})
    every_landing = (1<<83)-(1<<k)
    for p,a,b,gap in clauses:
        window = ((1<<(b-a+1))-1)<<a
        flags = bit_flags(range(a,b+1,gap))
        result[b].append((every_landing,[(p,window,flags)]))
    return result


def main():
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    path = TRANSPORT/"result.json"
    controls = json.loads(path.read_bytes())["controls"]
    first,local = (json.loads((HERE/name).read_bytes()) for name in ("learned.json","local.json"))
    corpus_clauses = rules_for(rows)
    print("clauses",len(corpus_clauses),"gaps",len({r[3] for r in corpus_clauses}),flush=True)
    target = [(f"width{k}_stride{s}",rows,k,s,(1<<83)-(1<<k),True,corpus_clauses) for k,s in SETTINGS]
    for i,f in enumerate(controls):
        clauses = rules_for(f["rows"])
        for p,a,b,gap in clauses:
            actual = [t for t in range(a,b+1) if f["tapes"][p][t-1]==0]
            assert actual != list(range(a,b+1,gap))
        target.append((f"plant{i}",f["rows"],f["k"],f["s"],1<<f["g"].index(0),False,clauses))
    outcome = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        queue = {}
        for name,r,k,s,landing,real,clauses in target:
            old = get_rules(r,k,s,real,first["rules"],local["local"])
            newer = add_orbits(old,clauses,k)
            queue[pool.submit(attempt,r,k,s,landing,"learned",newer)] = name,len(clauses)
        for task in as_completed(queue):
            name,n = queue[task]
            result = task.result()
            outcome[name] = dict(clauses=n,search=result)
            print(name,n,result["stop"],result["nodes"],result["counters"]["peak"],
                  result["counters"]["learned_rejections"],bool(result["schedules"]),flush=True)
    files = (CORPUS,path,HERE/"learned.json",HERE/"local.json",Path(__file__),HERE/"search.py",HERE/"ORBIT_PLAN.md")
    receipt = dict(clauses=corpus_clauses,per_gap=Counter(v[3] for v in corpus_clauses),outcomes=outcome,
                   hashes={str(p.relative_to(ROOT)):digest(p) for p in files})
    (HERE/"orbit.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
