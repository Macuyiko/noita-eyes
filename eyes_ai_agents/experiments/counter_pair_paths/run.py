"""Pair-consistency screen on the common opposite-swap path."""

import json
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.counter_path_sat.run import CORPUS,INVERSE,P,plant,sha


IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
MODEL=HERE.parent/"counter_path_sat/run.py"


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out","--entrypoint",entry,IMAGE]


def extract(raw):
    lines=[list(map(int,line.split())) for line in raw.splitlines()]
    labels=("nodes","independent","coupled","empty_pairs","single_edges","arc_edges","passes")
    assert len(lines)==1+P+5
    summary=dict(zip(labels,lines[0],strict=True))
    domain=[a+(b<<64) for a,b in lines[1:P+1]]
    samples=[]
    for x,y,*values in lines[P+1:]:
        samples.append(dict(cards=[x,y],relation=[a+(b<<64) for a,b in zip(values[::2],values[1::2],strict=True)]))
    return dict(summary=summary,domains=domain,samples=samples)


def scan(rows,tag):
    lines=[str(len(rows)),*(" ".join(map(str,[len(row),*row])) for row in rows)]
    execution=subprocess.run(tool("/out/scan"),input="\n".join(lines)+"\n",text=True,capture_output=True,
                             check=True,timeout=180)
    data=extract(execution.stdout)
    print(tag,data["summary"],flush=True)
    return data


def main():
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    controls=[plant(list(map(len,rows)),112501,1)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    for p in controls:
        p["report"]=scan(p["rows"],p["seed"])
        actual=[INVERSE[p["root"].index(x)] for x in range(P)]
        assert all(mask>>x&1 for mask,x in zip(p["report"]["domains"],actual,strict=True))
        assert all(pair["relation"][actual[x]]>>actual[y]&1 for pair in p["report"]["samples"]
                   for x,y in [pair["cards"]])
    scopes={}
    for cut in (0,1):
        scopes[cut]=scan([row[cut:] for row in rows],f"eyes_{cut}")
    report=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),
                native_sha256=sha(HERE/"scan.cpp"),binary_sha256=sha(HERE/"scan"),
                model_sha256=sha(MODEL),controls=controls,scopes=scopes,
                prior_exposure=True,coordinates="zero-based header-inclusive; pair positions in fixed path order")
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
