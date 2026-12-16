"""Free both gaps, all seven continuation classes and the root on seven target tapes."""
from pathlib import Path
import json
import random
import hashlib
from collections import Counter
import numpy as np
from numba import njit
from binary_third_copy import possible
from binary_cross_passage import setup,screen,prepare,components,rows_for

HERE=Path(__file__).resolve().parent


@njit
def sweep(rows,cls,e1,w,e,opening,code):
    west=np.empty(87,np.int64);west[:50]=opening
    east=np.empty(62,np.int64);east[:25]=opening[:25]
    for j in range(10):east[25+j]=(code>>j)&1
    survivors=[]
    for extension in range(128):
        for j in range(7):west[50+j]=(extension>>j)&1
        east[35:]=west[30:57]
        west[64:]=west[34:57]
        for gap in range(128):
            for j in range(7):west[57+j]=(gap>>j)&1
            if possible(rows,cls,e1,w,e,west,east):survivors.append((extension,gap))
    return survivors


def main():
    source=HERE.parent/'data/corpus.json'
    files=[HERE/n for n in ('binary_cross_extension_sat.json','binary_cross_passage.json','binary_stutter_capacity.json')]
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    rs=json.loads(files[0].read_bytes())['results']
    tapes,layouts=[{r['seed']:r for r in json.loads(p.read_bytes())['records']} for p in files[1:]]
    target=[r for r in rs if r['mode']=='target' and r['fits'].get('7')]
    counts=Counter(r['seed'] for r in target)
    selected=target.copy()
    for r in rs:
        if r['mode']=='control' and r['fits'].get('7') and counts[r['seed']]>0:
            selected.append(r);counts[r['seed']]-=1
    for r in rs:
        if len(selected)==2*len(target):break
        if r["mode"]=="control" and r["fits"].get("7") and r not in selected:selected.append(r)
    assert len(selected)==2*len(target)
    out=[]
    for r in selected:
        seed=r['seed'];rng=random.Random(seed+1620);ts=tapes[seed]['tapes']
        for t in ts[1:]:assert t==[rng.randrange(2) for _ in range(50)]
        free=sorted(set(range(83))-set(full['E2'][:25]));rn=dict(zip(free,rng.sample(free,len(free))))
        e=full['E2'] if r['mode']=='target' else [rn.get(c,c) for c in full['E2']]
        rows=np.array(rows_for(seed));cls=np.array(layouts[seed]['classes'])
        w=full['W1'];e1=full['E1'];word=ts[r['index']]
        base,left,_=setup([e1[:50],w[:50],e[:25]],word,rows,cls)
        gap=np.array(e[25:35]);dom,inv=prepare(gap,rows,cls)
        parts,loops=components(w[30:57],e[35:62])
        codes=screen(base,left,dom,inv,parts,loops,gap)
        results={int(code):sweep(rows,cls,np.array(e1),np.array(w),np.array(e),np.array(word),code) for code in codes}
        assert r['fits']['7']['code'] in results
        out.append(dict(seed=seed,index=r['index'],mode=r['mode'],codes=results))
    print([(m,sum(len(r['codes']) for r in out if r['mode']==m),sum(len(v) for r in out if r['mode']==m for v in r['codes'].values())) for m in ('target','control')])
    paths=[source,*files,Path(__file__),HERE/'binary_third_copy.py',HERE/'binary_cross_passage.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()

