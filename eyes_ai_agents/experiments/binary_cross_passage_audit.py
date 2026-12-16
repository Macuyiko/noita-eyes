"""Independent deck replay and prospective-in-form extension of stored keys, no refitting."""
import ast
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent


def read(trace,root,rows,classes):
    deck=root.copy()
    heads=[]
    for c in trace:
        h=deck.index(c)
        b=classes[h]
        if b<0:break
        heads.append(h)
        nxt=deck.copy()
        for i,j in enumerate(rows[b]):nxt[j]=deck[i]
        deck=nxt
    return heads,deck


def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'binary_stutter_capacity.json'
    search=HERE/'binary_cross_passage.json'
    raw=json.loads(source.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    layouts={r['seed']:r for r in json.loads(prior.read_bytes())['records']}
    import sys
    from crib_seed_unknown_classes import rows_for
    keys=[]
    for r in json.loads(search.read_bytes())['records']:
        seed=r['seed'];rng=random.Random(seed+1620)
        rows=rows_for(seed);cls=layouts[seed]['classes']
        for tape in r['tapes'][1:]:assert tape==[rng.randrange(2) for _ in range(50)]
        free=sorted(set(range(83))-set(raw['E2'][:25]))
        rename=dict(zip(free,rng.sample(free,len(free))))
        for mode,stream in [('target',raw['E2']),('control',[rename.get(c,c) for c in raw['E2']])]:
            for i,result in enumerate(r[mode]):
                f=result['fit']
                if f is None:continue
                root=f['root'];assert sorted(root)==list(range(83))
                h1,_=read(raw['E1'][:50],root,rows,cls)
                hw,dw=read(raw['W1'][:50],root,rows,cls)
                he,de=read(stream[:55],root,rows,cls)
                assert [cls[h] for h in h1]==[cls[h] for h in hw]==r['tapes'][i]
                assert len(he)==55 and he[35:]==hw[30:] and he[1:25]==hw[1:25]
                assert sum(cls[h]<<j for j,h in enumerate(he[25:35]))==f['code']
                chart=dict(zip(dw,de))
                predicted=[chart[c] for c in raw['W1'][50:57]]
                matches=[a==b for a,b in zip(predicted,stream[55:62])]
                next_heads,_=read(raw['W1'][50:57],dw,rows,cls)
                next_e,_=read(stream[55:62],de,rows,cls)
                length=0
                for a,b in zip(next_heads,next_e):
                    if a!=b:break
                    length+=1
                keys.append(dict(seed=seed,index=i,mode=mode,predicted=predicted,matches=matches,continued=length))
    for mode in ('target','control'):
        group=[k for k in keys if k['mode']==mode]
        print(mode,len(group),len({k['seed'] for k in group}),[sum(k['matches'][j] for k in group) for j in range(7)],max(k['continued'] for k in group),sum(k['continued']>0 for k in group))
    files=[source,prior,search,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(keys=keys,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
