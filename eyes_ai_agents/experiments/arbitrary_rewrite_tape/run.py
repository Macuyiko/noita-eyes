"""Fixed-budget turn search for an unknown permutation on the tape alphabet."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
CAP = 500_000
P = 83


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def plant(shapes, seed, reversal_rate):
    rng = random.Random(seed)
    update = rng.sample(range(P),P)
    tapes, encoded, steps = [],[],[]
    for n in shapes:
        for _ in range(2000):
            initial = rng.sample(range(P),P)
            tape = initial[:]
            pos, direction = 0, 1
            row, moves = [tape[pos]],[]
            for t in range(1,n):
                if t>1 and rng.random()<reversal_rate:
                    direction *= -1
                next_pos, other = (pos+direction)%P, (pos-direction)%P
                if tape[next_pos] in (tape[other],tape[pos]):
                    break
                tape[pos] = update[tape[pos]]
                pos = next_pos
                row.append(tape[pos])
                moves.append(direction)
            else:
                tapes.append(initial)
                encoded.append(row)
                steps.append(moves)
                break
        else:
            raise ValueError("No uniquely readable panel was generated")
    return dict(seed=seed, update=update, tapes=tapes, rows=encoded, moves=steps, reversal_rate=reversal_rate)


def decode(row, update):
    route = [0]
    d = 1
    for t in range(1,len(row)):
        if t>1 and update[row[t-2]]==row[t]:
            d = -d
        route.append((route[-1]+d)%P)
    initial = [None]*P
    last = [None]*P
    for site, eye in zip(route,row):
        if last[site] is None:
            initial[site] = eye
        elif update[last[site]]!=eye:
            return None
        last[site]=eye
    state = initial[:]
    forbidden = [set() for _ in range(P)]
    for t,(source,dest) in enumerate(zip(route,route[1:]),1):
        other = (2*source-dest)%P
        assert state[dest]==row[t]
        if state[other]==row[t]:
            return None
        if state[other] is None:
            forbidden[other].add(row[t])
            if len(forbidden[other])==P:
                return None
        state[source] = update[row[t-1]]
    for i,x in enumerate(initial):
        if x is None:
            initial[i] = min(set(range(P))-forbidden[i])
    moves = [1 if (b-a)%P==1 else -1 for a,b in zip(route,route[1:])]
    return dict(tape=initial,moves=moves)


def tool(executable):
    return ["docker","run","--rm","-i","--cpus=16","-e","OMP_NUM_THREADS=16",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out",
            "--entrypoint",executable,IMAGE]


def solve(rows, tag):
    data = [f"{len(rows)} {CAP}"]
    data.extend(" ".join(map(str,[len(row),*row])) for row in rows)
    raw = subprocess.run(tool("/out/search"),input="\n".join(data)+"\n",
                         capture_output=True,text=True,check=True,timeout=150)
    full = []
    for line in raw.stdout.splitlines():
        shard,status,nodes,*key = map(int,line.split())
        fit = dict(shard=shard,status=status,nodes=nodes)
        if status==1:
            assert sorted(key)==list(range(P))
            certificate = [decode(row,key) for row in rows]
            assert all(item is not None for item in certificate)
            fit.update(key=key,certificate=certificate)
        else:
            assert not key
        full.append(fit)
    assert [s["shard"] for s in full]==list(range(16))
    stat = Counter(s["status"] for s in full)
    print(tag,dict(stat),sum(s["nodes"] for s in full),flush=True)
    return full


def main():
    rows = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    lengths = list(map(len,rows))
    plants = [plant(lengths,111301,0.055),plant(lengths,111302,0.095)]
    assert all(decode(row,p["update"])["moves"]==moves
               for p in plants for row,moves in zip(p["rows"],p["moves"]))
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","search.cpp","-o","search"],
                   check=True,timeout=90)
    for p in plants:
        records = solve(p["rows"][:7],str(p["seed"]))
        first = next((r for r in records if r["status"]==1),None)
        p["search"] = records
        if first:
            validation = [decode(r,first["key"]) for r in p["rows"][-2:]]
            p["exact_key"] = first["key"]==p["update"]
            p["reserve_exact"] = all(item and item["moves"]==expected
                                     for item,expected in zip(validation,p["moves"][-2:]))
            print("reserve",p["seed"],p["exact_key"],p["reserve_exact"],flush=True)
    # A full compatibility probe requires a verified blind witness in each
    # control. Even when the rule is not identifiable, a witnessed target
    # fit would establish compatibility under this exact physical model.
    gate = all(any(r["status"]==1 for r in p["search"]) for p in plants)
    result = {}
    if gate:
        for first in (0,1):
            result[str(first)] = solve([r[first:] for r in rows],f"eyes_{first}")
    out = dict(corpus_sha256=sha(CORPUS),source_sha256=sha(HERE/"run.py"),
               native_sha256=sha(HERE/"search.cpp"),bin_sha256=sha(HERE/"search"),
               prior_exposure=True,coords="zero-based header-inclusive",
               budget_per_shard=CAP,plants=plants,gate=gate,result=result)
    (HERE/"result.json").write_text(json.dumps(out,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
