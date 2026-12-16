import hashlib
import itertools
import json
import random
import runpy
import subprocess
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_order(mode,index,cut):
    if mode==0:
        order=sorted(range(N),key=lambda c:c*(index+1)%N)
    else:
        a,g=divmod(index,120)
        axes=list(itertools.permutations(range(3)))[a]
        glyph=list(itertools.permutations(range(5)))[g]
        order=sorted(range(N),key=lambda c:tuple(glyph[(c//25,c//5%5,c%5)[i]] for i in axes))
    return order[-cut:]+order[:-cut] if cut else order


def allowed(k):
    return set(range(28)) if k==28 else {i*i%N for i in range(1,N)}


def decode(rows,mode,shape,key):
    index,cut,a,u,s=key
    root=make_order(mode,index,cut)
    read=allowed(shape)
    words=[]
    for r in rows:
        deck=root[:]
        word=[]
        for c in r:
            h=deck.index(c)
            if h not in read:
                break
            word.append(h)
            j=(a+u*h)%N
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        words.append(word)
    return words


def plant(lengths,mode,shape,key,seed):
    index,cut,a,u,s=key
    rng=random.Random(seed)
    root=make_order(mode,index,cut)
    active=sorted(allowed(shape))
    rows,inputs=[],[]
    for t in lengths:
        deck=root[:]
        head=[rng.choice(active) for _ in range(t)]
        cipher=[]
        for h in head:
            cipher.append(deck[h])
            j=(a+u*h)%N
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        rows.append(cipher)
        inputs.append(head)
    return dict(seed=seed,rows=rows,inputs=inputs,mode=mode,shape=shape,key=key)


def main():
    helper=runpy.run_path(str(HERE/"run.py"))
    base=(HERE/"result.json").read_bytes()
    residue=(HERE/"residue.json").read_bytes()
    old,finite=json.loads(base),json.loads(residue)
    raw=(ROOT/"data/corpus.json").read_bytes()
    assert sha(raw)==old["corpus_sha256"]==finite["corpus_sha256"]
    rows=list(json.loads(raw)["full"].values())
    body=[row[1:] for row in rows]
    assert sum(map(len,rows))==1036
    configs={28:[a[:3] for a in old["results"]["ordinary28"]],
             41:[[-s%N,u,s] for u,s,_ in finite["results"]["ordinary"]]}
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","structured.cpp","-o","structured"],
                   check=True,timeout=90)
    def scan(data,mode,shape):
        pretty=lambda r:" ".join(map(str,r))+"\n"
        body=pretty([len(data),mode,shape])+"".join(pretty([len(row),*row]) for row in data)
        body+="".join(pretty(k) for k in configs[shape])
        v=subprocess.run(helper["cmd"]("./structured"),input=body,text=True,
                         capture_output=True,check=True,timeout=120).stdout.splitlines()
        mark,n,checks=v.pop().split()
        assert mark=="TOTAL" and int(n)==(82,720)[mode]
        return dict(checks=int(checks),keys=[list(map(int,k.split())) for k in v])
    plants=[]
    for i,(mode,shape) in enumerate(itertools.product((0,1),(28,41))):
        key=[13+111*mode,28+i,*configs[shape][i*13]]
        control=plant(list(map(len,body)),mode,shape,key,110420+i)
        trained=scan(control["rows"][:-2],mode,shape)
        assert key in trained["keys"]
        control["training"]=trained
        matches=[k for k in trained["keys"] if decode(control["rows"][-2:],mode,shape,k)==control["inputs"][-2:]]
        assert key in matches
        control["reserve"]=matches
        plants.append(control)
        print("plant",mode,shape,len(trained["keys"]),len(matches),flush=True)
    output=[]
    for frame,data in (("ordinary",rows),("external",body)):
        for mode,shape in itertools.product((0,1),(28,41)):
            summary=scan(data,mode,shape)
            for key in summary["keys"]:
                assert list(map(len,decode(data,mode,shape,key)))==list(map(len,data))
            output.append(dict(frame=frame,mode=mode,width=shape,**summary))
            print(frame,mode,shape,summary["checks"],len(summary["keys"]),flush=True)
    result=dict(corpus_sha256=sha(raw), base_sha256=sha(base), residue_sha256=sha(residue),
                source_sha256=sha(Path(__file__).read_bytes()), native_sha256=sha((HERE/"structured.cpp").read_bytes()),
                controls=plants, results=output)
    (HERE/"structured.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
