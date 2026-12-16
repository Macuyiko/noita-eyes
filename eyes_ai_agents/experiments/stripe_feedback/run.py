"""Exhaustive reversible stripe-feedback scan on the 26-trigram layout."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.alternating_rank_atlas.run import atlas


P = 83
WIDTH = 26
CORPUS = ROOT/"data/corpus.json"
MODES = tuple(product((False,True),(-1,0,1)))
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def geometry(length,mode):
    snake,delta = MODES[mode]
    for start in range(WIDTH,length,WIDTH):
        columns = list(range(min(length-start,WIDTH)))
        if snake and start//WIDTH%2:
            columns.reverse()
        side = None
        for col in columns:
            t = start+col
            yield t,start-WIDTH+(col+delta)%WIDTH,side
            side = t


def decode(rows,key,external=False):
    chart,mode,r,s = key
    return [{t:(chart[row[t]]-r*chart[row[up]]-s*(chart[row[side]] if side is not None else 0))%P
             for t,up,side in geometry(len(row),mode) if not external or up != 0}
            for row in rows]


def plant(seed, shapes, charts, descriptor):
    q,mode,r,s = descriptor
    chart = charts[q]
    inverse = {rank:i for i,rank in enumerate(chart)}
    rng = random.Random(seed)
    palette = rng.sample(range(P),37)
    rows,codes = [],[]
    for shape in shapes:
        row = [rng.randrange(P) for _ in shape[:WIDTH]]+[None]*(len(shape)-WIDTH)
        decoded = {}
        for t,up,side in geometry(len(row),mode):
            before = 0 if side is None else chart[row[side]]
            u = rng.choice(palette)
            row[t] = inverse[(r*chart[row[up]]+s*before+u)%P]
            decoded[t] = u
        rows.append(row)
        codes.append(decoded)
    return dict(seed=seed, key=descriptor, rows=rows, palette=palette, codes=codes)


def tool(executable):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",executable,IMAGE]


def native_format(cases,charts):
    lines = [f"{len(charts)} {len(cases)}"]
    lines.extend(" ".join(map(str,q)) for q in charts)
    for _, rows, external in cases:
        for mode in range(len(MODES)):
            flattened = [[row[t],row[up],P if side is None else row[side]]
                         for row in rows for t,up,side in geometry(len(row),mode)
                         if not external or up != 0]
            lines.append(str(len(flattened)))
            lines.extend(" ".join(map(str,triple)) for triple in flattened)
    return "\n".join(lines)+"\n"


def main():
    rows = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows)) == 1036
    charts,_ = atlas()
    sources = [plant(111001,rows,charts,(18,1,7,19)),
               plant(111002,rows,charts,(139,5,63,40))]
    permutation = random.Random(111090).sample(range(P),P)
    renamed = [[permutation[x] for x in row] for row in rows]
    cases = [(str(pp["seed"]),pp["rows"][:7],False) for pp in sources]
    cases.extend((name+str(int(skip)),v,skip) for name,v in (("eyes",rows),("renamed",renamed))
                 for skip in (False,True))
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    output = subprocess.run(tool("/out/scan"),input=native_format(cases,charts),
                            check=True,text=True,capture_output=True,timeout=420)
    output = [list(map(int,line.split())) for line in output.stdout.splitlines()]
    assert len(output) == len(cases)
    result = {}
    for (name,block,external),(width,q,mode,r,s) in zip(cases,output):
        decoded = decode(block,(charts[q],mode,r,s),external)
        assert len({v for row in decoded for v in row.values()}) == width
        result[name] = dict(width=width,key=[q,mode,r,s],positions=sum(map(len,decoded)))
        print(name,result[name],flush=True)
    for pp in sources:
        q,mode,r,s = result[str(pp["seed"])]["key"]
        pp["recovery"] = (tuple(pp["key"])==(q,mode,r,s)
                          and decode(pp["rows"][-2:],(charts[q],mode,r,s))==pp["codes"][-2:])
    hashes = dict(corpus=sha(CORPUS),source=sha(Path(__file__)),native=sha(HERE/"scan.cpp"),
                  binary=sha(HERE/"scan"),atlas=sha256(json.dumps(charts).encode()).hexdigest())
    receipt = dict(hashes=hashes,cases=result,sources=sources,permutation=permutation,
                   first_stripe="26 visible primers",chart_count=len(charts),
                   budget=len(charts)*6*82*83,coordinates="zero-based header-inclusive",
                   exposure="All Eyes target/control cells previously exposed. Plants discover on first seven panels.")
    (HERE/"result.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
