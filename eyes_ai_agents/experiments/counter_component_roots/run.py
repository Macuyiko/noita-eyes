"""Try full physical keys in the surviving opposite-offset settings."""

from hashlib import sha256
import json
from pathlib import Path
import random
import subprocess
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.counter_rotating_swaps.run import CORPUS, IMAGE, P, sha
from experiments.stripped_bwt_marker.run import collations


PRIOR=HERE.parent/"counter_rotation_components/result.json"


def atlas():
    return list(dict.fromkeys(tuple((x-q[0])%P for x in q) for q in collations()))


def deck(q,cut):
    root=[0]*P
    for x,position in enumerate(q):
        root[(position+cut)%P]=x
    return root


def transform(state,h,t,key,start):
    d,s,width=key
    phase=(t+start)%2
    other=(h+(d if phase==0 else -d))%P
    state[h],state[other]=state[other],state[h]
    shift=(s if phase==0 else -s)%P
    return state[-shift:]+state[:-shift] if shift else state


def physical(rows,root,key,phase):
    state=root[:]
    stream=[]
    for t,eye in enumerate(rows):
        head=state.index(eye)
        if head>=key[2]:
            return None
        stream.append(head)
        state=transform(state,head,t,key,phase)
    return stream


def plant(shape,charts,root,cut,key,seed,offset):
    rng=random.Random(seed)
    initial=deck(charts[root],cut)
    phases=[p%2 if offset else 0 for p in range(9)]
    rows,inputs=[],[]
    for n,phase in zip(shape,phases):
        word=[rng.randrange(key[2]) for _ in range(n-offset)]
        tape=initial[:]
        line=[]
        for t,h in enumerate(word):
            line.append(tape[h])
            tape=transform(tape,h,t,key,phase)
        if offset:
            line.insert(0,rng.choice([v for v in range(P) if v!=line[0]]))
        assert all(a!=b for a,b in zip(line,line[1:]))
        rows.append(line)
        inputs.append(word)
    return dict(seed=seed,key=key,chart=root,cut=cut,offset=offset,phases=phases,rows=rows,inputs=inputs)


def tool(entry):
    return ["docker","run","--rm","-i","--cpus=8","-e","OMP_NUM_THREADS=8",
            "--mount",f"type=bind,source={HERE},target=/out","-w","/out","--entrypoint",entry,IMAGE]


def scan(charts,rows,keys):
    lines=[str(len(charts)),*(" ".join(map(str,q)) for q in charts),str(len(rows))]
    lines.extend(" ".join(map(str,[len(row),*row])) for row in rows)
    lines.extend(" ".join(map(str,q)) for q in keys)
    output=subprocess.run(tool("/out/replay"),input="\n".join(lines)+"\n",capture_output=True,
                          text=True,check=True,timeout=360)
    hits=[]
    for line in output.stdout.splitlines():
        count,*fits=map(int,line.split())
        hits.append(dict(opening=count,full=list(zip(fits[::2],fits[1::2],strict=True))))
    assert len(hits)==len(keys)
    return hits


def main():
    source=json.loads(PRIOR.read_bytes())
    assert source["corpus_sha256"]==sha(CORPUS)
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    charts=atlas()
    controls=[plant(list(map(len,rows)),charts,18,7,[26,11,37],112211,0),
              plant(list(map(len,rows)),charts,557,28,[41,2,40],112212,1)]
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","replay.cpp","-o","replay"],
                   check=True,timeout=90)
    for p in controls:
        retained=[row[p["offset"]:] for row in p["rows"]]
        fit,=scan(charts,retained[:7],[p["key"]])
        print("plant",p["seed"],fit,flush=True)
        assert fit["full"] and any(i==p["chart"]*P+p["cut"] for i,_ in fit["full"])
        planted=deck(charts[p["chart"]],p["cut"])
        width=p["key"][2]
        reflected=[planted[(width-1-i)%P] for i in range(P)]
        for ident,mask in fit["full"]:
            q,cut=divmod(ident,P)
            initial=deck(charts[q],cut)
            assert initial in (planted,reflected)
            flip=int(initial==reflected)
            assert all((mask>>(2*i))&(1<<(phase^flip)) for i,phase in enumerate(p["phases"][:7]))
            out=[]
            for row,phase in zip(retained[-2:],p["phases"][-2:]):
                predicted=phase^flip
                decoded=[physical(row,initial,p["key"],f) for f in (0,1)]
                assert decoded[predicted] is not None and decoded[1-predicted] is None
                out.append(decoded[predicted] if not flip else [width-1-h for h in decoded[predicted]])
            assert out==p["inputs"][-2:]
        p["fit"]=fit
    tested={}
    for cut in (0,1):
        section=source["results"][str(cut)]
        keys=[k[:3] for k,h in zip(section["keys"],section["hits"]) if h[4] or h[5]>=0]
        results=scan(charts,[row[cut:] for row in rows],keys)
        names=[i for i,r in enumerate(results) if r["full"]]
        tested[cut]=dict(keys=keys,results=results,candidates=len(keys)*len(charts)*P,
                        nonempty=names,opening=sum(r["opening"] for r in results))
        print("eyes",cut,len(keys),tested[cut]["candidates"],tested[cut]["opening"],len(names),flush=True)
    report=dict(corpus_sha256=sha(CORPUS),prior_sha256=sha(PRIOR),source_sha256=sha(Path(__file__)),
                charts_sha256=sha256(json.dumps(charts).encode()).hexdigest(), chart_count=len(charts),
                native_sha256=sha(HERE/"replay.cpp"),binary_sha256=sha(HERE/"replay"),controls=controls,
                results=tested,prior_exposure=True,coordinates="zero-based header-inclusive")
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
