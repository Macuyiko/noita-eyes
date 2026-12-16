import hashlib
import itertools
import json
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json","experiments/caboose_flanks/continuation.json",
         "experiments/xgak_policy_closure/result.json","experiments/caboose_gap_swaps/PLAN.md",
         "experiments/caboose_gap_swaps/run.py"]
COPIES = [("E2",45),("E2",80),("W1",40),("W1",70)]


def build(rows,boundary,mode,legacy):
    before = [[rows[n][t+k] for k in range(boundary)] for n,t in COPIES]
    after = [[rows[n][t+k+2*(n=="W1")] for k in range(boundary,24)] for n,t in COPIES]
    skipped = [rows[n][t+boundary:t+boundary+2] for n,t in COPIES[2:]]
    solver = z3.Solver()
    solver.set(timeout=5000)
    positions = [{v:z3.Int(f"p{i}_{v}") for v in sorted(set(before[i]+after[i]+(skipped[i-2] if i>=2 else [])))}
                 for i in range(4)]
    for p in positions:
        solver.add(z3.Distinct(*p.values()),*(z3.And(0<=v,v<83) for v in p.values()))
    h,j,a,b = z3.Ints("h j a b")
    solver.add(h==0,a==1)
    if mode=="same":
        solver.add(j==h,b==a)
    elif mode=="hub":
        solver.add(j==2,b==a)
    else:
        solver.add(j==2,b==3)
    def swap(x,u,v):
        return z3.If(x==u,v,z3.If(x==v,u,x))
    def final(i,v):
        x = positions[i][v]
        return swap(swap(x,h,a),j,b) if i>=2 else x
    for i in range(1,4):
        for x,y in zip(before[0],before[i],strict=True):
            solver.add(positions[0][x]==positions[i][y])
        for x,y in zip(after[0],after[i],strict=True):
            solver.add(final(0,x)==final(i,y))
    for i,(x,y) in enumerate(skipped,2):
        solver.add(positions[i][x]==h,swap(positions[i][y],h,a)==j)
    if legacy and boundary==11:
        solver.add(positions[0][after[0][0]]==h)
    # At each gap, neither partner is one of the fixed gap heads.
    # If the early first post-gap head equals h, it is also readable.
    if legacy and boundary==12:
        assert before[0][11]==rows["E2"][56] and before[2][11]==rows["W1"][51]
    status = solver.check()
    result = dict(status=str(status))
    if status==z3.unknown:
        result["reason"] = solver.reason_unknown()
    if status==z3.sat:
        model = solver.model()
        value = lambda x:model.eval(x,model_completion=True).as_long()
        result["swaps"] = [[value(h),value(a)],[value(j),value(b)]]
        result["slots"] = [{v:value(x) for v,x in p.items()} for p in positions]
    return result


def main():
    corpus,prior,policies = [json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows = corpus["full"]
    assert sum(map(len,rows.values()))==1036
    assert [c["boundary"] for c in prior["cases"]]==[11,12]
    for p in policies["policies"]:
        if p["name"] in ("full139","P4","P4_data"):
            assert any(["W1",50] in g and ["E2",55] in g for g in p["groups"])
    results = []
    for boundary,mode,legacy in itertools.product((11,12),("same","hub","two"),(False,True)):
        result = build(rows,boundary,mode,legacy)
        results.append(dict(boundary=boundary,mode=mode,legacy=legacy,**result))
        print(boundary,mode,legacy,result["status"])
    hashes = {p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results),indent=2)+"\n")


if __name__=="__main__":
    main()
