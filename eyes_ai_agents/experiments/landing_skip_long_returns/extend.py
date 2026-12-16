import json
import runpy
import sys
from pathlib import Path

from pysat.card import CardEnc, EncType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJ = HERE.parent/"landing_skip_h1_projection"
sys.path.insert(0,str(PROJ))
previous = runpy.run_path(str(PROJ/"run.py"))
previous["archive"].__globals__["HERE"] = HERE
engine = runpy.run_path(str(HERE/"run.py"))
read,sha = engine["read"],engine["sha"]


def main():
    out = HERE/"extension.json"
    assert not out.exists()
    root = HERE/"result.json"
    audited = HERE/"audit.json"
    result,receipt = read(root),read(audited)
    assert receipt["status"]=="PASS" and receipt["result_sha256"]==sha(root)
    assert receipt["new"]==len(result["gained"])>=10
    rows = read(engine["CORPUS"])["full"]
    assert sum(map(len,rows.values()))==1036
    ties = read(engine["TIES"])["retained"]
    windows = read(engine["WINDOWS"])["cases"][-1]["windows"]
    init = engine["prepare"](rows,ties,windows)
    data = previous["driver"]["prepare"](rows,ties)
    _,pairs,labels,available,ids = data
    geom = previous["Geometry"](rows,data,windows,0)
    fixed = read(PROJ/"result.json")["chosen"]
    assert init["clauses"][-1]==(-fixed,)
    premise = init["clauses"][:-1]+list(map(tuple,result["gained"]))
    remain = set(init["retained"])
    cap = CardEnc.atmost(sorted(remain),bound=11,top_id=init["top"],encoding=EncType.seqcounter)
    response = previous["solve"](-1,premise,fixed,geom,pairs,labels,available,ids,remain,cap)
    deps = [root,audited,HERE/"PLAN.md",HERE/"run.py",PROJ/"run.py",PROJ/"result.json",PROJ/"audit.json",
            Path(__file__).resolve()]
    out.write_text(json.dumps(dict(response=response,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}),
        separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
