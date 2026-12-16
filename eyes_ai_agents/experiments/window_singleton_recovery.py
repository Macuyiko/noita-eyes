import ctypes as ct
import hashlib
import json
import multiprocessing as mp
import random
import sys
import tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=list(json.loads(src.read_bytes())["full"].values())
dll=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_single1460.dll"))
heads=[*range(25),*range(50,58)]
inv=pow(25,-1,83)
def load(panels):
    assert len(panels)==9 and max(map(len,panels))<=160
    dll.init((ct.c_int*1440)(*(x for row in panels for x in row+[-1]*(160-len(row)))))
    return (ct.c_int*9)(*map(len,panels))
def code(deck,g,q,items,decrypt):
    deck=deck.copy();result=[]
    for item in items:
        s=deck.index(item) if decrypt else item
        if s not in heads:break
        result.append(s if decrypt else deck[s])
        if s==q:
            for a,b in (g[:2],g[2:]):deck[a],deck[b]=deck[b],deck[a]
        deck=deck[-25:]+deck[:-25]
    return result
def controls():
    rng=random.Random(1460);records=[]
    for kind in range(3):
        q=rng.choice(heads)
        while True:
            g=rng.sample(range(83),4)
            if kind:
                if q in g:continue
                g[0]=q
                if (((g[1]+25)%83 in heads)!=(kind==2)):continue
            elif q in g:continue
            break
        root=rng.sample(range(83),83)
        plain=[rng.choices(heads,k=len(r)) for r in rows]
        for j,r in enumerate(plain):
            r[1:20]=plain[0][1:20]
            r[26:40]=plain[0][26:40]
            if kind==2:r[40:42]=[q,(g[1]+25)%83]
        encoded=[code(root,g,q,r,False) for r in plain]
        lenses=load(encoded[:-1]+[[]]);out=(ct.c_int*83)()
        status=dll.recover_single(lenses,*[s*inv%83 for s in g],q*inv%83,out)
        assert status==1
        deck=[-1]*83
        for x,s in enumerate(out):deck[s*25%83]=x
        assert sorted(deck)==list(range(83))
        assert all(code(deck,g,q,code(deck,g,q,r,True),False)==r for r in encoded[:-1])
        reserve=code(deck,g,q,encoded[-1],True)
        records.append(dict(kind=kind,correct=sum(a==b for a,b in zip(reserve,plain[-1])),length=len(reserve),
                            key_hash=hashlib.sha256(bytes(root+g+[q])).hexdigest()))
    return records
def scan(arg):
    a,mask=arg
    counts=(ct.c_int64*4)();saved=(ct.c_int*(2048*6))()
    dll.batch(a,mask,load(rows),counts,saved,2048)
    size=counts[2]+counts[3];assert size<=2048
    return list(counts),[list(saved[i*6:i*6+6]) for i in range(size)]
if __name__=="__main__":
    mask=int(sys.argv[1]);tests=controls()
    print("controls",tests,flush=True)
    with mp.Pool(16) as pool:
        result=pool.map(scan,[(a,mask) for a in range(80)],chunksize=1)
    counts=list(map(sum,zip(*(r[0] for r in result))))
    remaining=[g for _,gs in result for g in gs]
    print(counts,flush=True)
    files=[src,Path(__file__),*(here/n for n in ("window_singleton_recovery.c","window_root_recovery.c","fixed_window_classes.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c"))]
    (here/f"window_singleton_{mask}.json").write_text(json.dumps(dict(mask=mask,counts=counts,keys=remaining,controls=tests,coords="raw0 shared reset full nine; saved geometries in normalized cut-one frame",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
