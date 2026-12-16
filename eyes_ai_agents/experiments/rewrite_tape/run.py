"""Recover forced motion on a circular tape with a fixed cell rewrite."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P = 83
sys.path.insert(0,str(ROOT))
from experiments.alternating_rank_atlas.run import atlas


IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def table(charts,key):
    q,a,b = key
    ranks = charts[q]
    inverse = {r:x for x,r in enumerate(ranks)}
    return [inverse[(a*r+b)%P] for r in ranks]


def paths(row,update):
    position = 0
    direction = 1
    yield position
    for t in range(1,len(row)):
        if t>=2 and row[t] == update[row[t-2]]:
            direction = -direction
        position += direction
        yield position


def static_obstruction(row,start):
    old = {}
    for i,(value,pos) in enumerate(zip(row[start:],paths(row[start:],range(P))),start):
        if pos in old and row[old[pos]] != value:
            return [old[pos],i]
        old.setdefault(pos,i)
    return None


def plant(seed, shapes, key, charts):
    rng = random.Random(seed)
    update = table(charts,key)
    generated, tapes, moves = [],[],[]
    for shape in shapes:
        for attempt in range(1000):
            initial = rng.sample(range(P),P)
            position = 0
            direction = 1
            current = initial[:]
            cells, steps = [current[position]],[]
            for i in range(1,len(shape)):
                if i>1 and rng.random() < 0.11:
                    direction = -direction
                a,b = (position+direction)%P,(position-direction)%P
                if current[a] == current[b] or current[a] == cells[-1]:
                    break
                current[position] = update[current[position]]
                position = a
                cells.append(current[position])
                steps.append(direction)
            else:
                generated.append(cells)
                tapes.append(initial)
                moves.append(steps)
                break
        else:
            raise ValueError("No uniquely readable planted tape")
    return dict(seed=seed,key=key,rows=generated,tapes=tapes,moves=moves,update=update)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",entry,IMAGE]


def packed(batch,charts):
    lines = [f"{len(charts)} {len(batch)}"]
    lines.extend(" ".join(map(str,q)) for q in charts)
    for _, rows in batch:
        lines.append(str(len(rows)))
        lines.extend(f"{len(row)} "+" ".join(map(str,row)) for row in rows)
    return "\n".join(lines)+"\n"


def parse(line, charts):
    count,*values = map(int,line.split())
    assert len(values)==3*count
    charts_keys = [values[i:i+3] for i in range(0,len(values),3)]
    seen = {}
    for key in charts_keys:
        seen.setdefault(tuple(table(charts,key)),key)
    return dict(descriptions=count,distinct=[dict(update=perm,key=key) for perm,key in seen.items()])


def main():
    named = json.loads(CORPUS.read_bytes())["full"]
    eyes = list(named.values())
    assert sum(map(len,eyes))==1036
    charts,_ = atlas()
    plants = [plant(111201,eyes,[0,7,12],charts),plant(111202,eyes,[139,13,9],charts)]
    perm = random.Random(111290).sample(range(P),P)
    null = [[perm[x] for x in row] for row in eyes]
    batch = [(str(p["seed"]),p["rows"][:7]) for p in plants]
    batch.extend((f"{name}_{start}",[row[start:] for row in rows])
                 for (name,rows), start in product((("eyes",eyes),("renamed",null)),(0,1)))
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    raw = subprocess.run(tool("/out/scan"),input=packed(batch,charts),text=True,capture_output=True,
                         check=True,timeout=420)
    records = dict(zip((name for name,_ in batch),
                       (parse(line,charts) for line in raw.stdout.splitlines()),strict=True))
    for name,r in records.items():
        print(name,r["descriptions"],len(r["distinct"]),flush=True)
    static = {name:[static_obstruction(row,start) for start in (0,1)] for name,row in named.items()}
    print("static unrolled",static,flush=True)
    receipt = dict(corpus_sha256=sha(CORPUS),source_sha256=sha(Path(__file__)),
                   scanner_sha256=sha(HERE/"scan.cpp"),binary_sha256=sha(HERE/"scan"),
                   budget=len(charts)*82*83, plants=plants, records=records, controls=perm, static=static,
                   coordinates="zero-based header-inclusive. Tape starts at site 0, first move +1 up to reflection.",
                   prior_exposure=True)
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
