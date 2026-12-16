"""Replay refitted decks and compare the next W1/E2 inputs without a further refit."""
from pathlib import Path
import hashlib
import json
import random

from binary_cross_passage_audit import read
from crib_seed_unknown_classes import rows_for

HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parent/'data/corpus.json';search=HERE/'binary_cross_extension.json'
    tapes=HERE/'binary_cross_passage.json';layouts=HERE/'binary_stutter_capacity.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    out=[]
    for r,t,l in zip(*[json.loads(p.read_bytes())['records'] for p in (search,tapes,layouts)]):
        seed=r['seed'];assert seed==t['seed']==l['seed']
        rng=random.Random(seed+1620)
        for word in t['tapes'][1:]:assert word==[rng.randrange(2) for _ in range(50)]
        free=sorted(set(range(83))-set(full['E2'][:25]))
        rename=dict(zip(free,rng.sample(free,len(free))))
        rows=rows_for(seed);cls=l['classes']
        for mode,east in [('target',full['E2']),('control',[rename.get(c,c) for c in full['E2']])]:
            for tested in r[mode]:
                for n,result in tested['tests'].items():
                    f=result['fit']
                    if not f:continue
                    root=f['root'];assert sorted(root)==list(range(83))
                    h1=read(full['E1'][:50],root,rows,cls)[0]
                    hw=read(full['W1'],root,rows,cls)[0]
                    he=read(east,root,rows,cls)[0]
                    word=t['tapes'][tested['index']]
                    end=50+int(n)
                    assert hw[30:end]==he[35:end+5] and len(hw)>=end and len(he)>=end+5
                    assert [cls[h] for h in h1]==word and [cls[h] for h in hw[:end]]==word+f['bits']
                    assert sum(cls[h]<<j for j,h in enumerate(he[25:35]))==f['code']
                    extra=0
                    for a,b in zip(hw[end:57],he[end+5:62]):
                        if a!=b:break
                        extra+=1
                    out.append(dict(seed=seed,mode=mode,index=tested['index'],extension=int(n),extra=extra))
    print([(m,n,sum(k['mode']==m and k['extension']==n for k in out),max([k['extra'] for k in out if k['mode']==m and k['extension']==n] or [0])) for m in ('target','control') for n in (3,7)])
    files=[source,search,tapes,layouts,Path(__file__),HERE/'binary_cross_passage_audit.py',HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
