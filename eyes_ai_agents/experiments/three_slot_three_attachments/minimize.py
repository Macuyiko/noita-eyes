import json

from pool import actualize,build,next_reads
from run import CORPUS,HERE,read,sha,solver


def main():
    source = HERE/"pool.json"
    saved = read(source)["unrestricted"]
    body = read(CORPUS)["full"]["W3"][3:]
    model,types,arcs = build(body)
    n = len(body)
    terminals = [a for layer in arcs for (j,k),a in layer.items() if j==n and k in (2,3)]
    model.add(sum(terminals)<=saved["observed_nonroot"])
    model.minimize(sum(terminals))
    word,third = saved["word"],saved["third"]
    for i,(u,j) in enumerate(zip(word,next_reads(word),strict=True)):
        kind = 0 if u==0 else third[u]+1
        for k,a in enumerate(types[i]):
            model.add_hint(a,k==kind)
        for (target,k),arc in arcs[i].items():
            model.add_hint(arc,bool(kind and k==kind and target==j))
    result,sat = solver(model,"pool_minimum",35,8)
    if result["status"] in ("OPTIMAL","FEASIBLE"):
        result.update(actualize(body,types,arcs,sat,None))
        assert result["observed_nonroot"]==sat.objective_value
        result["bound"] = sat.best_objective_bound
    print("minimum",result["status"],result.get("observed_nonroot"),result.get("bound"),flush=True)
    refs = (source,CORPUS,HERE/"MIN_PLAN.md",HERE/"minimize.py")
    result["hashes"] = {p.name:sha(p) for p in refs}
    (HERE/"minimize.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
