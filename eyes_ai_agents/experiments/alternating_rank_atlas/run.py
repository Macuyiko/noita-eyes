"""Search structured one-phase rank differences across nine private phases."""

from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import random
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83
CORPUS = ROOT/"data/corpus.json"
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def normalize(chart):
    origin = chart[0]
    inv = pow((chart[1]-origin)%P,-1,P)
    return tuple((q-origin)*inv % P for q in chart)


def atlas():
    classes = {}
    for shift in range(-1,P):
        raw = list(range(P)) if shift < 0 else [pow((x-shift)%P,P-2,P) for x in range(P)]
        classes.setdefault(normalize(raw), ["numeric" if shift < 0 else "inverse",shift])
    cells = [(x//25,x//5%5,x%5) for x in range(P)]
    for axes in permutations(range(3)):
        for labels in permutations(range(5)):
            order = sorted(range(P),key=lambda x:tuple(labels[cells[x][a]] for a in axes))
            raw = [0]*P
            for rank,x in enumerate(order):
                raw[x] = rank
            classes.setdefault(normalize(raw),["lex",axes,labels])
    return list(classes), list(classes.values())


def blocked(charts, key):
    a,b,r = key
    return {(x-r*y)%P for x,y in zip(charts[a],charts[b])}


def value(charts, key, x, y):
    a,b,r = key
    return (charts[a][y]-r*charts[b][x])%P


def plant(seed, charts, rows, keys):
    rng = random.Random(seed)
    deny = set().union(*(blocked(charts,k) for k in keys))
    palette = rng.sample(sorted(set(range(P))-deny),37)
    phases = [0]+[rng.randrange(2) for _ in rows[1:]]
    inverse = [{x:i for i,x in enumerate(charts[a])} for a,_,_ in keys]
    cipher, codes = [], []
    for row, phase in zip(rows,phases):
        p = [rng.choice(palette) for _ in row[1:]]
        c = [rng.randrange(P)]
        for t,u in enumerate(p,1):
            f = (t+phase)%2
            _,b,r = keys[f]
            c.append(inverse[f][(r*charts[b][c[-1]]+u)%P])
        assert all(x != y for x,y in zip(c,c[1:]))
        cipher.append(c)
        codes.append(p)
    return dict(seed=seed, keys=keys, phases=phases, codes=codes, rows=cipher, palette=palette,
                cuts=[2*len(row)//3 for row in rows])


def tool(executable):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",executable,IMAGE]


def csv_row(values):
    return " ".join(map(str,values))


def transform(raw,length,charts):
    lines = [csv_row((len(charts),len(raw)))]
    lines += [csv_row(c) for c in charts]
    for (_,rows,skip), cuts in zip(raw,length):
        for row, stop in zip(rows,cuts):
            for phase in range(2):
                pairs = [(row[t-1],row[t]) for t in range(skip+1,stop) if t%2 == phase]
                lines.append(csv_row([len(pairs),*(i for a,b in pairs for i in (a,b))]))
    return "\n".join(lines)+"\n"


def main():
    actual = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,actual)) == 1036
    charts, desc = atlas()
    mixed = next((0,b,r) for b, d in enumerate(desc) if d[0]=="lex" for r in range(1,P)
                 if len(blocked(charts,(0,b,r))|{0}) <= 46)
    plants = [plant(110901,charts,actual,[(18,18,1),(0,0,1)]),
              plant(110902,charts,actual,[mixed,(39,39,1)])]
    perm = random.Random(110990).sample(range(P),P)
    renamed = [[perm[x] for x in row] for row in actual]
    cases = [(str(p["seed"]),p["rows"],0) for p in plants]
    cases.extend([(f"{kind}_{skip}",rows,skip) for kind,rows in (("actual",actual),("renamed",renamed)) for skip in (0,1)])
    lengths = [p["cuts"] for p in plants]+[list(map(len,actual)) for _ in cases[2:]]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    ans = subprocess.run(tool("/out/scan"),input=transform(cases,lengths,charts),
                         text=True,capture_output=True,check=True,timeout=420)
    native = [list(map(int,line.split())) for line in ans.stdout.splitlines()]
    assert len(native) == len(cases)
    result = {}
    for (tag,rows,skip),cuts,(width,a,b,r,mask,passing) in zip(cases,lengths,native):
        key = [a,b,r]
        phases = [(mask>>i)&1 for i in range(9)]
        decoded = [value(charts,key,row[t-1],row[t]) for row,phase,cut in zip(rows,phases,cuts)
                   for t in range(skip+1,cut) if t%2 == phase]
        active = sorted(set(decoded))
        assert len(active) == width and not set(active)&blocked(charts,key)
        result[tag] = dict(width=width,key=key,phases=phases,passing=passing,support=active)
        print(tag, result[tag], flush=True)
    payload = dict(hashes=dict(corpus=sha(CORPUS),run=sha(Path(__file__)),
                               scan=sha(HERE/"scan.cpp"), binary=sha(HERE/"scan")),
                   chart_count=len(charts), chart_sha256=sha256(json.dumps(charts).encode()).hexdigest(),
                   cases=result, plants=plants, renamed=perm, prior_exposure=True,
                   coordinates="zero-based header-inclusive; one eye primer after selected header frame")
    (HERE/"result.json").write_text(json.dumps(payload,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
