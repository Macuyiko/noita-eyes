"""Check small path components in all surviving opposite-offset descriptions."""

from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.counter_rotating_swaps.run import CORPUS,IMAGE,P,maxwidth,plant,sha


PRIOR=HERE.parent/"counter_rotating_swaps/result.json"
INCLUDED=HERE.parent/"counter_rotating_swaps/scan.cpp"


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={ROOT},target=/work",
            "-w","/work/experiments/counter_rotation_components","--entrypoint",entry,IMAGE]


def screen(rows,manifest):
    lines=[" ".join(map(str,[len(row),*row])) for row in rows]
    lines.extend(" ".join(map(str,k)) for k in manifest)
    out=subprocess.run(tool("/work/experiments/counter_rotation_components/filter"),
                       input="\n".join(lines)+"\n",text=True,capture_output=True,check=True,timeout=240)
    results=[list(map(int,s.split())) for s in out.stdout.splitlines()]
    assert len(results)==len(manifest) and all(len(r)==6 for r in results)
    return results


def summary(keys,hits):
    result={}
    for width in ("max","37"):
        selection=[hit for (d,s,k,sign),hit in zip(keys,hits) if k==(37 if width=="37" else maxwidth(d,s,sign))]
        result[width]=dict(input=len(selection),
                           common=[sum(bool(h[i]) for h in selection) for i in (0,2,4)],
                           mixed=[sum(h[i]>=0 for h in selection) for i in (1,3,5)],
                           union=[sum(h[i]!=0 or h[i+1]>=0 for h in selection) for i in (0,2,4)])
    return result


def main():
    old=json.loads(PRIOR.read_bytes())
    assert old["corpus_sha256"]==sha(CORPUS) and old["scanner_sha256"]==sha(INCLUDED)
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    sources=[plant(rows,[26,11,37,-1],112201,0,False),plant(rows,[41,2,40,-1],112202,1,True)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","filter.cpp","-o","filter"],
                   check=True,timeout=90,capture_output=True)
    for p in sources:
        hit,=screen([r[p["first"]:] for r in p["rows"]],[p["key"]])
        p["screen"]=hit
        assert bool(hit[4]&1) if not any(p["phases"]) else hit[5]>=0
        print("plant",p["seed"],hit,flush=True)
    results={}
    for cut in (0,1):
        relevant=[(k,r) for k,r in zip(old["grid"],old["results"][str(cut)]["all"])
                  if k[3]==-1 and (r[2] or r[3]>=0)]
        keys=[k for k,_ in relevant]
        hits=screen([r[cut:] for r in rows],keys)
        for (_,prior),hit in zip(relevant,hits,strict=True):
            assert prior[2]==hit[0] and (prior[3]>=0)==(hit[1]>=0)
            assert hit[4]&hit[2]==hit[4] and hit[2]&hit[0]==hit[2]
            assert hit[5]<0 or hit[3]>=0
        stats=summary(keys,hits)
        print("eyes",cut,stats,flush=True)
        results[cut]=dict(keys=keys,hits=hits,summary=stats)
    out=dict(corpus_sha256=sha(CORPUS),prior_sha256=sha(PRIOR),source_sha256=sha(Path(__file__)),
             scanner_sha256=sha(HERE/"filter.cpp"),included_sha256=sha(INCLUDED),binary_sha256=sha(HERE/"filter"),
             controls=sources,results=results,prior_exposure=True,
             coordinates="zero-based header-inclusive; state begins before first retained symbol")
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
