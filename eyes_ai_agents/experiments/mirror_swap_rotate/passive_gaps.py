import json
import runpy
import subprocess
from collections import Counter
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def main():
    prior=(HERE/"shared_heads.json").read_bytes()
    context=json.loads(prior)
    core=runpy.run_path(str(HERE/"run.py"))
    sha=core["sha"]
    raw=(ROOT/"data/corpus.json").read_bytes()
    assert context["corpus_sha256"]==sha(raw)
    rows=list(json.loads(raw)["full"].values())
    subprocess.run(core["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","passive_gaps.cpp","-o","passive_gaps"],
                   check=True,timeout=90)
    def trial(rows,keys):
        emit=lambda line:" ".join(map(str,line))+"\n"
        inp="".join(emit([len(row),*row]) for row in rows)+emit([context["passes"]])
        inp+="".join(emit(key) for key in keys)
        result=subprocess.run(core["cmd"]("/out/passive_gaps"),input=inp,text=True,capture_output=True,
                              check=True,timeout=240)
        return [list(map(int,line.split())) for line in result.stdout.splitlines()]

    base=json.loads((HERE/"result.json").read_bytes())
    for p in base["plants"]:
        assert trial(p["rows"],[p["key"]])[0][0]==1
    records={}
    for tag,states in context["results"].items():
        cases=[c[:3] for c in states if c[-1]>0]
        frame=rows if tag.startswith("ordinary") else [r[1:] for r in rows]
        received=trial(frame,cases)
        assert len(received)==len(cases)
        records[tag]=[[*k,*proof] for k,proof in zip(cases,received,strict=True)]
        print(tag,Counter(r[0] for r in received),"max_minimum_passive_hits",
              max(r[1] for r in received),flush=True)
    report=dict(corpus_sha256=sha(raw), shared_heads_sha256=sha(prior),
                compiler_sources={file:sha((HERE/file).read_bytes()) for file in
                                  ("shared_heads.cpp","passive_gaps.cpp","passive_gaps.py")},
                results=records)
    (HERE/"passive_gaps.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
