import ast,itertools,json,random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from seeded_cover_bigrams_joint import model,SRC,HERE
from pair_seed_calendar import rng,shuffled


def compile_cuts(panels,root,rows,depth):
    inv=[root.index(i) for i in range(len(root))]
    cuts=set()
    # Enumerate only class histories consistent with a fixed class per slot.
    # Combine panels sharing the same ciphertext prefix into one state.
    def branch(active,t,pos,path):
        groups={}
        for panel in active:groups.setdefault(panel[t],[]).append(panel)
        for label,group in groups.items():
            h=pos[label]
            if h not in path:cuts.add((tuple(sorted(path.items())),h))
            if t+1==depth:continue
            for c in ([path[h]] if h in path else range(3)):
                branch(group,t+1,[rows[c][i] for i in pos],{**path,h:c})
    branch(panels,0,inv,{})
    return cuts


def screen(rows,root,panels,k,budget,depth,cap):
    cuts=compile_cuts(panels,root,rows,depth)
    status,tab=model(rows,k,budget,cuts,cap)
    out=dict(status=status,cuts=len(cuts))
    if tab:
        lengths=[]
        for panel in panels:
            pos=[root.index(i) for i in range(len(root))];i=0
            for c in panel:
                h=pos[c]
                if h not in tab:break
                pos=[rows[tab[h]][v] for v in pos];i+=1
            lengths.append(i)
        assert min(lengths)>=depth
        out.update(table=tab,lengths=lengths)
    return out


def job(key):
    seed,mode,skip=ast.literal_eval(key);stream=rng(seed)
    rows=[shuffled(83,stream) for _ in range(3)]
    root=list(range(83)) if mode=='identity' else shuffled(83,stream)
    p=json.loads(SRC.read_bytes())['full']
    return key,screen(rows,root,[r[skip:] for r in p.values()],60,2,6,25)


if __name__=='__main__':
    source=HERE/'seeded_cover_missing_bigrams.json'
    pilot=HERE/'seeded_cover_bigrams_joint.json'
    prior=json.loads(pilot.read_bytes())['results'];saved=json.loads(source.read_bytes())['results']
    seed,info=next((int(s),r['any2']) for s,r in saved.items() if 'any2' in r)
    stream=rng(seed);rows=[shuffled(83,stream) for _ in range(3)];root=shuffled(83,stream)
    t={int(h):c for h,c in info['classes'].items()};pr=random.Random(20402)
    plant=[]
    for shape in json.loads(SRC.read_bytes())['full'].values():
        deck=root.copy();out=[]
        for _ in shape:
            h=pr.choice(list(t));out.append(deck[h]);prev=deck.copy()
            for i,j in enumerate(rows[t[h]]):deck[j]=prev[i]
        plant.append(out)
    control=screen(rows,root,plant,60,2,6,45)
    print('plant',control['status'],flush=True)
    # The generating table must independently obey all compiled implications.
    assert all(not all(t.get(h)==c for h,c in path) or last in t for path,last in compile_cuts(plant,root,rows,6))
    with ProcessPoolExecutor(max_workers=12) as pool:
        out=dict(pool.map(job,[k for k,r in prior.items() if r['status']=='unknown']))
    print(Counter(r['status'] for r in out.values()),flush=True)
    rep=dict(results=out,control=control,plant_seed=seed,control_rng=20402,scope='Six-cell common-reset prefix necessary test on 36 N2040 pilot timeouts. YES = verified prefix, not full fit. 25s/case.',hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (source,pilot,SRC,HERE/'seeded_cover_bigrams_joint.py',Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(rep,indent=1))
