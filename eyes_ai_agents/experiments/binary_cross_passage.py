"""Binary class words through the opening and H5 with a shared arbitrary initial deck."""
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from binary_stutter_capacity import decode, rows_for
from seeded_passage_entry import components
from seeded_passage_pack import pack

HERE=Path(__file__).resolve().parent


def setup(traces,word,rows,cls):
    chart=np.arange(83)
    dom=np.ones((83,83),dtype=bool)
    for t,b in enumerate(word):
        if t==25:start=chart.copy()
        if t==30:left=chart.copy()
        for trace in traces:
            if t<len(trace):dom[trace[t]] &= cls[chart]==b
        chart=rows[b,chart]
    inv=np.argsort(start)
    return dom[:,inv],left[inv],start


@njit
def prepare(gap,rows,cls):
    domains=np.ones((1024,83,83),np.bool_)
    inverse=np.empty((1024,83),np.int64)
    for code in range(1024):
        state=np.arange(83)
        for t,c in enumerate(gap):
            b=(code>>t)&1
            for x in range(83):
                domains[code,c,x]&=cls[state[x]]==b
                state[x]=rows[b,state[x]]
        for x,v in enumerate(state):inverse[code,v]=x
    return domains,inverse


@njit
def screen(base,left,domains,inverse,parts,loops,gap):
    survivors=[]
    for code in range(1024):
        ok=True
        for c in gap:
            if not np.any(base[c]&domains[code,c]):
                ok=False
                break
        if not ok:continue
        mapping=inverse[code,left]
        for j,path in enumerate(parts):
            ok=False
            for x in range(83):
                y=x;valid=True
                for off,c in enumerate(path):
                    if c<0:break
                    if not base[c,y] or not domains[code,c,y] or (off>0 and y==x):
                        valid=False
                        break
                    y=mapping[y]
                if valid and (not loops[j] or y==x):
                    ok=True
                    break
            if not ok:break
        if ok:survivors.append(code)
    return survivors


def recover(base,left,domains,inverse,parts,loops,code,start):
    mapping=inverse[code,left]
    dom=base&domains[code]
    paths=[[int(c) for c in path if c>=0] for path in parts]
    touched={c for path in paths for c in path}
    paths.extend([c] for c in range(83) if c not in touched)
    closed=list(loops)+[False]*(83-len(touched))
    groups=[]
    for path,loop in zip(paths,closed):
        options=[]
        for x in np.flatnonzero(dom[path[0]]):
            y=int(x);place={}
            for c in path:
                if y in place.values() or not dom[c,y]:break
                place[c]=y;y=int(mapping[y])
            else:
                if not loop or y==x:options.append((sum(1<<v for v in place.values()),place))
        if not options:return None
        groups.append(options)
    assignment=pack(groups,10000)
    if assignment is not None:
        inv=np.argsort(start)
        return sorted(range(83),key=lambda c:inv[assignment[c]])


def run(rows,cls,traces,e2,tapes):
    gap=np.array(e2[25:35])
    domains,inverse=prepare(gap,rows,cls)
    parts,loops=components(traces[1][30:50],e2[35:55])
    results=[]
    for word in tapes:
        base,left,start=setup([*traces,e2[:25]],word,rows,cls)
        survivors=screen(base,left,domains,inverse,parts,loops,gap)
        fit=None;caps=0
        for code in survivors:
            try:root=recover(base,left,domains,inverse,parts,loops,code,start)
            except TimeoutError:
                caps+=1
                continue
            if root is None:continue
            outputs=[decode(s,root,rows,cls) for s in [*traces,e2[:55]]]
            assert all(len(h)==len(s) for h,s in zip(outputs,[*traces,e2[:55]]))
            assert all([int(cls[h]) for h in hs]==word for hs in outputs[:2])
            assert outputs[1][30:50]==outputs[2][35:55]
            fit=dict(code=int(code),root=root)
            break
        results.append(dict(passed=len(survivors),caps=caps,fit=fit))
    return results


def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'binary_stutter_capacity.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    traces=[full[n][:50] for n in ('E1','W1')]
    e2=full['E2']
    records=[]
    for r in json.loads(prior.read_bytes())['records']:
        seed=r['seed'];rng=random.Random(seed+1620)
        rows=np.array(rows_for(seed));cls=np.array(r['classes'])
        first=r['results']['target']['first']
        tapes=[first['tape']]+[[rng.randrange(2) for _ in range(50)] for _ in range(64)]
        # Keep E2 raw0:25 fixed as labels, rename all other labels consistently.
        free=sorted(set(range(83))-set(e2[:25]))
        rename=dict(zip(free,rng.sample(free,len(free))))
        control=[rename.get(c,c) for c in e2]
        # Use the known complete root for the training tape to plant a physical
        # E2 trace with exactly repeated W1 heads and the prescribed entry tape.
        hs=decode(traces[1],first['root'],rows,cls)
        pt=hs[:25]+rng.choices(np.flatnonzero(cls>=0).tolist(),k=10)+hs[30:50]
        deck=np.array(first['root']);plant=[]
        for h in pt:
            plant.append(int(deck[h]))
            deck=deck[np.argsort(rows[cls[h]])]
        planted=run(rows,cls,traces,plant,tapes[:1])[0]
        assert planted['fit'] is not None
        record=dict(seed=seed,tapes=tapes,plant=planted,plant_key_hash=hashlib.sha256(json.dumps([first['root'],pt,cls.tolist()]).encode()).hexdigest())
        for name,panel in [('target',e2),('control',control)]:
            record[name]=run(rows,cls,traces,panel,tapes)
        records.append(record)
    for name in ('target','control'):
        entries=[x for r in records for x in r[name]]
        print(name,sum(x['passed'] for x in entries),sum(x['fit'] is not None for x in entries),sum(x['caps'] for x in entries))
    files=[source,prior,Path(__file__),HERE/'binary_stutter_capacity.py',HERE/'seeded_passage_pack.py',HERE/'seeded_passage_entry.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,raw='E1/W1[0:50); E2[0:55); tied W1[30:50) and E2[35:55)',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
