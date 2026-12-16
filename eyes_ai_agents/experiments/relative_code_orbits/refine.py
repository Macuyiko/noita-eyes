"""Learn clauses from chart reconstruction contradictions."""
import json

from pysat.solvers import Cadical195

from run import HERE,ROOT,PRIOR,BOOKS,read_book,requests,build,cross,sha
from lift import physical


def certificate(trace):
    support={x:set() for x in trace["anchor"]}
    for quad,val,new,rank in trace["steps"]:
        g=tuple(quad)
        support[new]={g}.union(*(support[x] for x in g if x!=new))
    kind,quad,*other=trace["reason"]
    quad=tuple(quad)
    values={quad}
    if kind=="collision":
        col=other[2]
        values.update(support[col])
    for point in quad:
        if point in support:
            values.update(support[point])
    return values


def solve(rows,mode,plain,letters,limit=128):
    expected,frames,_=requests(rows,plain,mode)
    _,_,values,clauses,_,_=build(expected,frames,letters)
    retained=[]
    best=0
    with Cadical195(bootstrap_with=clauses) as solver:
        for step in range(limit+1):
            solver.conf_budget(30_000)
            status=solver.solve_limited()
            if status is not True:
                return dict(status="UNKNOWN" if status is None else "UNSAT_NATIVE",
                            cuts=retained,stats=solver.accum_stats(),max_derived=best)
            model=set(solver.get_model())
            proposed={g:z for (g,z),v in values.items() if v in model}
            result=physical(proposed,mode)
            best=max(best,len(result["steps"]))
            if result["status"]!="conflict":
                if result["status"]!="complete":
                    return dict(status="stalled",cuts=retained,trace=result,stats=solver.accum_stats())
                ranks=dict(result["ranks"])
                # Physical chart is fixed. Unify the required letters of every observed code,
                # independent of the SAT table's arbitrary singleton owners.
                used={}
                failure=None
                for g,req in sorted(expected.items()):
                    for shape,letter in sorted(req):
                        z=cross([ranks[g[j]] for j in shape])
                        if z in used and used[z]!=letter:
                            failure=[z,used[z],letter]
                            break
                        used[z]=letter
                    if failure:
                        break
                return dict(status="exact" if failure is None else "fixed_chart_rejected",
                            conflicts=failure,trace=result,cuts=retained,stats=solver.accum_stats(),
                            key_sha256=sha(bytes(ranks[j] for j in range(83))))
            if step==limit:
                return dict(status="LIMIT",cuts=retained,max_derived=best,stats=solver.accum_stats())
            support=sorted(certificate(result))
            cut=[(list(g),proposed[g]) for g in support]
            assert cut
            solver.add_clause([-values[tuple(g),v] for g,v in cut])
            retained.append(dict(cut=cut,trace=result))


def main():
    input_bytes=PRIOR.read_bytes()
    prior=json.loads(input_bytes)
    control=prior["plants"]["ratio"]
    chars=sorted(set(read_book(ROOT/BOOKS["en"],"spaces")))
    fitted=solve(control["rows"],"ratio",control["truth"]["plaintext"],chars)
    gate=False
    if fitted["status"]=="exact":
        table=dict(fitted["trace"]["ranks"])
        chart=control["chart"]
        a,b,_=fitted["trace"]["anchor"]
        factor=pow((chart[b]-chart[a])%83,-1,83)
        gate=all((rank-chart[a])*factor%83==table[i] for i,rank in enumerate(chart))
    result=dict(gate=gate,plant=fitted,prior_sha256=sha(input_bytes),
                code_sha256=sha((HERE/"refine.py").read_bytes()))
    if gate:
        result["target"]={}
        for name,item in prior["sources"].items():
            mode,lang,norm=name.split("-")
            if mode!="ratio":
                continue
            text=read_book(ROOT/BOOKS[lang],norm)
            for i,w in enumerate(item["witnesses"]):
                rows=prior["target"]
                plain=[text[s:s+len(r)-4] for s,r in zip(w["starts"],rows,strict=True)]
                result["target"][f"{name}-{i}"]=solve(rows,mode,plain,sorted(set(text)))
    (HERE/"refinement.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(fitted["status"],len(fitted["cuts"]),fitted.get("max_derived"),gate,flush=True)


if __name__=="__main__":
    main()
