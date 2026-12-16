import hashlib
import itertools
import json
import random
import runpy
import subprocess
from collections import Counter, defaultdict
from pathlib import Path


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def extract(filename):
    data=(HERE/filename).read_bytes()
    return data,json.loads(data)


def geometry():
    counts=[[0]*N for _ in range(N-1)]
    for u in range(1,N):
        for k in range(1,42):
            forbidden={((p-u*i)%N) for p,i in itertools.product(range(k),repeat=2)}
            for t in set(range(N))-forbidden:
                counts[u-1][t]=k
    assert all(sorted(counts[u-1])==sorted(counts[pow(u,-1,N)-1]) for u in range(1,N))
    return counts


def cycle(x,u,t):
    path=[]
    while x not in path:
        path.append(x)
        x=(t+u*x)%N
    assert x==path[0]
    return path


def readouts(shape):
    return set(range(shape)) if shape!=41 else {x*x%N for x in range(1,N)}


def simulate(rows,root,a,u,s,allowed):
    decoded=[]
    for row in rows:
        p={c:i for i,c in enumerate(root)}
        recovered=[]
        for c in row:
            head=p[c]
            if head not in allowed:
                break
            recovered.append(head)
            partner=(a+u*head)%N
            p={label:((partner if i==head else head if i==partner else i)+s)%N for label,i in p.items()}
            assert p[c] not in allowed
        decoded.append(recovered)
    return decoded


def main():
    helper=runpy.run_path(str(HERE/"run.py"))
    base_raw,base=extract("result.json")
    residue_raw,residue=extract("residue.json")
    structured_raw,structured=extract("structured.json")
    raw=(ROOT/"data/corpus.json").read_bytes()
    assert all(q["corpus_sha256"]==sha(raw) for q in (base,residue,structured))
    assert base["native_sha256"]==residue["kernel_sha256"]==sha((HERE/"scan.cpp").read_bytes())
    assert base["source_sha256"]==sha((HERE/"run.py").read_bytes())
    assert residue["native_sha256"]==sha((HERE/"residue.cpp").read_bytes())
    assert residue["source_sha256"]==sha((HERE/"residue.py").read_bytes())
    assert structured["source_sha256"]==sha((HERE/"structured.py").read_bytes())
    assert structured["native_sha256"]==sha((HERE/"structured.cpp").read_bytes())
    assert structured["base_sha256"]==sha(base_raw) and structured["residue_sha256"]==sha(residue_raw)
    rows=list(json.loads(raw)["full"].values())
    assert sum(map(len,rows))==1036
    exact=geometry()
    assert exact==base["geometry"]
    maxima=Counter(map(max,exact))
    assert sum(m>28 for m in map(max,exact))==2
    assert {u for u in range(2,82) if max(exact[u-1])>=22}=={2,41,42,81}
    squares=readouts(41)
    assert 1 in squares and 2 not in squares and len(squares)==41
    cycle_census=Counter()
    slopes=[]
    for u in range(2,N):
        period=len(cycle(1,u,0))
        cycle_census[period]+=1
        if period==82:
            slopes.append(u)
            for t in (0,1,42,82):
                center=t*pow(1-u,-1,N)%N
                chain=cycle((center+1)%N,u,t)
                assert len(chain)==82 and center not in chain
                assert set(chain[::2])=={(center+x)%N for x in squares}
                assert set(chain[1::2])=={(center+2*x)%N for x in squares}
    assert cycle_census=={2:1,41:40,82:40}
    for p in base["controls"]:
        a,u,s,k=p["key"]
        assert simulate(p["rows"],p["starting"],a,u,s,set(range(k)))==p["inputs"]
    for p in residue["plants"]:
        u,s=p["key"]
        assert simulate(p["rows"],p["starting"],-s%N,u,s,squares)==p["inputs"]
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","reference.cpp","-o","reference"],
                   check=True,timeout=90)
    def verdict(r, keys):
        form=lambda q:" ".join(map(str,q))+"\n"
        data="".join(form([len(w),*w]) for w in r)+form([base["pass_limit"]])
        data+="".join(form(x) for x in keys)
        o=subprocess.run(helper["cmd"]("./reference"),input=data,text=True,capture_output=True,
                         check=True,timeout=140)
        return list(map(int,o.stdout.split()))

    rng=random.Random(1104)
    inspected={}
    for tag, results in base["results"].items():
        on=rows if tag.startswith("ordinary") else [r[1:] for r in rows]
        k=int(tag[-2:])
        keys=[[(t-s)%N,u,s,k] for u in (2,41,42,81) for t,w in enumerate(exact[u-1])
              if w>=k for s in range(1,N)]
        assert [r[:4] for r in results]==keys
        strata=defaultdict(list)
        for key in results:
            strata[key[1],key[-1]<0].append(key)
        tried=[r for pool in strata.values() for r in rng.sample(pool,min(2,len(pool)))]
        assert verdict(on,[r[:4] for r in tried])==[r[-1] for r in tried]
        inspected[tag]=len(tried)
    for tag, results in residue["results"].items():
        on=rows if tag=="ordinary" else [r[1:] for r in rows]
        assert [r[:2] for r in results]==[[u,s] for u in slopes for s in (1,2)]
        assert all(v>0 for u,s,v in results)
        tried=rng.sample(results,8)
        assert verdict(on,[[-s%N,u,s,0] for u,s,v in tried])==[v for u,s,v in tried]
        inspected[tag+"41"]=len(tried)

    physical=runpy.run_path(str(HERE/"structured.py"))
    for plant in structured["controls"]:
        i,cut,a,u,s=plant["key"]
        assert plant["reserve"]==[plant["key"]]
        root=physical["make_order"](plant["mode"],i,cut)
        assert simulate(plant["rows"],root,a,u,s,readouts(plant["shape"]))==plant["inputs"]
    settings={28:[r[:3] for r in base["results"]["ordinary28"]],
              41:[[-s%N,u,s] for u,s,_ in residue["results"]["ordinary"]]}
    structured_audit={}
    for record in structured["results"]:
        assert not record["keys"]
        frame,mode,width=record["frame"],record["mode"],record["width"]
        on=rows if frame=="ordinary" else [r[1:] for r in rows]
        active=readouts(width)
        candidates=0
        sampled=0
        for i in range((82,720)[mode]):
            order=physical["make_order"](mode,i,0)
            starts={order.index(r[0]) for r in on}
            for cut in range(N):
                if not all((j+cut)%N in active for j in starts):
                    continue
                candidates+=len(settings[width])
                if frame!="ordinary" and (13*i+cut)%181:
                    continue
                root=order[-cut:]+order[:-cut] if cut else order
                for a,u,s in settings[width]:
                    assert any(len(a_)!=len(b) for a_,b in zip(simulate(on,root,a,u,s,active),on,strict=True))
                    sampled+=1
        assert record["checks"]==candidates
        structured_audit[f"{frame}_{mode}_{width}"]=sampled
    report=dict(status="PASS", corpus_sha256=sha(raw), result_sha256=sha(base_raw),
                residue_sha256=sha(residue_raw), structured_sha256=sha(structured_raw),
                geometry_histogram=sorted(maxima.items()), slopes_by_order=dict(cycle_census),
                reference_sha256=sha((HERE/"reference.cpp").read_bytes()),
                source_sha256=sha(Path(__file__).read_bytes()), literal_grid_checks=inspected,
                structured_audit=structured_audit)
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("PASS",inspected,structured_audit)


if __name__=="__main__":
    main()
