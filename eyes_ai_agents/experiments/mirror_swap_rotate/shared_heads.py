import hashlib
import json
import runpy
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PASSES = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(rows, cases, helper):
    form = lambda row:" ".join(map(str,row))+"\n"
    source = "".join(form([len(r),*r]) for r in rows)+form([PASSES])
    source += "".join(form(v) for v in cases)
    output = subprocess.run(helper["cmd"]("/out/shared_heads"), input=source, text=True,
                            capture_output=True,check=True,timeout=180)
    return list(map(int,output.stdout.split()))


def main():
    base = (HERE/"result.json").read_bytes()
    pairs = (HERE/"paired.json").read_bytes()
    controls = json.loads(base)
    prior = json.loads(pairs)
    assert prior["prior_sha256"]==sha(base)
    raw = (ROOT/"data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    assert sum(map(len,rows))==1036 and controls["corpus_sha256"]==sha(raw)
    helper = runpy.run_path(str(HERE/"run.py"))
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","shared_heads.cpp","-o","shared_heads"],
                   check=True,timeout=90)
    for control in controls["plants"]:
        assert run(control["rows"],[control["key"]],helper)[0]>0
    results = {}
    for tag in ("ordinary37","external37","ordinary","external"):
        scope = rows if tag.startswith("ordinary") else [r[1:] for r in rows]
        keys = [row[:3] for row in prior["cases"][tag] if row[-1][-1]==2]
        states = run(scope,keys,helper)
        assert len(keys)==len(states)
        results[tag] = [[*p,s] for p,s in zip(keys,states,strict=True)]
        print(tag,Counter(n<0 for n in states),Counter(states),flush=True)
    report = dict(corpus_sha256=sha(raw), base_sha256=sha(base), pairs_sha256=sha(pairs),
                  source_sha256=sha(Path(__file__).read_bytes()), code_sha256=sha((HERE/"shared_heads.cpp").read_bytes()),
                  prior_exposure=True, passes=PASSES, results=results)
    (HERE/"shared_heads.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
