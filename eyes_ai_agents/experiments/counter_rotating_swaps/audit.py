"""Check the parity theorem and independently replay both tape coordinate systems."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from run import CORPUS,HERE,P,sha,tool


def parity_cases():
    checks=0
    for n in (3,5,7,9):
        for mask,d,s in product(range(1,1<<n),range(1,n),range(n)):
            heads={i for i in range(n) if mask>>i&1}
            a,b,c,e=[{(x+k)%n for x in heads} for k in (0,-s,d,d-s)]
            if a&e or b&c:
                continue
            union=a|b|c|e
            assert len(union)==4*len(a)-2*len(a&b)-2*len(a&c)
            assert len(union)%2==0 and len(union)<n
            checks+=1
    return checks


def replay(plant):
    d,s,k,sign=plant["key"]
    assert sorted(plant["root"])==list(range(P))
    heads=set(range(k))
    assert all(heads.isdisjoint({(h+shift)%P for h in heads})
               for shift in (d+s,sign*d-s))
    cells=0
    for row,inputs,initial in zip(plant["rows"],plant["inputs"],plant["phases"],strict=True):
        deck=plant["root"][:]
        used=[]
        for t,c in enumerate(row[plant["first"]:]):
            i=deck.index(c)
            assert i==inputs[t] and i in heads
            p=(initial+t)%2
            q=(i+(sign*d if p else d))%P
            shift=-s if p else s
            deck[i],deck[q]=deck[q],deck[i]
            deck=[deck[(pos-shift)%P] for pos in range(P)]
            used.append((i,q,shift))
        for i,q,shift in reversed(used):
            deck=[deck[(pos+shift)%P] for pos in range(P)]
            deck[i],deck[q]=deck[q],deck[i]
        assert deck==plant["root"]
        cells+=len(used)
    return cells


def main():
    report=json.loads((HERE/"result.json").read_bytes())
    assert report["corpus_sha256"]==sha(CORPUS) and report["source_sha256"]==sha(HERE/"run.py")
    assert report["scanner_sha256"]==sha(HERE/"scan.cpp") and report["binary_sha256"]==sha(HERE/"scan")
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    manifest=[]
    for d,s,sign in product(range(1,P),range(P),(1,-1)):
        r0,r1=(d+s)%P,(sign*d-s)%P
        cap=min((r0,r1,P-r0,P-r1))
        if cap:
            manifest.append([d,s,cap,sign])
            if cap>37:
                manifest.append([d,s,37,sign])
    assert report["grid"]==manifest
    counts=parity_cases()
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","check.cpp","-o","check"],
                   check=True,timeout=90)
    totals={}
    for cut in (0,1):
        assert len({x for row in rows for x in row[cut:]})==P
        scope=report["results"][str(cut)]
        flat=[" ".join(map(str,[len(row)-cut,*row[cut:]])) for row in rows]
        flat.extend(" ".join(map(str,[*k,*h])) for k,h in zip(manifest,scope["all"],strict=True))
        run=subprocess.run(tool("/out/check"),input="\n".join(flat)+"\n",text=True,capture_output=True,
                           check=True,timeout=150)
        n,wrong=map(int,run.stdout.split())
        assert n==len(manifest) and not wrong
        totals[cut]=n
        for key,h in zip(manifest,scope["all"]):
            if key[-1]==1:
                assert h[2]==0 and h[3]<0
    plants={}
    for p in report["plants"]:
        key=[p[name] for name in ("root","key","phases","first")]
        digest=sha256(json.dumps(key,separators=(",",":")).encode()).hexdigest()
        plants[p["seed"]]=dict(replayed=replay(p),key_sha256=digest)
    result=dict(status="PASS",small_parity_checks=counts,stationary_checks=totals,plants=plants,
                result_sha256=sha(HERE/"result.json"),audit_sha256=sha(Path(__file__)),
                checker_sha256=sha(HERE/"check.cpp"))
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
