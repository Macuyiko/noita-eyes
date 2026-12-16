"""Refit every E2 gap and root while extending the H5 reads of saved opening tapes."""
from pathlib import Path
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import random

import numpy as np
from binary_cross_passage import setup,prepare,screen,components,decode,rows_for

HERE=Path(__file__).resolve().parent


def recover(base,left,domains,inverse,parts,loops,code,start):
    from seeded_passage_pack import pack
    dom=base&domains[code]
    mapping=inverse[code,left]
    paths=[[int(c) for c in path if c>=0] for path in parts]
    used={c for path in paths for c in path}
    paths.extend([c] for c in range(83) if c not in used and not dom[c].all())
    groups=[]
    for j,path in enumerate(paths):
        options=[]
        for x in np.flatnonzero(dom[path[0]]):
            loc={};y=int(x)
            for c in path:
                if y in loc.values() or not dom[c,y]:break
                loc[c]=y;y=int(mapping[y])
            else:
                if j>=len(loops) or not loops[j] or y==x:options.append((sum(1<<z for z in loc.values()),loc))
        if not options:return None
        groups.append(options)
    assignment=pack(groups,50)
    if assignment is None:return None
    free=iter(sorted(set(range(83))-set(assignment.values())))
    slots={c:(assignment[c] if c in assignment else next(free)) for c in range(83)}
    back=np.argsort(start)
    return sorted(slots,key=lambda c:back[slots[c]])


def extend(rows,cls,e1,w,e,word,gapdata,width):
    domains,inverse=gapdata
    base,left,start=setup([e1[:50],w[:50],e[:25]],word,rows,cls)
    parts,loops=components(w[30:50+width],e[35:55+width])
    codes=screen(base,left,domains,inverse,parts,loops,np.array(e[25:35]))
    pos=np.arange(83)
    for b in word[25:]:pos=rows[b,pos]
    caps=0
    for bits in product(range(2),repeat=width):
        if not codes:break
        allowed=base.copy();st=pos
        for c,b in zip(w[50:],bits):
            allowed[c]&=cls[st]==b
            st=rows[b,st]
        for code in codes:
            try:root=recover(allowed,left,domains,inverse,parts,loops,code,start)
            except TimeoutError:
                caps+=1
                continue
            if root is None:continue
            h1=decode(e1[:50],root,rows,cls)
            hw=decode(w[:50+width],root,rows,cls)
            he=decode(e[:55+width],root,rows,cls)
            assert [int(cls[h]) for h in h1]==word and [int(cls[h]) for h in hw]==word+list(bits)
            assert len(he)==55+width and he[35:]==hw[30:] and he[1:25]==hw[1:25]
            return dict(codes=len(codes),caps=caps,fit=dict(root=root,bits=bits,code=int(code)))
    return dict(codes=len(codes),caps=caps,fit=None)


def continuation(trace,root,rows,classes,heads):
    from binary_cross_passage_audit import read
    h,deck=read(trace,root,rows,classes)
    assert len(h)==len(trace)
    deck=np.array(deck)
    out=trace.copy()
    for h in heads:
        out.append(int(deck[h]))
        deck=deck[np.argsort(rows[classes[h]])]
    return out


def job(args):
    record,layout,full=args
    seed=record['seed'];rng=random.Random(seed+1620)
    for tape in record['tapes'][1:]:assert tape==[rng.randrange(2) for _ in range(50)]
    rows=np.array(rows_for(seed));cls=np.array(layout['classes'])
    e=full['E2'];w=full['W1'];e1=full['E1']
    free=sorted(set(range(83))-set(e[:25]))
    rename=dict(zip(free,rng.sample(free,len(free))))
    out={}
    for mode,east in [('target',e),('control',[rename.get(c,c) for c in e])]:
        gapdata=prepare(np.array(east[25:35]),rows,cls)
        records=[]
        for i,old in enumerate(record[mode]):
            if old['fit'] is None:continue
            word=record['tapes'][i]
            if not records:
                hs=rng.choices(np.flatnonzero(cls>=0).tolist(),k=7)
                root=old['fit']['root']
                pw=continuation(w[:50],root,rows,cls,hs)
                pe=continuation(east[:55],root,rows,cls,hs)
                planted=extend(rows,cls,e1,pw,pe,word,gapdata,7)
                assert planted['fit'] is not None
                out[mode+'_plant']=hashlib.sha256(json.dumps([root,hs,old['fit']['code']]).encode()).hexdigest()
            tests={}
            for width in (3,7):
                if width==7 and not tests[3]['fit'] and not tests[3]['caps']:break
                tests[width]=extend(rows,cls,e1,w,east,word,gapdata,width)
            records.append(dict(index=i,tests=tests))
        out[mode]=records
    return dict(seed=seed,**out)


def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'binary_cross_passage.json';layouts=HERE/'binary_stutter_capacity.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    rs=json.loads(prior.read_bytes())['records'];ls=json.loads(layouts.read_bytes())['records']
    with ProcessPoolExecutor(max_workers=8) as pool:
        out=list(pool.map(job,zip(rs,ls,[full]*len(rs))))
    for mode in ('target','control'):
        entries=[v for r in out for v in r[mode]]
        print(mode,len(entries),[(w,sum(bool(v['tests'].get(w,{}).get('fit')) for v in entries),sum(v['tests'].get(w,{}).get('caps',0) for v in entries)) for w in (3,7)])
    files=[source,prior,layouts,Path(__file__),HERE/'binary_cross_passage.py',HERE/'binary_cross_passage_audit.py',HERE/'seeded_passage_pack.py',HERE/'seeded_passage_entry.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,raw='W1[30:53/57) ~ E2[35:58/62); raw0 common reset',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()

