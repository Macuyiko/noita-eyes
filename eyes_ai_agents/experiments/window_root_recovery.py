import ctypes as ct
import hashlib
import json
from pathlib import Path
import tempfile
import random
import time
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
dll=ct.CDLL(str(Path(tempfile.gettempdir())/"eyes_recovery1458.dll"))
heads=[*range(25),*range(50,58)]
def process(deck,geom,small,line,decode):
    deck=deck.copy()
    result=[]
    for item in line:
        s=deck.index(item) if decode else item
        if s not in heads:break
        result.append(s if decode else deck[s])
        if (s>=50)==small:
            for a,b in (geom[:2],geom[2:]):deck[a],deck[b]=deck[b],deck[a]
        deck=deck[-25:]+deck[:-25]
    return result
def trial(seed,small):
    rng=random.Random(seed)
    root=rng.sample(range(83),83)
    while True:
        geom=rng.sample(range(83),4)
        swap=dict(zip(geom,[geom[1],geom[0],geom[3],geom[2]]))
        trigger=[s for s in heads if (s>=50)==small]
        if set(geom)&set(trigger) and all((swap.get(s,s)+25)%83 not in heads for s in trigger):break
    plain={n:rng.choices(heads,k=len(v)) for n,v in rows.items()}
    for n in ("W1","E2"):
        for l,r in [(1,25),(29,33),(37,50)]:plain[n][l:r]=plain["E1"][l:r]
    for n,off in [("W4",2),("E5",1)]:
        plain[n][57+off:96+off]=plain["E4"][57:96]
        p=67+off
        plain[n][p]=rng.choice([h for h in heads if h!=plain[n][p]])
    encoded={n:process(root,geom,small,v,False) for n,v in plain.items()}
    train=[v if n!="E5" else [] for n,v in encoded.items()]
    dll.init((ct.c_int*1440)(*(x for row in train for x in row+[-1]*(160-len(row)))))
    out=(ct.c_int*83)();stats=(ct.c_int*2)()
    begin=time.monotonic()
    status=dll.recover((ct.c_int*9)(*map(len,train)),*[s*pow(25,-1,83)%83 for s in geom],small,60,out,stats)
    report=dict(seed=seed,small=small,status=status,nodes=stats[0],sweeps=stats[1],seconds=time.monotonic()-begin,
                key_hash=hashlib.sha256(bytes(root+geom+[small])).hexdigest(),
                training_hash=hashlib.sha256(bytes(x for r in train for x in r)).hexdigest())
    if status==1:
        recovered=[-1]*83
        for x,s in enumerate(out):recovered[s*25%83]=x
        assert sorted(recovered)==list(range(83))
        for row in train:
            decoded=process(recovered,geom,small,row,True)
            assert process(recovered,geom,small,decoded,False)==row
        hold=process(recovered,geom,small,encoded["E5"],True)
        report.update(root_correct=sum(a==b for a,b in zip(root,recovered)),hold_length=len(plain["E5"]),
                      decoded=len(hold),slots_correct=sum(a==b for a,b in zip(hold,plain["E5"])),
                      exact=hold==plain["E5"],recovered_sha256=hashlib.sha256(bytes(recovered)).hexdigest())
    print(report,flush=True)
    return report
if __name__=="__main__":
    results=[trial(145800+i,i%2) for i in range(4)]
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),*[
        here/n for n in ("window_root_recovery.c","fixed_window_classes.c","free_trigger_pair_sample.c","free_trigger_guard.c","free_trigger_scan.c")])}
    (here/"window_root_recovery.json").write_text(json.dumps(dict(results=results,hashes=hashes,coordinates="raw0 shared root; E5 withheld"),indent=2))
