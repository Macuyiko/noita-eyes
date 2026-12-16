import json
import random
import runpy
import subprocess
from collections import Counter
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=83


def gen(lengths,u,s,seed):
    rng=random.Random(seed)
    root=rng.sample(range(N),N)
    allowed=sorted({i*i%N for i in range(1,N)})
    rows=[]
    chosen=[]
    for length in lengths:
        current=root[:]
        inputs=[rng.choice(allowed) for _ in range(length)]
        cipher=[]
        for h in inputs:
            cipher.append(current[h])
            j=(u*h-s)%N
            current[h],current[j]=current[j],current[h]
            current=current[-s:]+current[:-s]
        rows.append(cipher)
        chosen.append(inputs)
    return dict(key=[u,s],starting=root,rows=rows,inputs=chosen,seed=seed)


def main():
    helper=runpy.run_path(str(HERE/"run.py"))
    sha=helper["sha"]
    raw=(ROOT/"data/corpus.json").read_bytes()
    rows=list(json.loads(raw)["full"].values())
    assert sum(map(len,rows))==1036
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","residue.cpp","-o","residue"],
                   check=True,timeout=90)
    slopes=[u for u in range(2,82) if pow(u,41,N)!=1]
    assert len(slopes)==40
    keys=[[u,s] for u in slopes for s in (1,2)]
    def run(rows, tests):
        write=lambda row:" ".join(map(str,row))+"\n"
        data="".join(write([len(r),*r]) for r in rows)+write([helper["CAP"]])
        data+="".join(write(key) for key in tests)
        got=subprocess.run(helper["cmd"]("./residue"),input=data,text=True,capture_output=True,
                           check=True,timeout=90)
        return list(map(int,got.stdout.split()))
    plants=[]
    for i, u in enumerate(slopes[::10]):
        p=gen(list(map(len,rows)),u,1+i%2,110410+i)
        p["pass"]=run(p["rows"],[p["key"]])[0]
        assert p["pass"]>0
        plants.append(p)
    results={}
    for label, data in (("ordinary",rows),("external",[r[1:] for r in rows])):
        result=run(data,keys)
        assert len(result)==80
        results[label]=[[*pair,out] for pair,out in zip(keys,result,strict=True)]
        print(label,Counter(x<0 for x in result),flush=True)
    output=dict(corpus_sha256=sha(raw), plants=plants, results=results, kernel_sha256=sha((HERE/"scan.cpp").read_bytes()),
                native_sha256=sha((HERE/"residue.cpp").read_bytes()), source_sha256=sha(Path(__file__).read_bytes()),
                passes=helper["CAP"])
    (HERE/"residue.json").write_text(json.dumps(output,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
