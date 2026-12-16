"""Join the possible second triggers through one common positional map."""

import json
from pathlib import Path
from time import monotonic

from lazy import CORPUS,HERE,ROOT,SOURCE,Lazy,bits,digest,pycryptosat,tape
from encode import turn
from main import cohort


def options(rows,root,k,s,d):
    n = len(root)
    inverse = [root.index(c) for c in range(n)]
    outside = (1<<n)-1
    allowed = {j:(outside^(1<<d)) if j else 1<<d for j in range(n)}
    answer = []
    for row in rows:
        first = None
        for t,c in enumerate(row[1:],1):
            h = (inverse[c]-(t-1)*s)%n
            if not h:
                first = t
                break
            if h>=k:
                return None
        domains = {}
        paths = []
        if first is None:
            answer.append((first,[(None,{})]))
            continue
        for t in range(first+1,len(row)):
            c = row[t]
            p = (inverse[c]-(first-1)*s)%n
            offset = (t-first-1)*s%n
            available = domains.get(p,allowed[p])
            out = domains | {p:available & (1<<offset)}
            if cohort.matching(out,n) is not None:
                paths.append((t,out))
            ordinary = turn((1<<k)-2,offset,n)
            domains[p] = available & ordinary
            if cohort.matching(domains,n) is None:
                break
        else:
            paths.append((None,domains.copy()))
        answer.append((first,paths))
    return answer


def as_model(rows,root,k,s,d):
    master = Lazy(rows,root,k,s,d,with_static=False)
    links = options(rows,root,k,s,d)
    conditions = []
    if links is None:
        return master,None
    for first,choices in links:
        levels = []
        for t,domains in choices:
            choice = master.cnf.variable()
            levels.append((t,choice))
            for i,mask in domains.items():
                master.cnf.push(-choice,*(master.gamma[i].selector[j] for j in bits(mask)))
        master.cnf.push(*(q for _,q in levels))
        master.cnf.amo([q for _,q in levels])
        conditions.append((first,levels))
    return master,conditions


def retrieve(master,choices,sat):
    gam = []
    for m in master.gamma.values():
        [j] = [p for p,v in m.selector.items() if sat[v]]
        gam.append(j)
    found = []
    for first,arcs in choices:
        [next_] = [t for t,var in arcs if sat[var]]
        found.append(next_)
    return gam,found


def trial(f):
    n,k,s = 83,f["k"],f["s"]
    rows,root = f["rows"][:7],f["root"]
    assert sum(len(r)-1 for r in rows)==795
    d = f["g"].index(0)
    start = monotonic()
    master,alternatives = as_model(rows,root,k,s,d)
    assert alternatives is not None
    solver = pycryptosat.Solver(threads=16)
    solver.add_clauses([list(v) for v in master.cnf.data])
    out = []
    for p,(first,arcs) in enumerate(alternatives):
        records = []
        for raw,v in arcs:
            r = dict(at=raw)
            remaining = min(1,45-(monotonic()-start))
            if remaining<=0:
                r["status"] = "BUDGET"
            else:
                sat,key = solver.solve(assumptions=[v],time_limit=remaining)
                r["status"] = "SAT" if sat is True else "UNSAT" if sat is False else "UNKNOWN"
                if sat:
                    gamma,predicted = retrieve(master,alternatives,key)
                    assert predicted[p]==raw
                    heard = tape(rows,root,gamma,k,s)
                    for q,next_ in enumerate(predicted):
                        flags = [t for t,v in enumerate(heard[q],1) if v==0]
                        if next_ is None:
                            assert len(flags)<=1 and len(heard[q])==len(rows[q])-1
                        else:
                            assert flags[1]==next_
                    r.update(gamma=gamma,events=predicted)
            records.append(r)
        out.append(dict(first=first,possibilities=records))
    return dict(panels=out,variables=master.cnf.vars,clauses=master.cnf.clauses,seconds=monotonic()-start)


def main():
    assert sum(map(len,json.loads(CORPUS.read_bytes())["full"].values()))==1036
    source = json.loads(SOURCE.read_bytes())["controls"][:2]
    found = []
    for i,f in enumerate(source):
        r = trial(f)
        found.append(r)
        print(i,round(r["seconds"],3),[(len(p["possibilities"]),sum(x["status"]=="SAT" for x in p["possibilities"]))
                                       for p in r["panels"]],flush=True)
    deps = (SOURCE,CORPUS,Path(__file__),HERE/"SECOND_PLAN.md",HERE/"lazy.py")
    receipt = dict(cases=found,hashes={str(p.relative_to(ROOT)):digest(p) for p in deps})
    (HERE/"second.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
