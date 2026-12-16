"""Return counts for source excerpts with coupled passages and two positive anchors."""
import hashlib
import json
from pathlib import Path
import numpy as np
from conditional_return_sites import ROOT, template, build


def pieces(ids):
    # Reserve the two tested anchor phrases as independent source draws.
    parts=[ids['W2'][20:23],ids['E1'][41:45]]
    used=set(np.concatenate(parts))
    while True:
        longest=[]
        for row in ids.values():
            run=[]
            seen=set()
            for cell in row:
                if cell in used or cell in seen:
                    if len(run)>len(longest):
                        longest=run
                    run=[]
                    seen=set()
                if cell not in used:
                    run.append(cell)
                    seen.add(cell)
            if len(run)>len(longest):
                longest=run
        if not longest:
            break
        parts.append(np.array(longest))
        used.update(longest)
    flat=np.concatenate(parts)
    assert sorted(flat)==list(range(len(flat)))
    return parts


def source_returns(v,gap,rows,cls):
    pos=v[:-gap]
    for j in range(gap):
        c=v[j:len(v)-gap+j]
        pos=rows[cls[c],pos]
    return pos==v[gap:]


def run(source,parts,ids,key,cls,rng,budget,target):
    allowed=[]
    weights=[]
    for part in parts[:2]:
        ok=source_returns(source,len(part)-1,key,cls)
        allowed.append(np.flatnonzero(ok))
        weights.append(float(ok.mean()))
    if not all(map(len,allowed)):
        return dict(anchors=weights,hits=None)
    tally=np.zeros(3,int)
    sums=np.zeros(3,int)
    for _ in range(budget//256):
        draws=np.empty((256,sum(map(len,parts))),dtype=np.uint8)
        for j,part in enumerate(parts):
            if j<2:
                loc=rng.choice(allowed[j],256)
            else:
                loc=rng.integers(len(source)-len(part)+1,size=256)
            draws[:,part]=source[loc[:,None]+np.arange(len(part))]
        counts=np.zeros((256,3),int)
        for p,idx in ids.items():
            v=draws[:,idx]
            pos=key[cls[v],v]
            for lag in (2,3,4):
                pos=key[cls[v[:,lag-1:]],pos[:,:-1]]
                eq=pos[:,:-1]==v[:,lag:]
                if (p,lag) in [('W2',2),('E1',3)]:
                    assert eq[:,20 if p=='W2' else 41].all()
                counts[:,lag-2]+=eq.sum(axis=1)
        low=(counts[:,:2]<=target[:2]).all(axis=1)
        high=counts[:,2]>=target[2]
        tally+=[low.sum(),high.sum(),(low&high).sum()]
        sums+=counts.sum(axis=0)
    return dict(anchors=weights,hits=tally.tolist(),mean=(sums/budget).tolist())


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    target=[sum(sum(a==b for a,b in zip(s[1:],s[1+d:])) for s in data.values()) for d in (2,3,4)]
    ids=template(data)
    parts=pieces(ids)
    edges={(a,b) for part in parts for a,b in zip(part,part[1:])}
    kept=sum((a,b) in edges for row in ids.values() for a,b in zip(row,row[1:]))
    key,cls=map(np.array,build(83,[20]*3))
    src=Path(__file__).resolve()
    files=[cp,src,src.with_name('conditional_return_sites.py'),src.with_name('class_return_capacity.py')]
    results={}
    for no,p in enumerate([ROOT/'experiments/english_grimm_source/en_space.txt',ROOT/'experiments/lumikki_rank_source/fi_space.normalized.txt']):
        files.append(p)
        text=p.read_text(encoding='utf8')
        alphabet=sorted(set(text))
        assert len(alphabet)<=60 and ' ' in alphabet
        lookup={x:i for i,x in enumerate(alphabet)}
        code=np.fromiter((lookup[c] for c in text),dtype=np.uint8)
        mix=np.random.default_rng(140500+no).permutation(code)
        layout_rng=np.random.default_rng(1405+no)
        runs=[]
        for i in range(24):
            heads=layout_rng.choice(60,len(alphabet),replace=False)
            reports=[run(heads[s],parts,ids,key,cls,np.random.default_rng(14050000+no*1000+i),2048,target)
                     for s in (code,mix)]
            runs.append(dict(heads=heads.tolist(),prose=reports[0],shuffled=reports[1]))
        results[p.name]=dict(alphabet=alphabet,runs=runs)
        for cond in ['prose','shuffled']:
            valid=[r[cond] for r in runs if r[cond]['hits'] is not None]
            weights=[np.prod(r['anchors']) for r in valid]
            print(p.name,cond,len(valid),np.sum([r['hits'] for r in valid],axis=0),
                  np.average([r['hits'] for r in valid],weights=weights,axis=0)/2048,flush=True)
    out=dict(coords='raw[1:end) all nine; anchors W2[21:24) and E1[42:46); retrospective',
             lengths=list(map(len,parts)),intact_source_edges=kept,total_edges=sum(len(v)-1 for v in ids.values()),
             key_sha256=hashlib.sha256(key.astype('uint8').tobytes()).hexdigest(),budget_per_layout=2048,
             hit_columns=['lag2<=5 AND lag3<=9','lag4>=26','all three'],results=results,
             hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
    print('continuity',kept,out['total_edges'],len(parts))
    src.with_suffix('.json').write_text(json.dumps(out))
