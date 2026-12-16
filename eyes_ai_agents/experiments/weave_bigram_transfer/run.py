"""A homophonic code recovery gate for round-robin additive weaves."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import re
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.panel_weave.run import P,CORPUS,FRAMES,atlas,codes,coords,ordered,plan,read


PROSE=HERE.parent/"english_grimm_source/en_space.txt"
PAD=12
VALIDATE=6
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def alloc(text,rng):
    counts=Counter(text)
    alphabet=" abcdefghijklmnopqrstuvwxyz"
    slots=dict.fromkeys(alphabet,2)
    for _ in range((P-1)-sum(slots.values())):
        slots[max(alphabet,key=lambda c:counts[c]/(slots[c]+1))]+=1
    indices=rng.sample(range(1,P),P-1)
    result={}
    for c,n in slots.items():
        result[c],indices=indices[:n],indices[n:]
    return result


def plant(text,lengths,charts,cut,chart,seed,offset,cycle):
    rng=random.Random(seed)
    word=text[offset:offset+sum(lengths)-9*cut-1]
    alphabet=alloc(text,rng)
    route=[2*i+rng.randrange(2) for i in rng.sample(range(9),9)]
    points=coords(lengths,cut,route)
    rank=charts[chart]
    inverse={r:x for x,r in enumerate(rank)}
    rows=[[None]*n for n in lengths]
    used=[]
    last_panel=[None]*9
    panel,t=points[0]
    symbol=rng.randrange(P)
    rows[panel][t]=last_panel[panel]=symbol
    state=Counter()
    for (panel,t),c in zip(points[1:],word,strict=True):
        choices=alphabet[c]
        if cycle:
            start=state[c]
            picks=[choices[(start+j)%len(choices)] for j in range(len(choices))]
        else:
            picks=rng.sample(choices,len(choices))
        u=next(i for i in picks if inverse[(rank[symbol]+i)%P]!=last_panel[panel])
        symbol=inverse[(rank[symbol]+u)%P]
        used.append(u)
        state[c]=(choices.index(u)+1)%len(choices)
        rows[panel][t]=last_panel[panel]=symbol
    for row in rows:
        for i in range(cut-1,-1,-1):
            row[i]=rng.choice([x for x in range(P) if x!=row[i+1]])
    assert codes(read(ordered(rows,cut),route),rank)==used
    assert sorted(u for items in alphabet.values() for u in items)==list(range(1,P))
    return dict(seed=seed,offset=offset,cycle=cycle,cut=cut,rows=rows,route=route,chart=chart,truth=used,
                alphabet=alphabet)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def triplets(word):
    return list(zip(word,word[1:],word[2:]))


def collision_pairs(counts):
    return sum(n*(n-1)//2 for n in counts.values())


def dot(a,b):
    return sum(n*b[k] for k,n in a.items())


def bands(rows,cut,route):
    lengths=list(map(len,rows))
    stream=read(ordered(rows,cut),route)
    start=PAD*9
    end=(min(lengths)-cut-PAD)*9
    edges=triplets(stream[start:end])
    distances=[min(i-cut,lengths[p]-1-i) for p,i in coords(lengths,cut,route)]
    checks=[[],[]]
    for e,ds in zip(triplets(stream),triplets(distances),strict=True):
        if max(ds)<VALIDATE:
            checks[0].append(e)
        elif min(ds)>=VALIDATE and max(ds)<PAD:
            checks[1].append(e)
    return [edges,*checks]


def maps(edges,chart):
    return Counter(((chart[b]-chart[a])%P,(chart[c]-chart[b])%P) for a,b,c in edges)


def score(edges,chart):
    found,choose,hold=[maps(group,chart) for group in edges]
    n,v,t=[Counter(group) for group in edges]
    return dict(training=collision_pairs(found)-collision_pairs(n),
                validation=dot(found,choose)-dot(n,v),
                reserve=dot(found,hold)-dot(n,t),
                triple_counts=list(map(len,edges)))


def rank(rows,cut,charts,tag):
    seq=ordered(rows,cut)
    paths,_=plan(seq)
    assert paths
    start,end=PAD,min(map(len,seq))-PAD
    center=[r[start:end] for r in seq]
    contents=[f"{len(charts)} {len(paths)}"]
    contents.extend(" ".join(map(str,q)) for q in charts)
    for path in paths:
        line=read(center,path)
        offset=collision_pairs(Counter(triplets(line)))
        contents.append(" ".join(map(str,[len(line),offset,*line])))
    run=subprocess.run(tool("/out/rank"),input="\n".join(contents)+"\n",capture_output=True,
                       check=True,text=True,timeout=230)
    kept=[]
    for entry in run.stdout.splitlines():
        training,i,q=map(int,entry.split())
        p=paths[i]
        scores=score(bands(rows,cut,p),charts[q])
        assert scores["training"]==training
        kept.append(dict(route=p,chart=q,enumeration_index=i,**scores))
    assert len(kept)==32
    kept.sort(key=lambda r:(-r["validation"],-r["training"],r["enumeration_index"],r["chart"]))
    winner=kept[0]
    print(tag,len(paths),winner["training"],winner["validation"],winner["reserve"],flush=True)
    return dict(route_count=len(paths),candidates=len(paths)*len(charts),kept=kept)


def main():
    eyes=list(json.loads(CORPUS.read_bytes())["full"].values())
    lengths=list(map(len,eyes))
    assert sum(lengths)==1036
    charts,_=atlas()
    prose=re.sub("[^a-z ]+"," ",PROSE.read_text(encoding="utf-8").lower())
    controls=[plant(prose,lengths,charts,0,18,111801,20500,False),
              plant(prose,lengths,charts,3,139,111802,56800,True)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","rank.cpp","-o","rank"],
                   check=True,timeout=90)
    for p in controls:
        p["fit"]=rank(p["rows"],p["cut"],charts,p["seed"])
        k=p["fit"]["kept"][0]
        recovered=codes(read(ordered(p["rows"],p["cut"]),k["route"]),charts[k["chart"]])
        p["recovered"]=p["truth"]==recovered and p["route"]==k["route"] and p["chart"]==k["chart"]
        p["unique_validation"]=k["validation"]>p["fit"]["kept"][1]["validation"]
        print("gate",p["seed"],p["recovered"],p["unique_validation"],flush=True)
    gate=all(p["recovered"] and p["unique_validation"] for p in controls)
    results={}
    seeds=(111891,111892,111893,111894)
    labels={str(seed):random.Random(seed).sample(range(P),P) for seed in seeds}
    if gate:
        datasets={"eyes":eyes}
        datasets.update({s:[[order[x] for x in row] for row in eyes] for s,order in labels.items()})
        for tag,cut in product(datasets,FRAMES):
            results[f"{tag}_{cut}"]=rank(datasets[tag],cut,charts,f"{tag}_{cut}")
    out=dict(corpus_sha256=sha(CORPUS),prose_sha256=sha(PROSE),source_sha256=sha(Path(__file__)),
             native_sha256=sha(HERE/"rank.cpp"),binary_sha256=sha(HERE/"rank"),
             controls=controls,gate=gate,results=results,permutations=labels,prior_exposure=True,
             coordinates="zero-based header-inclusive; statistical bands use distance to retained panel ends")
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
