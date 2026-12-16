"""All covers, shared rules; relaxed single-panel check on every cyclic cut."""
import hashlib
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from seeded_cover_decode import ROOT, SOURCE, assignments, next_cover, table


def positions(decks):
    n=len(decks[0])
    return ((np.argsort(decks,axis=1)[:,None,:]-np.arange(n)[None,:,None])%n).reshape(-1,n).astype(np.uint8)


def prefix(row,starts,rules,cls):
    pos=starts
    for t,c in enumerate(row):
        move=cls[pos[:,c]]
        live=move>=0
        if not live.any():
            return t
        pos=rules[move[live,None],pos[live]]
    return len(row)


def run(seed):
    data=json.loads((ROOT/'data/corpus.json').read_text())['full']
    perms=table(seed,83,12)
    starts=positions([list(range(83)),*perms[3:]])
    rows=perms[:3]
    rules=np.array(rows,dtype=np.uint8)
    excluded=[]
    best=[-1,-1]
    tables=0
    status='layout cap'
    for _ in range(128):
        status,s=next_cover(rows,60,set(),excluded)
        if status!='cover':
            break
        excluded.append(s)
        for choice in assignments(rows,set(s)):
            tables+=1
            cls=np.array(choice,dtype=np.int8)
            for reset in (0,1):
                best[reset]=max(best[reset],prefix(data['E1'][reset:],starts,rules,cls))
    return seed,dict(status=status,covers=excluded,tables=tables,best=best)


if __name__=='__main__':
    source=json.loads(SOURCE.read_text())['results']
    for seed,r in itertools.islice(((int(s),v) for s,v in source.items() if v['status']=='yes'),3):
        perms=table(seed,83,12)
        cls=np.array(next(assignments(perms[:3],set(r['reserve']))),dtype=np.int8)
        deck=np.roll(perms[-1],17).tolist()
        row=[]
        hs=[i for i,b in enumerate(cls) if b>=0]
        for t in range(99):
            h=hs[(17*t+5)%60]
            row.append(deck[h])
            new=deck.copy()
            for a,b in enumerate(perms[cls[h]]):
                new[b]=deck[a]
            deck=new
        assert prefix(row,positions(perms[3:]),np.array(perms[:3],dtype=np.uint8),cls)==99
    seeds=[int(s) for s,v in source.items() if v['status']=='yes']
    with ProcessPoolExecutor(max_workers=8) as pool:
        result=dict(pool.map(run,seeds))
    print([(x['status'],len(x['covers']),x['tables'],x['best']) for x in result.values()])
    files=[ROOT/'data/corpus.json',SOURCE,SOURCE.with_suffix('.py'),Path(__file__).with_name('seeded_cover_decode.py'),Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,
        coordinates='full E1 raw0 or raw1 through end; deliberately tested as necessary for entire corpus',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
