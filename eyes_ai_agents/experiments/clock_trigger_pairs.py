import hashlib
import json
from pathlib import Path
import random
from clock_one_break import spectrum
from clock_return_cover import eye_masks
from clock_trigger_guard import screen

HERE=Path(__file__).resolve().parent


def forbidden(data,which,marked,jump):
    edges={}
    for name,p in data.items():
        marks=marked if name==which else set()
        u=0
        reads=[]
        for i,c in enumerate(p[1:]):
            special=i in marks
            step=jump if special else 1
            for b,v,s0,earlier in reads:
                gap=u-v
                # pos(c)-pos(b) cannot imply either head admits the other
                # after its own move, nor can distinct input classes use one head.
                bad=[gap-s0,gap+step]
                if special!=earlier:bad.append(gap)
                edges.setdefault((b,c),set()).update(bad)
                edges.setdefault((c,b),set()).update(-z for z in bad)
            reads.append((c,u,step,special))
            u+=step
    return edges


def reduce_length(k,mask,edges):
    live={c for c in range(83) if mask>>c&1}
    choices={}
    for a in live:
        rows=[set() for _ in range(k)]
        for b in live-{a}:
            bad={t%k for t in edges.get((a,b),())}
            for h in range(1,k):
                if h not in bad:rows[h].add(b)
        choices[a]=rows[1:]
    while len(live)>=k:
        keep=set()
        for a in live:
            opts=[row&live for row in choices[a]]
            if any(not v for v in opts):continue
            owner={}
            def place(i,seen):
                for b in opts[i]:
                    if b in seen:continue
                    seen.add(b)
                    if b not in owner or place(owner[b],seen):
                        owner[b]=i
                        return True
                return False
            if all(place(i,set()) for i in sorted(range(k-1),key=lambda i:len(opts[i]))):
                keep.add(a)
        if keep==live:return sum(1<<c for c in live)
        live=keep
    return 0


def reduce(m,edges):
    done=set()
    while True:
        parts=spectrum(m)
        if not parts:return None
        new=set(parts)-done
        if not new:return parts
        for k in new:
            val=reduce_length(k,m[k],edges)
            if val:m[k]=val
            else:del m[k]
        done|=new


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'clock_trigger_guard.json'
    data=json.loads(source.read_bytes())['full']
    cases=json.loads(prev.read_bytes())['cases']
    fixed={n:eye_masks([p for k,p in data.items() if k!=n]) for n in ('E3','E5')}
    live=[]
    for n,i,j,_ in cases:
        marks={i-1}
        m=screen(data[n][1:],marks,j,fixed[n])
        result=reduce(m,forbidden(data,n,marks,j))
        if result:live.append([n,i,j,result])
    rng=random.Random(1854)
    root=rng.sample(range(83),83)
    sample={}
    marks={4,15,26,37}
    for n,p in data.items():
        phase=rng.randrange(83)
        row=[]
        for t in range(len(p)-1):
            h=0 if n=='E3' and t in marks else rng.choice([82,*range(3,80,3)])
            row.append(root[(h+phase)%83])
            phase+=2 if h==0 else 1
        sample[n]=[None,*row]
    edges=forbidden(sample,'E3',marks,2)
    assert all((root.index(b)-root.index(a))%83 not in {t%83 for t in v} for (a,b),v in edges.items())
    assert reduce_length(83,(1<<83)-1,edges)==(1<<83)-1
    return dict(cases=live,plant_key_sha256=hashlib.sha256(bytes(root)).hexdigest(),seed=1854,
                coords=json.loads(source.read_bytes())['coordinates'],
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prev,Path(__file__),HERE/'clock_trigger_guard.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
