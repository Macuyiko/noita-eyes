import hashlib
import json
import random
import subprocess
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83
CAP = 12
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cmd(program):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE.parent},target=/exp","-w","/exp/affine_slot_partners",
            "--entrypoint",program,IMAGE]


def legal(width, u, t):
    return all((t+u*i)%N>=width for i in range(width))


def geometries():
    return [[max(k for k in range(42) if legal(k,u,t)) for t in range(N)] for u in range(1,N)]


def run(rows, keys):
    form = lambda r: " ".join(map(str,r))+"\n"
    source = "".join(form([len(r),*r]) for r in rows)+form([CAP])+"".join(form(key) for key in keys)
    native = subprocess.run(cmd("./scan"),input=source,text=True,capture_output=True,
                            check=True,timeout=240)
    return list(map(int,native.stdout.split()))


def plant(template, key, seed):
    rng = random.Random(seed)
    a,u,s,k = key
    starting = list(range(N))
    rng.shuffle(starting)
    nodes = {}
    for row in template:
        for i,c in enumerate(row):
            nodes.setdefault(tuple(row[:i]),{})[c]=None
    for fork in nodes.values():
        for c,h in zip(fork,rng.sample(range(k),len(fork)),strict=True):
            fork[c]=h
    panel_streams, inputs = [], []
    for row in template:
        p=list(starting)
        stream=[]
        word=[]
        for i,c in enumerate(row):
            h = nodes[tuple(row[:i])][c]
            word.append(h)
            stream.append(p[h])
            peer = (a+u*h)%N
            p[h],p[peer] = p[peer],p[h]
            p=p[-s:]+p[:-s]
        panel_streams.append(stream)
        inputs.append(word)
    return dict(seed=seed,key=key,starting=starting,rows=panel_streams,inputs=inputs)


def main():
    raw = (ROOT/"data/corpus.json").read_bytes()
    rows = list(json.loads(raw)["full"].values())
    assert sum(map(len,rows))==1036
    hashes = {p:(HERE.parent/"mirror_swap_rotate"/p).read_bytes()
              for p in ("scan.cpp","shared_heads.cpp")}
    g = geometries()
    assert {u for u in range(2,82) if max(g[u-1])>=22}=={2,41,42,81}
    subprocess.run(cmd("g++")+["-O3","-std=c++17","-fopenmp","scan.cpp","-o","scan"],
                   check=True,timeout=90)
    controls = []
    for i,u in enumerate((2,41,42,81)):
        t = g[u-1].index(28)
        s = 17 + i*7
        control = plant(rows,[(t-s)%N,u,s,28],110400+i)
        control["pass"] = run(control["rows"],[control["key"]])[0]
        assert control["pass"]>0
        controls.append(control)
    output = {}
    for frame, data in (("ordinary",rows),("external",[r[1:] for r in rows])):
        for width in (28,27,26):
            keys = [[(t-s)%N,u,s,width] for u in (2,41,42,81)
                    for t,k in enumerate(g[u-1]) if k>=width for s in range(1,N)]
            status = run(data,keys)
            assert len(keys)==len(status)
            tag=f"{frame}{width}"
            output[tag]=[[*p,q] for p,q in zip(keys,status,strict=True)]
            print(tag,Counter(q<0 for q in status),flush=True)
    packet = dict(corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
                  native_sha256=sha((HERE/"scan.cpp").read_bytes()),
                  mirror_sha256={k:sha(v) for k,v in hashes.items()}, geometry=g,
                  pass_limit=CAP, prior_exposure=True, controls=controls, results=output)
    (HERE/"result.json").write_text(json.dumps(packet,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
