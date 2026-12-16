import itertools,json,hashlib
from pathlib import Path
from seven_two_rings import build,policy,rows,src,prior
here=Path(__file__).parent
def opening():
    extra=[]
    for p,q in itertools.combinations(rows,2):
        for t,(a,b) in enumerate(zip(rows[p][1:],rows[q][1:]),1):
            if a!=b:break
            extra.append(((p,t),(q,t)))
    return extra
if __name__=="__main__":
    results=[];core=policy();op=opening()
    for name,constraints in [("all_openings",op),("first_body_cell",[v for v in op if v[0][1]==1])]:
        links=core+constraints
        for n in [31]+[i for i in range(41,0,-1) if i!=31]:
            r=build(rows,links,n,6,"binary")
            results.append(dict(policy=name,**r))
            if "ring" in r:break
        print(name,[(r["sizes"],r["status"]) for r in results if r["policy"]==name and r["status"]!="INFEASIBLE"],flush=True)
    files=(Path(__file__),here/"seven_two_rings.py",src,prior)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=results,scope="Common two-ring layout, arbitrary two starting alignments, ordinary advance1 for every body input; openings imposed through literal first divergence only.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
