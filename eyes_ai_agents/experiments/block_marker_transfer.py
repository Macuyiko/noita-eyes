"""Block markers emitted every m body cells must trace one common bijection."""
from hashlib import sha256
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent


def options(row,m):
    result=[]
    for offset in range(m):
        seq=row[1+offset::m]
        out=dict(zip(seq,seq[1:]))
        back=dict(zip(seq[1:],seq))
        if all(out[a]==b and back[b]==a for a,b in zip(seq,seq[1:])):
            result.append((offset,out,back,seq))
    return result


def search(data,m,limit=250000):
    dom=[options(row,m) for row in data]
    visits=0
    capped=False
    def walk(left,fw,bw,chosen):
        nonlocal visits,capped
        if not left:return chosen
        if visits>=limit:
            capped=True
            return
        visits+=1
        smallest=None
        for p in left:
            viable=[o for o in dom[p] if all(fw.get(a,b)==b and bw.get(b,a)==a for a,b in o[1].items())]
            if not viable:return
            if smallest is None or len(viable)<len(smallest[1]):smallest=p,viable
        p,viable=smallest
        for off,forward,back,_ in viable:
            sol=walk(left-{p},fw|forward,bw|back,chosen|{p:off})
            if sol is not None:return sol
            if capped:return
    sol=walk(set(range(len(data))),{},{},{})
    return dict(status='pass' if sol is not None else 'cap' if capped else 'NO',
                offsets=sol,nodes=visits,options=[len(v) for v in dom])


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    data=list(obj['full'].values())
    rng=random.Random(1855)
    positive=[]
    for m in (3,7,13):
        deck=rng.sample(range(83),83)
        rows=[]
        true=[]
        for row in data:
            phase=rng.randrange(83)
            off=rng.randrange(m)
            true.append(off)
            ct=[]
            for t in range(len(row)-1):
                trigger=t%m==off
                # True trigger at head zero; others even, excluding its two-step predecessor.
                h=0 if trigger else rng.randrange(1,40)*2
                ct.append(deck[(h+phase)%83])
                phase+=2 if trigger else 1
            rows.append([row[0],*ct])
        trial=search(rows,m)
        assert trial['status']=='pass'
        assert all(any(o[0]==off for o in options(row,m)) for row,off in zip(rows,true))
        positive.append(dict(m=m,matched=sum(trial['offsets'][p]==v for p,v in enumerate(true)),
                             key_sha256=sha256(bytes(deck)).hexdigest()))
    ctrl=[]
    for row in data:
        perm=rng.sample(range(83),83)
        ctrl.append([perm[v] for v in row])
    return dict(target={m:search(data,m) for m in range(2,17)},
                control={m:search(ctrl,m) for m in range(2,17)},plant=positive,
                coords=obj['coordinates'],seed=1855,control_sha256=sha256(bytes(v for p in ctrl for v in p)).hexdigest(),
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
