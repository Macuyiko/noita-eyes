"""Search all forward projections for newly isomorphic windows."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/"data/corpus.json"
P=83
SAMPLES=64
IMAGE="sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def project(x,axis):
    a,b,c=x//25,x//5%5,x%5
    return (5*b+c,5*a+c,5*a+b)[axis]


def permutation(seed,rows,frequency):
    rng=random.Random(seed)
    counts=Counter(x for row in rows for x in row)
    blocks=defaultdict(list)
    for i in range(P):
        blocks[counts[i] if frequency else 0].append(i)
    labels=list(range(P))
    for group in blocks.values():
        after=rng.sample(group,len(group))
        for a,b in zip(group,after):
            labels[a]=b
    return labels


def plant(lengths,axis,seed):
    rng=random.Random(seed)
    buckets=defaultdict(list)
    for x in range(P):
        buckets[project(x,axis)].append(x)
    ample=[a for a,b in buckets.items() if len(b)>=2]
    source=rng.sample(ample,11)
    mapped=dict(zip(source,rng.sample(ample,len(source))))
    pool=[rng.choice(source)]
    for _ in range(46):
        pool.append(rng.choice([s for s in source if s!=pool[-1]]))
    a=[rng.choice(buckets[x]) for x in pool]
    b=[rng.choice(buckets[mapped[x]]) for x in pool]
    rows=[]
    for n in lengths:
        row=[rng.randrange(P)]
        for _ in range(1,n):
            row.append(rng.choice([c for c in range(P) if c!=row[-1]]))
        rows.append(row)
    p,i,q,j=1,31,7,54
    if rows[p][i-1]==a[0]:
        rows[p][i-1]=(a[0]+1)%P
    if rows[q][j-1]==b[0]:
        rows[q][j-1]=(b[0]+1)%P
    rows[p][i:i+len(a)]=a
    rows[q][j:j+len(b)]=b
    return dict(seed=seed,axis=axis,location=[p,i,q,j,len(a)],rows=rows)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def readout(n):
    score,length,p,i,q,j,*other=n
    return dict(repeated=score,length=length,window=[p,i,q,j,length],
                coverage=other[:3],suffix_counts=other[3:])


def main():
    eyes=list(json.loads(CORPUS.read_bytes())["full"].values())
    lengths=list(map(len,eyes))
    assert sum(lengths)==1036
    plants=[plant(lengths,0,111901),plant(lengths,2,111902)]
    labels={kind:[permutation(111930+100*frequency+i,eyes,frequency) for i in range(SAMPLES)]
            for frequency,kind in enumerate(("unrestricted","histogram"))}
    data=[p["rows"] for p in plants]+[eyes]
    for family in labels.values():
        data.extend([[m[x] for x in row] for row in eyes] for m in family)
    lines=[str(len(data))]
    for book in data:
        lines.extend(" ".join(map(str,[len(row),*row])) for row in book)
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    run=subprocess.run(tool("/out/scan"),input="\n".join(lines)+"\n",
                       check=True,text=True,capture_output=True,timeout=240)
    native=[readout(list(map(int,line.split()))) for line in run.stdout.splitlines()]
    assert len(native)==len(data)*3
    books=[native[i:i+3] for i in range(0,len(native),3)]
    for p,b in zip(plants,books[:2],strict=True):
        p["result"]=b
        print("plant",p["seed"],b[p["axis"]],flush=True)
    print("eyes",books[2],flush=True)
    controls={kind:books[3+i*SAMPLES:3+(i+1)*SAMPLES] for i,kind in enumerate(labels)}
    result=dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),
                scanner_sha256=sha(HERE/"scan.cpp"),binary_sha256=sha(HERE/"scan"),
                plants=plants,eyes=books[2],controls=controls,labels=labels,
                thresholds=[3,5,7],min_length=16,already_exposed=True,
                coordinates="zero-based header-inclusive half-open; same-panel windows do not overlap")
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
