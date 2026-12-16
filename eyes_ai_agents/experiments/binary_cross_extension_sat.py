"""Independent exact-cover encoding of the root and all binary continuation tapes."""
from pathlib import Path
import json
import hashlib
import random

import numpy as np
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
from binary_cross_passage import setup,prepare,screen,components,rows_for
from binary_cross_passage_audit import read

HERE=Path(__file__).resolve().parent


def solve(base,mapping,paths,loops,tail,pos,rows,cls,start):
    width=len(tail)
    # Calculate class-compatible read positions for every possible preceding
    # class prefix. Head positions below are indexed at E2/W1 time 25.
    prefix=[[pos]]
    for t in range(1,width):
        prefix.append([rows[b,p] for p in prefix[-1] for b in (0,1)])
    covered={c for path in paths for c in path}
    paths=paths+[[c] for c in range(83) if c not in covered and (not base[c].all() or c in tail)]
    buckets=[[] for _ in range(83)]
    opts={};clauses=[];v=width
    for j,path in enumerate(paths):
        group=[]
        for x in np.flatnonzero(base[path[0]]):
            places={}
            y=int(x)
            for c in path:
                if y in places.values() or not base[c,y]:break
                places[c]=y;y=int(mapping[y])
            else:
                if j<len(loops) and loops[j] and y!=x:continue
                v+=1;opts[v]=places;group.append(v)
                for slot in places.values():buckets[slot].append(v)
                for t,c in enumerate(tail):
                    if c not in places:continue
                    for i,p in enumerate(prefix[t]):
                        expected=cls[p[places[c]]]
                        clause=[-v]+[(-k-1 if (i>>(t-1-k))&1 else k+1) for k in range(t)]
                        if expected>=0:clause.append(t+1 if expected else -t-1)
                        clauses.append(clause)
        if not group:return None
        clauses.append(group)
        buckets.append(group)
    for ids in buckets:
        if len(ids)<2:continue
        enc=CardEnc.atmost(ids,1,top_id=v,encoding=EncType.seqcounter)
        v=enc.nv;clauses.extend(enc.clauses)
    with Cadical195(bootstrap_with=clauses) as sat:
        if not sat.solve():return None
        model=set(x for x in sat.get_model() if x>0)
    assigned={c:z for v,places in opts.items() if v in model for c,z in places.items()}
    rest=iter(sorted(set(range(83))-set(assigned.values())))
    slots={c:(assigned[c] if c in assigned else next(rest)) for c in range(83)}
    back=np.argsort(start)
    return dict(root=sorted(range(83),key=lambda c:back[slots[c]]),bits=[int(i+1 in model) for i in range(width)])


def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'binary_cross_passage.json';layouts=HERE/'binary_stutter_capacity.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    rs=json.loads(prior.read_bytes())['records'];ls=json.loads(layouts.read_bytes())['records']
    results=[]
    for r,l in zip(rs,ls):
        seed=r['seed'];rng=random.Random(seed+1620)
        for word in r['tapes'][1:]:assert word==[rng.randrange(2) for _ in range(50)]
        free=sorted(set(range(83))-set(full['E2'][:25]))
        rename=dict(zip(free,rng.sample(free,len(free))))
        rows=np.array(rows_for(seed));cls=np.array(l['classes'])
        w=full['W1']
        for mode,e in [('target',full['E2']),('control',[rename.get(c,c) for c in full['E2']])]:
            gap=np.array(e[25:35]);domains,inverse=prepare(gap,rows,cls)
            for i,rec in enumerate(r[mode]):
                if not rec['fit']:continue
                word=r['tapes'][i]
                base,left,start=setup([full['E1'][:50],w[:50],e[:25]],word,rows,cls)
                pos=np.arange(83)
                for b in word[25:]:pos=rows[b,pos]
                fits={}
                for width in (3,7):
                    parts,loops=components(w[30:50+width],e[35:55+width])
                    paths=[[int(c) for c in path if c>=0] for path in parts]
                    fits[width]=None
                    for code in screen(base,left,domains,inverse,parts,loops,gap):
                        f=solve(base&domains[code],inverse[code,left],paths,loops,w[50:50+width],pos,rows,cls,start)
                        if f:
                            f['code']=int(code);root=f['root']
                            h1=read(full['E1'][:50],root,rows,cls)[0]
                            hw=read(w[:50+width],root,rows,cls)[0]
                            he=read(e[:55+width],root,rows,cls)[0]
                            assert [cls[h] for h in h1]==word and [cls[h] for h in hw]==word+f['bits']
                            assert len(he)==55+width and he[35:]==hw[30:] and he[1:25]==hw[1:25]
                            assert sum(cls[h]<<j for j,h in enumerate(he[25:35]))==code
                            fits[width]=f
                            break
                    if not fits[width]:break
                results.append(dict(seed=seed,mode=mode,index=i,fits=fits))
    print([(m,n,sum(bool(r['fits'].get(n)) for r in results if r['mode']==m)) for m in ('target','control') for n in (3,7)])
    files=[source,layouts,prior,Path(__file__),HERE/'binary_cross_passage.py',HERE/'binary_cross_passage_audit.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
