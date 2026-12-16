"""Recover fixed panel weaves followed by a structured additive ring."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
P=83
FRAMES=(0,1,3)
PADDING=10
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
sys.path.insert(0,str(ROOT))
from experiments.alternating_rank_atlas.run import atlas


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def ordered(rows,cut):
    out=[]
    for row in rows:
        body=row[cut:]
        out.extend((body,body[::-1]))
    return out


def read(seq,route):
    return [seq[v][i] for i in range(max(len(seq[v]) for v in route))
            for v in route if i<len(seq[v])]


def plan(seq):
    choices=[[v for v,y in enumerate(seq) if v//2!=u//2
              and all(a!=b for a,b in zip(x,y))] for u,x in enumerate(seq)]
    routes=[]
    counts=Counter()

    def visit(path,used):
        size=len(path)
        counts[size]+=1
        if size==9:
            text=read(seq,path)
            if all(a!=b for a,b in zip(text,text[1:])):
                routes.append(path)
            return
        for v in choices[path[-1]]:
            bit=1<<(v//2)
            if not (used&bit):
                visit([*path,v],used|bit)

    for v in range(18):
        visit([v],1<<(v//2))
    return routes, [counts[i] for i in range(1,10)]


def coords(lengths,cut,route):
    seq=ordered([list(range(n)) for n in lengths],cut)
    return [(v//2,seq[v][i]) for i in range(max(len(seq[v]) for v in route))
            for v in route if i<len(seq[v])]


def codes(stream,chart):
    return [(chart[b]-chart[a])%P for a,b in zip(stream,stream[1:])]


def plant(lengths,seed,cut,chart_index,charts):
    rng=random.Random(seed)
    route=[2*i+rng.randrange(2) for i in rng.sample(range(9),9)]
    palette=rng.sample(range(1,P),37)
    rank=charts[chart_index]
    inv={v:k for k,v in enumerate(rank)}
    positions=coords(lengths,cut,route)
    rows=[[None]*n for n in lengths]
    last_by_panel=[-1]*9
    previous=rng.randrange(P)
    assigned=[previous]
    used=[]
    panel,t=positions[0]
    rows[panel][t]=previous
    last_by_panel[panel]=previous
    for panel,t in positions[1:]:
        pool=[u for u in palette if inv[(rank[previous]+u)%P]!=last_by_panel[panel]]
        u=rng.choice(pool)
        previous=inv[(rank[previous]+u)%P]
        rows[panel][t]=previous
        assigned.append(previous)
        last_by_panel[panel]=previous
        used.append(u)
    for row in rows:
        for i in range(cut-1,-1,-1):
            row[i]=rng.choice([x for x in range(P) if x!=row[i+1]])
    assert read(ordered(rows,cut),route)==assigned
    assert codes(assigned,rank)==used
    return dict(seed=seed,cut=cut,route=route,chart=chart_index,palette=palette,rows=rows,codes=used)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def solve(tag,seq,charts):
    routes,path_counts=plan(seq)
    assert routes
    lines=[f"{len(charts)} {len(routes)}"]
    lines.extend(" ".join(map(str,q)) for q in charts)
    for route in routes:
        stream=read(seq,route)
        lines.append(" ".join(map(str,[len(stream),*stream])))
    computed=subprocess.run(tool("/out/scan"),input="\n".join(lines)+"\n",
                            text=True,capture_output=True,check=True,timeout=180)
    width,i,j=map(int,computed.stdout.split())
    assert width==len(set(codes(read(seq,routes[i]),charts[j])))
    result=dict(width=width,route=routes[i],chart=j,n_routes=len(routes),paths=path_counts,
                forward_only=sum(all(v%2==0 for v in path) for path in routes))
    print(tag,result,flush=True)
    return result


def main():
    eyes=list(json.loads(CORPUS.read_bytes())["full"].values())
    lengths=list(map(len,eyes))
    assert sum(lengths)==1036
    charts,_=atlas()
    plants=[plant(lengths,111701,0,18,charts),plant(lengths,111702,1,139,charts)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    for p in plants:
        cut=p["cut"]
        seq=ordered(p["rows"],cut)
        end=min(map(len,seq))-PADDING
        p["evaluation_columns"]=[PADDING,end]
        fit=solve(str(p["seed"]),[row[PADDING:end] for row in seq],charts)
        p["fit"]=fit
        reserve=len(p["codes"])-((end-PADDING)*9-1)
        p["exact_recovery"]=(fit["route"]==p["route"] and fit["chart"]==p["chart"])
        p["reserve_correct"]=reserve if codes(read(seq,fit["route"]),charts[fit["chart"]])==p["codes"] else None
    gate=all(p["exact_recovery"] and p["reserve_correct"] for p in plants)
    permutation=random.Random(111790).sample(range(P),P)
    results={}
    if gate:
        control=[[permutation[x] for x in row] for row in eyes]
        for (name,rows),cut in product((("eyes",eyes),("renamed",control)),FRAMES):
            tag=f"{name}_{cut}"
            results[tag]=solve(tag,ordered(rows,cut),charts)
    report=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),native_sha256=sha(HERE/"scan.cpp"),
                binary_sha256=sha(HERE/"scan"),plants=plants,gate=gate,results=results,labels=permutation,
                coordinates="zero-based header-inclusive; displayed panels sliced before optional reversal",
                prior_exposure=True,chart_sha256=sha256(json.dumps(charts).encode()).hexdigest())
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
