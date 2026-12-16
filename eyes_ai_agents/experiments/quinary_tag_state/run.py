"""Exhaustive quinary two-digit state recovery on literal tag/payload splits."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import re
import subprocess


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
PROSE=HERE.parent/"english_grimm_source/en_space.txt"
Q=25
P=83
MATRICES=tuple((a,b,c,d) for a,b,c,d in product(range(5),repeat=4) if (a*d-b*c)%5)
ALPHABET="abcdefghiklmnopqrstuvwxyz"
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def coordinates(x,axis):
    digits=[x//25,x//5%5,x%5]
    tag=digits.pop(axis)
    return tag,digits[0]*5+digits[1]


def plus(a,b):
    return ((a//5+b//5)%5)*5+(a%5+b%5)%5


def minus(a,b):
    return ((a//5-b//5)%5)*5+(a%5-b%5)%5


def apply(M,x):
    a,b,c,d=M
    return ((a*(x//5)+b*(x%5))%5)*5+(c*(x//5)+d*(x%5))%5


def step(old,tag,m,v,c):
    scaled=(v//5*tag)%5*5+(v%5*tag)%5
    return plus(plus(apply(MATRICES[m],old),scaled),c)


def signature(m,v,c):
    # Only the action of the matrix on the span reachable from zero can
    # affect the decoder. The first update identifies v and c exactly.
    w=v or c
    if not w:
        return v,c,-1
    shifted=apply(MATRICES[m],w)
    def determinant(a,b):
        return ((a//5)*(b%5)-(a%5)*(b//5))%5
    if not determinant(v,c) and not determinant(w,shifted):
        return v,c,shifted
    return v,c,Q+m


def quotient():
    seen={}
    masks=[]
    for m in range(len(MATRICES)):
        enabled=[]
        for v,c in product(range(Q),repeat=2):
            sig=signature(m,v,c)
            enabled.append(str(int(sig not in seen)))
            seen.setdefault(sig,m)
        masks.append("".join(enabled))
    return masks,seen


def decode(rows,key):
    axis,m,v,c=key
    result=[]
    for row in rows:
        old=0
        block=[]
        for eye in row:
            tag,payload=coordinates(eye,axis)
            block.append(minus(payload,old))
            old=step(old,tag,m,v,c)
        result.append(block)
    return result


def plant(text,shape,key,seed,cut,source):
    rng=random.Random(seed)
    axis,m,v,c=key
    buckets=defaultdict(list)
    for x in range(P):
        tag,payload=coordinates(x,axis)
        buckets[payload].append((tag,x))
    anchors=[source+rng.randrange(10_000) for _ in shape]
    phrases=[text[at:at+len(panel)-cut] for panel,at in zip(shape,anchors)]
    first=set(word[0] for word in phrases)
    for _ in range(1000):
        chart=dict(zip(ALPHABET,rng.sample(range(Q),Q)))
        if all(buckets[chart[c]] for c in first):
            break
    else:
        raise ValueError("No alphabet can emit the starting values")
    rows,expected=[],[]
    updates=[[step(s,d,m,v,c) for d in range(5)] for s in range(Q)]
    for phrase in phrases:
        codes=[chart[x] for x in phrase]
        row=[]
        blocked=set()

        def encode(i,old,previous):
            if i==len(codes):
                return True
            position=(i,old,previous)
            if position in blocked:
                return False
            options=buckets[plus(codes[i],old)]
            for tag,eye in rng.sample(options,len(options)):
                if eye==previous:
                    continue
                row.append(eye)
                if encode(i+1,updates[old][tag],eye):
                    return True
                row.pop()
            blocked.add(position)
            return False

        if not encode(0,0,-1):
            raise ValueError("No admissible encoding of the planted phrase")
        expected.append(codes)
        if cut:
            row.insert(0,rng.choice([x for x in range(P) if x!=row[0]]))
        rows.append(row)
    assert decode([row[cut:] for row in rows],key)==expected
    return dict(rows=rows,key=key,seed=seed,cut=cut,expected=expected,chart=chart,anchors=anchors)


def features(rows):
    seen=set()
    flags=[]
    for row in rows:
        mask=[]
        for i in range(len(row)):
            p=tuple(row[:i+1])
            mask.append(int(i>0 and p not in seen))
            seen.add(p)
        flags.append(mask)
    return flags


def score(rows,key,flags):
    result=[Counter() for _ in range(3)]
    for j,(row,mask) in enumerate(zip(decode(rows,key),flags,strict=True)):
        current=result[(j>=5)+(j>=7)]
        for i,use in enumerate(mask):
            if use:
                current[row[i-1],row[i]]+=1
    a,b,c=result
    return dict(training=sum(n*(n-1)//2 for n in a.values()),
                validation=sum(n*a[x] for x,n in b.items()),
                reserve=sum(n*a[x] for x,n in c.items()),edges=[sum(z.values()) for z in result])


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def rank(data,cut,tag,masks):
    rows=[row[cut:] for row in data]
    flags=features(rows)
    lines=["5"]
    for row,mask in zip(rows[:5],flags[:5]):
        flat=[i for pair in zip(row,mask) for i in pair]
        lines.append(" ".join(map(str,[len(row),*flat])))
    lines.extend(masks)
    out=subprocess.run(tool("/out/rank"),input="\n".join(lines)+"\n",
                       text=True,capture_output=True,check=True,timeout=210)
    finalists=[]
    for row in out.stdout.splitlines():
        raw,*k=map(int,row.split())
        value=score(rows,k,flags)
        assert value["training"]==raw
        finalists.append(dict(key=k,**value))
    assert len(finalists)==32
    finalists.sort(key=lambda r:(-r["validation"],-r["training"],r["key"]))
    print(tag,cut,finalists[0],flush=True)
    return dict(finalists=finalists,candidates=3*sum(line.count("1") for line in masks))


def main():
    actual=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,actual))==1036 and len(MATRICES)==480
    prose=re.sub("[^a-z]+","",PROSE.read_text(encoding="utf-8").lower()).replace("j","i")
    plants=[plant(prose,actual,[0,MATRICES.index((1,2,1,0)),16,7],112001,0,70_000),
            plant(prose,actual,[2,MATRICES.index((3,1,0,2)),9,21],112002,1,120_000)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","rank.cpp","-o","rank"],check=True,timeout=90)
    masks,representatives=quotient()
    for case in plants:
        fit=rank(case["rows"],case["cut"],case["seed"],masks)
        win=fit["finalists"][0]
        case["fit"]=fit
        axis,m,v,c=case["key"]
        canonical=[axis,representatives[signature(m,v,c)],v,c]
        case["canonical"]=canonical
        case["recovery"]=win["key"]==canonical and decode([r[case["cut"]:] for r in case["rows"]],win["key"])==case["expected"]
        case["unique"]=win["validation"]>fit["finalists"][1]["validation"]
        print("gate",case["seed"],case["recovery"],case["unique"],flush=True)
    gate=all(p["recovery"] and p["unique"] for p in plants)
    seeds=(112090,112091,112092)
    labels={str(s):random.Random(s).sample(range(P),P) for s in seeds}
    scores={}
    if gate:
        datasets={"eyes":actual}
        datasets.update({name:[[p[x] for x in row] for row in actual] for name,p in labels.items()})
        for name,cut in product(datasets,(0,1)):
            scores[f"{name}_{cut}"]=rank(datasets[name],cut,name,masks)
    result=dict(corpus_sha256=sha(CORPUS),prose_sha256=sha(PROSE),source_sha256=sha(Path(__file__)),
                rank_sha256=sha(HERE/"rank.cpp"),binary_sha256=sha(HERE/"rank"),
                plants=plants,gate=gate,scores=scores,labels=labels,prior_exposure=True,
                literal_gate_sha256=sha(HERE/"literal_gate.json"),clipped=len(representatives),
                coordinates="zero-based header-inclusive; known constant zero reset before each retained panel")
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
