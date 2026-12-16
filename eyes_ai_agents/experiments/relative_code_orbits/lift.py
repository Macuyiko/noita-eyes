"""Try to reconstruct a projective chart from a frozen canonical code table."""
import json
from collections import Counter
from itertools import combinations

from run import HERE,ROOT,PRIOR,BOOKS,read_book,sha,requests,cross


def available(needs,frames):
    selected={g for g,v in needs.items() if len(v)>1}
    for f,v in frames.items():
        if len(v)>1:
            selected.update(g for g,_ in v)
    return selected


def choose(equations,mode):
    seed={s for g in equations for s in combinations(g,3)
          if mode=="projective" or 83 in s}
    if not seed:
        return None,0
    max_cover=0
    winner=None
    for s in sorted(seed):
        reached=set(s)
        while True:
            size=len(reached)
            for g in equations:
                if len(reached.intersection(g))>=3:
                    reached.update(g)
            if len(reached)==size:
                break
        if len(reached)>max_cover:
            winner,max_cover=s,len(reached)
        if len(reached)==(84 if mode=="ratio" else 83):
            break
    return winner,max_cover


def physical(equations,mode):
    ordered=sorted(equations)
    anchor,ceiling=choose(ordered,mode)
    if anchor is None:
        return dict(status="no-anchor",known=0)
    positions=dict(zip(anchor,(0,1,83),strict=True))
    steps=[]
    result=dict(anchor=anchor,ceiling=ceiling,steps=steps)
    old=-1
    while len(positions)>old:
        old=len(positions)
        for g in ordered:
            missing=[e for e in g if e not in positions]
            if len(missing)>1:
                continue
            target=equations[g]
            if not missing:
                where=cross([positions[x] for x in g])
                if where!=target:
                    result.update(status="conflict",reason=["equation",g,target,where])
                    return result
            else:
                x,=missing
                known={positions[e] for e in g if e!=x}
                candidates=[rank for rank in range(84) if rank not in known and
                            cross([rank if e==x else positions[e] for e in g])==target]
                assert len(candidates)==1
                r,=candidates
                if r in positions.values():
                    other=next(e for e,v in positions.items() if v==r)
                    result.update(status="conflict",reason=["collision",g,target,x,other,r])
                    return result
                positions[x]=r
                steps.append([list(g),target,x,r])
    n=len(positions)
    result.update(status="complete" if n==(84 if mode=="ratio" else 83) else "stalled",
                  known=n,ranks=sorted(positions.items()))
    return result


def main():
    prior=json.loads(PRIOR.read_bytes())
    root=(HERE/"result.json").read_bytes()
    current=json.loads(root)
    assert current["gate"] and all(x["status"]=="SAT" for x in current["results"].values())
    out={}
    for name,case in current["results"].items():
        toy=name.startswith("plant")
        if toy:
            mode=name.split("-")[1]
            fixture=prior["plants"][mode]
            rows=fixture["rows"]
            plain=fixture["truth"]["plaintext"]
        else:
            mode,lang,norm,i=name.split("-")
            text=read_book(ROOT/BOOKS[lang],norm)
            rows=prior["target"]
            plain=[text[s:s+len(row)-4] for s,row in zip(case["starts"],rows,strict=True)]
        needed,frames,_=requests(rows,plain,mode)
        assigned={tuple(g):x for g,x in case["canonical"]}
        selected=available(needed,frames)
        tests=dict(active=physical({g:assigned[g] for g in selected},mode),
                   complete_assignment=physical(assigned,mode))
        if toy:
            chart=fixture["chart"]
            correct={g:cross([chart[x] if x<83 else 83 for x in g]) for g in assigned}
            tests["generating"]=physical(correct,mode)
            assert tests["generating"]["status"]!="conflict"
        out[name]=tests
        print(name,{k:(r["status"],r.get("known"),len(r.get("steps",()))) for k,r in tests.items()},flush=True)
    summary={kind:dict(Counter(r[kind]["status"] for n,r in out.items() if not n.startswith("plant")))
             for kind in ("active","complete_assignment")}
    output=dict(parent_sha256=sha(root),code_sha256=sha((HERE/"lift.py").read_bytes()),results=out,summary=summary)
    (HERE/"lift.json").write_text(json.dumps(output,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
