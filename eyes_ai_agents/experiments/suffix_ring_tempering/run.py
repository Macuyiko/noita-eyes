import ctypes
import hashlib
import json
import math
import multiprocessing
import random
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N933 = HERE.parent/"suffix_ring_all_inside/result.json"
N927 = HERE.parent/"suffix_ring_jump"
N = 83
M = 93
ARRAY = ctypes.c_int*N
LIB = WORDS = None


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prep(words):
    global LIB,WORDS
    LIB = ctypes.CDLL(str(HERE/"fit.dll"))
    ints = ctypes.POINTER(ctypes.c_int)
    LIB.score.argtypes = [ints,ints]
    LIB.score.restype = ctypes.c_int
    LIB.batch.argtypes = [ints,ints,ctypes.c_double,ctypes.c_int,
                          ctypes.POINTER(ctypes.c_uint64),ints,ints,ints]
    LIB.batch.restype = ctypes.c_int
    WORDS = (ctypes.c_int*(M*6))(*(c for row in words for c in row))


def batch(inputs):
    ring,seed,temp = inputs
    current,best = ARRAY(*ring),ARRAY()
    state = ctypes.c_uint64(seed)
    best_cost = ctypes.c_int()
    counters = (ctypes.c_int*5)()
    energy = LIB.batch(WORDS,current,temp,8192,ctypes.byref(state),best,
                       ctypes.byref(best_cost),counters)
    assert 0<=best_cost.value<=energy
    return dict(ring=list(current),seed=state.value,energy=energy,best=list(best),
                best_energy=best_cost.value,counts=list(counters))


def literal_energy(words, ring):
    slots = [dict((c,i) for i,c in enumerate(x for x in ring if x!=b)) for b in range(N)]
    def jump(a,b,c):
        return (slots[b][c]-slots[b][a])%82
    return sum(min(d,83-d)**2 for w in words if (d:=(jump(*w[:3])-jump(*w[3:]))%83))


def words_for(rows,eqs):
    return [[c for panel,t in e["cells"] for c in rows[panel][t-2:t+1]] for e in eqs]


def fit(words, known):
    prep(words)
    rng = random.Random(936000)
    exchange = random.Random(936200)
    seeds = [936100+i for i in range(16)]
    rounds = []
    temps = [0.5*512**(i/15) for i in range(16)]
    start = [rng.sample(range(N),N) for _ in temps]
    for _ in range(300):
        ring = rng.sample(range(N),N)
        assert LIB.score(WORDS,ARRAY(*ring))==literal_energy(words,ring)
    if known:
        assert LIB.score(WORDS,ARRAY(*known))==literal_energy(words,known)==0
    best_cost,best = min((literal_energy(words,r),r) for r in start)
    rings = [r[:] for r in start]
    reason = "ROUND_CAP"
    begin = time.perf_counter()
    with ProcessPoolExecutor(max_workers=16,mp_context=multiprocessing.get_context("spawn"),
                             initializer=prep,initargs=(words,)) as pool:
        for index in range(256):
            output = list(pool.map(batch,zip(rings,seeds,temps)))
            costs = [p["energy"] for p in output]
            rings = [p["ring"] for p in output]
            seeds = [p["seed"] for p in output]
            for p in output:
                if p["best_energy"]<best_cost:
                    best_cost,best = p["best_energy"],p["best"]
            exchanges = []
            for i in range(index%2,15,2):
                j=i+1
                ratio = (1/temps[i]-1/temps[j])*(costs[i]-costs[j])
                u = exchange.random()
                accept = ratio>=0 or u<math.exp(ratio)
                if accept:
                    rings[i],rings[j] = rings[j],rings[i]
                    costs[i],costs[j] = costs[j],costs[i]
                exchanges.append(dict(pair=[i,j],ratio=ratio,u=u,accept=accept))
            elapsed = time.perf_counter()-begin
            rounds.append(dict(output=output,exchanges=exchanges,elapsed=elapsed))
            if index%32==31:
                print("round",index+1,"best",best_cost,"seconds",round(elapsed,2),flush=True)
            if best_cost==0:
                reason = "ZERO"
                break
            if elapsed>=120:
                reason = "TIME_GUARD"
                break
    return dict(start=start,temps=temps,rounds=rounds,reason=reason,best=best,best_cost=best_cost)


def main():
    result = HERE/"result.json"
    assert not result.exists()
    compiler = Path(read(HERE.parent/"naugam_origin_dfs/build.json")["compiler"])
    native = HERE/"fit.dll"
    command = [str(compiler),"cc","-O3","-shared","-o",str(native),str(HERE/"fit.c"),"-lm"]
    subprocess.run(command,check=True)
    source_file = N927/"sources.json"
    raw = ROOT/"data/corpus.json"
    sources = read(source_file)
    target = read(raw)["full"]
    equations = read(N933)["retained"]
    assert len(equations)==93
    outcomes = []
    for i,(rows,key) in enumerate([(s["rows"],s["ring"]) for s in sources]+[(target,None)]):
        assert sum(map(len,rows.values()))==1036
        words = words_for(rows,equations)
        outcome = fit(words,key)
        outcome.update(words=words)
        path = HERE/f"case{i}.json"
        path.write_text(json.dumps(outcome,separators=(",",":")))
        print(i,outcome["reason"],outcome["best_cost"],len(outcome["rounds"]),flush=True)
        outcomes.append(dict(path=path.name,sha256=sha(path)))
    paths = [raw,source_file,N933,native,HERE/"fit.c",HERE/"run.py",HERE/"PLAN.md"]
    result.write_text(json.dumps(dict(outcomes=outcomes,command=command,compiler_sha256=sha(compiler),
         keys=[hashlib.sha256(bytes(s["ring"])).hexdigest() for s in sources],
         hashes={p.relative_to(ROOT).as_posix():sha(p) for p in paths}),indent=2))


if __name__=="__main__":
    main()
