import hashlib
import itertools
import json
import random
import runpy
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def starting(mode, chart, cut):
    if mode == 0:
        q = sorted(range(N),key=lambda v:(chart+1)*v%N)
    else:
        a, g = divmod(chart,120)
        axis = list(itertools.permutations(range(3)))[a]
        glyph = list(itertools.permutations(range(5)))[g]

        def rank(v):
            digits = v//25,v//5%5,v%5
            return tuple(glyph[digits[i]] for i in axis)
        q = sorted(range(N),key=rank)
    return q[-cut:] + q[:-cut] if cut else q


def replay(data, mode, key):
    chart,a,s,cut,k = key
    result = []
    for row in data:
        deck = starting(mode,chart,cut)
        recovered = []
        for v in row:
            i = deck.index(v)
            if i >= k:
                break
            recovered.append(i)
            j = (a-i)%N
            deck[i],deck[j] = deck[j],deck[i]
            deck = deck[-s:]+deck[:-s]
        result.append(recovered)
    return result


def generate(lengths, mode, key, seed):
    chart,a,s,cut,k = key
    rng = random.Random(seed)
    output, input = [], []
    for n in lengths:
        deck = starting(mode,chart,cut)
        seq = [rng.randrange(k) for _ in range(n)]
        row = []
        for i in seq:
            row.append(deck[i])
            j = (a-i)%N
            deck[i],deck[j] = deck[j],deck[i]
            deck = deck[-s:]+deck[:-s]
        output.append(row)
        input.append(seq)
    return dict(mode=mode,key=key,seed=seed,rows=output,selectors=input)


def scan(rows, mode, base):
    content = f"{mode} {len(rows)}\n"+"".join(" ".join(map(str,[len(r),*r]))+"\n" for r in rows)
    response = subprocess.run(base["cmd"]("/out/structured"),input=content,text=True,capture_output=True,
                              check=True,timeout=240)
    parts = response.stdout.splitlines()
    tag, families, checked, frontier = parts[-1].split()
    assert tag=="TOTAL" and int(families)==(82,720)[mode]
    keys = [list(map(int,r.split())) for r in parts[:-1]]
    assert all(list(map(len,replay(rows,mode,key)))==list(map(len,rows)) for key in keys)
    return dict(charts=int(families),screened=int(checked),keys=keys,failed_path_max=int(frontier))


def main():
    raw = (ROOT/"data/corpus.json").read_bytes()
    corpus = list(json.loads(raw)["full"].values())
    body = [r[1:] for r in corpus]
    assert sum(map(len,corpus)) == 1036
    base = runpy.run_path(str(HERE/"run.py"))
    subprocess.run(base["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","structured.cpp","-o","structured"],
                   check=True,timeout=90)
    keys = [[43,49,31,23,40],[485,53,25,11,39]]
    plants = []
    for mode in range(2):
        p = generate(list(map(len,body)),mode,keys[mode],110210+mode)
        result = scan(p["rows"][:-2],mode,base)
        assert p["key"] in result["keys"]
        p["reserve_exact"] = [k for k in result["keys"] if
                             replay(p["rows"][-2:],mode,k)==p["selectors"][-2:]]
        p["training_results"] = result
        assert p["key"] in p["reserve_exact"]
        plants.append(p)
        print("control",mode,len(result["keys"]),len(p["reserve_exact"]),flush=True)
    tests = []
    for mode, (frame, rows) in itertools.product(range(2),(("ordinary",corpus),("external",body))):
        result = scan(rows,mode,base)
        tests.append(dict(frame=frame,mode=mode,**result))
        print(frame,mode,result["screened"],len(result["keys"]),flush=True)
    report = dict(corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
                  native_sha256=sha((HERE/"structured.cpp").read_bytes()), prior_exposure=True,
                  tests=tests, plants=plants)
    (HERE/"structured.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
