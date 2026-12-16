import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
settings = runpy.run_path(str(HERE/"run.py"))
prior,driver = settings["prior"],settings["driver"]
read,sha = settings["read"],settings["sha"]


def main():
    path = HERE/"h1.json"
    assert not path.exists()
    before = HERE/"result.json"
    previous = read(before)
    old = previous["target"][0][1]
    assert old["which"]==0 and old["status"]=="UNKNOWN_TIME"
    assert read(HERE/"audit.json")["result_sha256"]==sha(before)
    extra = read(HERE/"chords_audit.json")
    assert extra["status"]=="PASS" and extra["result_sha256"]==sha(HERE/"chords.json")
    assert len(extra["H1_new"])==3 and all(len(c)==1 for c in extra["H1_new"])
    lib,logs,audit,short = [prior[p]/file for p,file in [
        ("LOW","result.json"),("LOG","result.json"),("LOG","audit.json"),("SHORT","result.json")]]
    rows = read(driver["CORPUS"])["full"]
    loc = read(driver["POLICY"])["retained"]
    returns = read(short)["cases"][-1]
    case,base,bank = prior["context"](rows,loc,read(lib)["cases"][-1],read(logs)["cases"][-1],
        read(audit)["cases"][-1],returns,2)
    shared = [tuple(c["clause"]) for group in read(prior["HERE"]/"result.json")["target"] for f in group for c in f["fresh"]]
    context = case,base+[tuple(c) for c in extra["H1_new"]],bank
    windows = read(prior["TRANS"]/"result.json")["cases"][-1]["windows"]
    drift = read(prior["DRIFT"])["cases"][-1]
    outcome = settings["solve"]("h1",0,10,rows,loc,windows,context,returns,drift,shared,
                                 [tuple(c["clause"]) for c in old["new"]])
    deps = [HERE/"PLAN.md",HERE/"H1_PLAN.md",HERE/"chords.json",HERE/"chords_audit.json",before,
            HERE/"audit.json",HERE/"run.py",HERE/"geometry.py",Path(__file__).resolve()]
    path.write_text(json.dumps(dict(outcome=outcome,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}),
        separators=(",",":"))+"\n",encoding="ascii")


if __name__=="__main__":
    main()
