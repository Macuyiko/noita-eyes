import hashlib
import json
import random
import subprocess
import tempfile
import time
from pathlib import Path

D=Path(__file__).resolve().parent
ROOT=D.parents[1]
N=83
G=list(range(82,-1,-2))+list(range(1,82,2))
A=[(k+37)%N for k in range(N)]
IMAGE='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'


def sha(raw):return hashlib.sha256(raw).hexdigest()


def move(d,g):return [d[k] for k in g]


def encrypt(d,heads):
    out=[]
    for h in heads:
        out.append(d[h]);d=move(d,A if h else G)
    return out


def plant(seed,mode):
    rng=random.Random(seed);heads=[0 if rng.random()<.13 else rng.randrange(1,37) for _ in range(66)]
    j=0 if mode else rng.randrange(1,37);decks=[rng.sample(range(83),83) for _ in range(3)]
    e=encrypt(decks[0],heads);w=encrypt(decks[1],heads[:33]+[j]+heads[33:]);e4=encrypt(decks[2],heads[14:33]);return (e,w[:34],e4),w[34:],sha(bytes(sum(decks,[])+heads+[j]))


def fill(places):
    assert len(set(places.values()))==len(places)
    spare=iter(sorted(set(range(N))-set(places.values())))
    return [places[k] if k in places else next(spare) for k in range(N)]


def audit(data,log):
    e,w,e4=data;assert (len(e),len(w),len(e4))==(66,34,19)
    ma=dict(zip(e[:33],w));assert all(ma[x]==y for x,y in zip(e[:33],w)) and len(set(ma.values()))==len(ma)
    ia=[A.index(k) for k in range(N)];ig=[G.index(k) for k in range(N)]
    queries=sorted(set(e[33:]));support=[{c:set() for c in queries} for _ in range(2)]
    checked=0
    for line in log.splitlines():
        v=line.split();kind=v.pop(0)
        if kind=='D':
            _,flags,*tail=v;d=list(map(int,tail));assert sorted(d)==list(range(N)) and len(flags)==66
            start=d
            for z in reversed(flags[:33]):start=move(start,ig if z=='1' else ia)
            q=start;heads=[]
            for t,c in enumerate(e):
                if t==33:assert q==d
                h=q.index(c);assert h<37 and (h==0)==(flags[t]=='1');heads.append(h);q=move(q,G if h==0 else A)
            frame=start
            for h in heads[:14]:frame=move(frame,G if h==0 else A)
            # A label renaming of the E5 deck at the E4 start supplies an E4 deck.
            rename=fill(dict(zip(e[14:33],e4)));assert encrypt([rename[k] for k in frame],heads[14:33])==e4
        elif kind=='Q':
            j,c,*answers=map(int,v);U=A if j else G;place={d.index(x):y for x,y in ma.items()};assert place.setdefault(j,w[-1])==w[-1]
            for ans in answers:
                pins=place.copy();assert pins.setdefault(U[d.index(c)],ans)==ans;ws=fill(pins)
                for z in reversed(flags[:33]):ws=move(ws,ig if z=='1' else ia)
                output=encrypt(ws,heads[:33]+[j]+heads[33:]);assert output[:34]==w and all(y==ans for x,y in zip(e[33:],output[34:]) if x==c)
                assert ans not in support[int(j==0)][c];support[int(j==0)][c].add(ans);checked+=1
        elif kind=='END':draws,matched,keys=map(int,v)
        else: raise ValueError(kind)
    preds={}
    for c in queries:
        # Pure cycle/derangement, and a no-double conditional first post-read.
        upper=set(range(N))-{ma.get(c,-1)}-({w[-1]} if c==e[33] else set());lower=support[0][c]|support[1][c];assert lower<=upper
        preds[c]=dict(seen=c in ma,upper=sorted(upper),lower=sorted(lower),normal=sorted(support[0][c]),trigger=sorted(support[1][c]))
    return dict(draws=draws,matching_schedules=matched,saved_charts=keys,replayed=checked,predictions=preds)


def main():
    raw=(ROOT/'data/corpus.json').read_bytes();full=json.loads(raw)['full'];assert sum(map(len,full.values()))==1036
    inp=(full['E5'][33:99],full['W4'][34:68],full['E4'][46:65]);rho=random.Random(118867).sample(range(N),N)
    inputs={};targets={};keys={}
    for i in range(2):inputs[f'plant{i}'],targets[f'plant{i}'],keys[f'plant{i}']=plant(118865+i,i)
    inputs['Eyes']=inp;inputs['rename']=tuple([[rho[c] for c in row] for row in inp]);out={}
    files=[D/'scan.cpp',D/'run.py',D/'PLAN.md'];res=dict(coordinates='zero-based raw header-inclusive [start:end)',hashes={p.name:sha(p.read_bytes()) for p in files},corpus_sha=sha(raw),plant_keys=keys,cases=out)
    with tempfile.TemporaryDirectory(dir=Path.home()/'AppData/Local/Temp/opencode') as temp:
        d=Path(temp);(d/'s.cpp').write_bytes((D/'scan.cpp').read_bytes())
        def call(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={d},target=/w','-w','/w','--entrypoint',exe,IMAGE,*args],check=True,timeout=300)
        call('g++','-std=c++17','-O3','s.cpp','-o','scan')
        for name,rows in inputs.items():
            (d/'input').write_text('\n'.join(' '.join(map(str,r)) for r in rows));t=time.monotonic();call('/w/scan','input','log');blob=(d/'log').read_bytes();(D/f'{name}.witness').write_bytes(blob);rec=audit(rows,blob.decode());rec.update(input_sha=sha((d/'input').read_bytes()),witness_sha=sha(blob),seconds_including_audit=round(time.monotonic()-t,2));out[name]=rec
            print(name,rec['draws'],rec['matching_schedules'],rec['replayed'],sum(len(z['lower']) for z in rec['predictions'].values()),sum(len(z['upper']) for z in rec['predictions'].values()),flush=True)
    frozen=D/'forecasts.json';frozen.write_text(json.dumps(res,separators=(',',':')));res=json.loads(frozen.read_bytes());digest=sha(frozen.read_bytes());targets['Eyes']=full['W4'][68:101];targets['rename']=[rho[c] for c in targets['Eyes']];scores={}
    for name,truth in targets.items():
        ys=inputs[name][0][33:];actual=dict(zip(ys,truth));assert all(actual[c]==y for c,y in zip(ys,truth));pred=res['cases'][name]['predictions'];cells=[]
        for c,y in actual.items():
            q=pred[str(c)];cells.append(dict(e5=c,w4=y,seen=q['seen'],lower=len(q['lower']),upper=len(q['upper']),witness=y in q['lower'],allowed=y in q['upper']))
        scores[name]=cells
    (D/'score.json').write_text(json.dumps(dict(forecasts_sha256=digest,cases=scores),indent=1))


if __name__=='__main__':main()
