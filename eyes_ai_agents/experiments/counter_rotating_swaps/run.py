"""A full finite screen for alternating opposite rotations with two swaps."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
P=83
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def maxwidth(d,s,sign):
    a,b=(d+s)%P,(sign*d-s)%P
    return min(a,P-a,b,P-b)


def touched(key,phase):
    d,s,k,sign=key
    rotation=s if phase==0 else -s
    first,second=(d,sign*d) if phase==0 else (sign*d,d)
    translations=(0,first,-rotation,second-rotation)
    return {(h+offset)%P for h in range(k) for offset in translations}


def plant(rows,key,seed,first,mixed):
    d,s,k,sign=key
    rng=random.Random(seed)
    root=rng.sample(range(P),P)
    ciphertext=[]
    inputs=[]
    phases=[i%2 if mixed else 0 for i in range(9)]
    for i,row in enumerate(rows):
        deck=root[:]
        stream=[]
        word=[]
        for t in range(len(row)-first):
            h=rng.randrange(k)
            f=(t+phases[i])%2
            partner=(h+(d if f==0 else sign*d))%P
            shift=(s if f==0 else -s)%P
            stream.append(deck[h])
            word.append(h)
            deck[h],deck[partner]=deck[partner],deck[h]
            if shift:
                deck=deck[-shift:]+deck[:-shift]
        assert all(a!=b for a,b in zip(stream,stream[1:]))
        if first:
            stream.insert(0,rng.choice([x for x in range(P) if x!=stream[0]]))
        ciphertext.append(stream)
        inputs.append(word)
    return dict(seed=seed,key=key,root=root,first=first,phases=phases,inputs=inputs,rows=ciphertext)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def screen(rows,grid):
    lines=[" ".join(map(str,[len(row),*row])) for row in rows]
    lines.extend(" ".join(map(str,key)) for key in grid)
    raw=subprocess.run(tool("/out/scan"),input="\n".join(lines)+"\n",text=True,capture_output=True,
                       check=True,timeout=240)
    hits=[list(map(int,line.split())) for line in raw.stdout.splitlines()]
    assert len(hits)==len(grid)
    return hits


def outcomes(hits,grid):
    report=[]
    for sign,view in product((1,-1),("max","37")):
        cases=[]
        for (d,s,k,law),row in zip(grid,hits,strict=True):
            required=maxwidth(d,s,sign) if view=="max" else 37
            if sign==law and k==required:
                cases.append(row)
        report.append(dict(sign=sign,width=view,candidates=len(cases),
                           geometry=sum(row[0] for row in cases),
                           leaves=sum(row[1] for row in cases),
                           common=sum(bool(row[2]) for row in cases),
                           mixed=sum(row[3]>=0 for row in cases)))
    return report


def main():
    raw=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,raw))==1036
    assert all(len({x for row in raw for x in row[a:]})==P for a in (0,1))
    grid=[]
    for d,s,sign in product(range(1,P),range(P),(1,-1)):
        top=maxwidth(d,s,sign)
        if top:
            grid.append([d,s,top,sign])
        if top>37:
            grid.append([d,s,37,sign])
    chosen=next(k for k in grid if k[2:]==[37,1] and len(touched(k,0)|touched(k,1))==P)
    plants=[plant(raw,chosen,112101,1,True),plant(raw,[33,8,41,-1],112102,0,False)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    for p in plants:
        p["fit"],=screen([r[p["first"]:] for r in p["rows"]],[p["key"]])
        assert (bool(p["fit"][2]) if not any(p["phases"]) else p["fit"][3]>=0)
        print("plant",p["seed"],p["key"],p["fit"],flush=True)
    results={}
    for cut in (0,1):
        report=screen([r[cut:] for r in raw],grid)
        stats=outcomes(report,grid)
        results[cut]=dict(all=report,stats=stats)
        print(cut,stats,flush=True)
    out=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),
             scanner_sha256=sha(HERE/"scan.cpp"),binary_sha256=sha(HERE/"scan"),
             plants=plants,grid=grid,results=results,prior_exposure=True,
             coordinates="zero-based and header-inclusive; phase resets before retained first cell")
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
