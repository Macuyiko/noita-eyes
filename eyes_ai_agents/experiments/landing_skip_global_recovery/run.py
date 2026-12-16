import ctypes
import hashlib
import json
import math
import random
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCES = HERE.parent/"landing_skip_near_maximum/sources.json"
BUILD = HERE.parent/"naugam_origin_dfs/build.json"
N, TERMS, STEPS = 83,1009,8192
TEMPS = [0.5*64**(i/15) for i in range(16)]
ARRAY = ctypes.c_int*N


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(path.read_bytes())


def save(path, value):
    path.write_text(json.dumps(value,separators=(",",":"))+"\n",encoding="ascii")


def pack(rows):
    return [tuple(row[t-2:t+1]) for row in rows.values() for t in range(3,len(row))]


def literal(words,ring,code,full=False):
    rank = {label:i for i,label in enumerate(ring)}
    count = 0
    emitted = []
    for x,y,z in words:
        a,b,c = rank[x],rank[y],rank[z]
        direct = (c-a)%N
        options = [direct,(b-a)%N] if (a+c)%N == (2*b)%N else [direct]
        if full:
            possible = []
            for u in code:
                landing = (a+u)%N
                seen = landing if landing!=b else (landing+u)%N
                if seen==c:
                    possible.append(u)
                    prior = (c-u)%N
                    if prior==b:
                        prior = (prior-u)%N
                    assert prior==a
            assert sorted(possible)==sorted(set(options)&code)
            if possible:
                assert len(possible)==1
                emitted.append(possible[0])
        count += not any(d in code for d in options)
    return count,emitted


def starts(index,key, oracle):
    offset = 10000*index
    rng = random.Random(944000+offset)
    rings = []
    for _ in TEMPS:
        if oracle:
            ring = key[:]
            indices = rng.sample(range(2,N),24)
            for a,b in zip(indices[::2],indices[1::2],strict=True):
                ring[a],ring[b] = ring[b],ring[a]
        else:
            ring = [17,36]+rng.sample(sorted(set(range(N))-{17,36}),N-2)
        rings.append(ring)
    return rings


def native_lib():
    cpp = ctypes.CDLL(str(HERE/"fit.dll"))
    ints = ctypes.POINTER(ctypes.c_int)
    cpp.score.argtypes = [ints,ints,ints]
    cpp.score.restype = ctypes.c_int
    cpp.batch.argtypes = [ints,ints,ints,ctypes.c_double,ctypes.c_int,
                           ctypes.POINTER(ctypes.c_uint64),ints,ints,ints]
    cpp.batch.restype = ctypes.c_int
    return cpp


def fit(index,source,cpp):
    key = source["ring"]
    oracle = index>=2
    words = pack(source["rows"])
    assert len(words)==TERMS
    bitbook = {0,*source["book"]}
    book = ARRAY(*(int(u in bitbook) for u in range(N)))
    words_buffer = (ctypes.c_int*(TERMS*3))(*(x for word in words for x in word))
    if not oracle:
        test = random.Random(944900+index)
        for _ in range(128):
            ring = [17,36]+test.sample(key[2:],N-2)
            expected,_ = literal(words,ring,bitbook,full=True)
            assert cpp.score(words_buffer,ARRAY(*ring),book)==expected
        assert cpp.score(words_buffer,ARRAY(*key),book)==literal(words,key,bitbook,full=True)[0]==0
    offset = 10000*index
    seq = [944100+offset+i for i in range(16)]
    exchange_rng = random.Random(944200+offset)
    initial = starts(index,key,oracle)
    rings = [r[:] for r in initial]
    costs = [cpp.score(words_buffer,ARRAY(*r),book) for r in rings]
    best_score,best_ring = min(zip(costs,rings,strict=True))
    first = best_score
    rounds = []
    state = "ROUND_CAP"

    def worker(request):
        ring,seed,temp = request
        current,best = ARRAY(*ring),ARRAY()
        prng = ctypes.c_uint64(seed)
        low = ctypes.c_int()
        stats = (ctypes.c_int*2)()
        score = cpp.batch(words_buffer,current,book,temp,STEPS,ctypes.byref(prng),
                          best,ctypes.byref(low),stats)
        assert 0<=low.value<=score
        return [list(current),prng.value,score,list(best),low.value,list(stats)]

    begin = time.monotonic()
    with ThreadPoolExecutor(max_workers=16) as pool:
        for tick in range(128):
            data = list(pool.map(worker,zip(rings,seq,TEMPS,strict=True)))
            rings = [item[0] for item in data]
            seq = [item[1] for item in data]
            costs = [item[2] for item in data]
            for _,_,_,candidate,energy,_ in data:
                if energy<best_score:
                    best_score,best_ring = energy,candidate
            swaps = []
            for left in range(tick%2,15,2):
                right = left+1
                ratio = (1/TEMPS[left]-1/TEMPS[right])*(costs[left]-costs[right])
                u = exchange_rng.random()
                accept = ratio>=0 or u<math.exp(ratio)
                if accept:
                    rings[left],rings[right] = rings[right],rings[left]
                    costs[left],costs[right] = costs[right],costs[left]
                swaps.append([left,right,ratio,u,accept])
            elapsed = time.monotonic()-begin
            rounds.append(dict(endpoints=data,swaps=swaps,elapsed=elapsed))
            if best_score==0:
                state = "ZERO"
                break
            if elapsed>=180:
                state = "TIME_GUARD"
                break
    return dict(index=index,oracle=oracle,initial=initial,initial_best=first,
                best=best_ring,best_score=best_score,state=state,rounds=rounds)


def main():
    output = HERE/"result.json"
    assert not output.exists()
    compiler = Path(read(BUILD)["compiler"])
    dll = HERE/"fit.dll"
    args = [str(compiler),"cc","-O3","-shared","-o",str(dll),str(HERE/"fit.c"),"-lm"]
    subprocess.run(args,check=True,timeout=120)
    cpp = native_lib()
    template = read(CORPUS)["full"]
    plants = read(SOURCES)
    assert all(sum(map(len,r.values()))==1036 for r in [template]+[p["rows"] for p in plants])
    for p in plants:
        assert all(p["rows"][name][:3]==row[:3] and len(p["rows"][name])==len(row)
                   for name,row in template.items())
    cases = []
    for k in range(4):
        if k==2 and all(c["state"]=="ZERO" for c in cases):
            break
        p = plants[k%2]
        outcome = fit(k,p,cpp)
        out = HERE/f"case{k}.json"
        save(out,outcome)
        state, score = outcome["state"],outcome["best_score"]
        agree = sum(a==b for a,b in zip(outcome["best"],p["ring"],strict=True))
        cases.append(dict(path=out.name,sha256=sha(out),state=state,best_score=score,agreement=agree))
        print(k,state,outcome["initial_best"],score,agree,len(outcome["rounds"]),
              round(outcome["rounds"][-1]["elapsed"],2),flush=True)
    deps = [CORPUS,SOURCES,BUILD,dll,HERE/"fit.c",HERE/"PLAN.md",Path(__file__).resolve()]
    save(output,dict(cases=cases,command=args,compiler_sha256=sha(compiler),
        key_hashes=[digest(bytes(p["ring"])) for p in plants],
        hashes={p.relative_to(ROOT).as_posix():sha(p) for p in deps}))


if __name__=="__main__":
    main()
