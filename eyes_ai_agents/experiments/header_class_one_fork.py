"""Single class divergence, read before moving, across two binary-header stutters."""
import hashlib
import itertools
import json
from pathlib import Path
import random

import numpy as np
from scipy.optimize import linear_sum_assignment


def fit(rows, n):
    scores=np.zeros((n,n),dtype=int)
    hard={};ban=set();loss=0
    for direction,x,y,mode in rows:
        if direction==0:
            if (mode=='=' and x!=y) or (mode=='!' and x==y):return None
            loss+=x!=y
        else:
            i,j=(x,y) if direction==1 else (y,x)
            if mode=='=':
                if i in hard and hard[i]!=j:return None
                hard[i]=j
            if mode=='!':ban.add((i,j))
            scores[i,j]+=1
    if len(set(hard.values()))!=len(hard) or any(t in ban for t in hard.items()):return None
    left=sorted(set(range(n))-hard.keys());right=sorted(set(range(n))-set(hard.values()))
    costs=scores.copy()
    for i,j in ban:costs[i,j]=-1-len(rows)
    a,b=linear_sum_assignment(costs[np.ix_(left,right)],maximize=True)
    perm={**hard,**{left[i]:right[j] for i,j in zip(a,b)}}
    if any(t in ban for t in perm.items()):return None
    return dict(loss=int(loss+scores.sum()-sum(scores[x,y] for x,y in perm.items())),p=[perm[i] for i in range(n)])


def partials(row1,row2,positions,errors,locked):
    for drop in itertools.combinations([t for t in positions if t not in locked],errors):
        m={};ban=[]
        for t in positions:
            x,y=row1[t],row2[t]
            if t in drop:ban.append((x,y));continue
            if x in m and m[x]!=y:break
            m[x]=y
        else:
            if len(set(m.values()))==len(m) and all(m.get(x)!=y for x,y in ban):
                moved={z for x,y in m.items() if x!=y for z in (x,y)}
                yield drop,m,ban,moved


def cycle_extension(spec,k,rng):
    drop,m,ban,moved=spec
    fixed={x for x,y in m.items() if x==y}
    for _ in range(100):
        nodes=moved|set(rng.sample(sorted(set(range(83))-moved-fixed),k-len(moved)))
        targets={y for x,y in m.items() if x!=y}
        paths=[]
        for x in sorted(nodes-targets):
            path=[x]
            while path[-1] in m:path.append(m[path[-1]])
            paths.append(path)
        if sum(map(len,paths))!=k:return None
        rng.shuffle(paths)
        orbit=sum(paths,[])
        p=list(range(83))
        for x,y in zip(orbit,orbit[1:]+orbit[:1]):p[x]=y
        if all(p[x]!=y for x,y in ban):
            assert all(p[x]==y for x,y in m.items())
            return p


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    rng=random.Random(1634)
    for _ in range(80):
        sample=[(rng.choice((-1,0,1)),rng.randrange(5),rng.randrange(5),rng.choice(('=','!','?','?'))) for i in range(9)]
        vals=[]
        for p in itertools.permutations(range(5)):
            flags=[x==y if d==0 else p[x]==y if d==1 else p[y]==x for d,x,y,m in sample]
            if all(m=='?' or ok==(m=='=') for (*_,m),ok in zip(sample,flags)):vals.append(flags.count(False))
        r=fit(sample,5)
        assert (r['loss'] if r else None)==min(vals,default=None)
    pairs=[list(zip(rows[a][1:end],rows[b][1:end])) for a,b,end in [('E1','W1',50),('E4','E5',43)]]
    allresults=[]
    for strict in (False,True):
        records=[]
        for j,chosen in enumerate(pairs):
            for cut in range(len(chosen)):
                after=fit([(1,x,y,'=' if strict and t<(24,20)[j] else '?') for t,(x,y) in enumerate(chosen) if t>cut],83)
                best=None
                if after is not None:
                    for dirs in itertools.product((0,1,-1),repeat=2):
                        before=[]
                        for k,pair in enumerate(pairs):
                            for t,(x,y) in enumerate(pair):
                                if k==j and t>cut:break
                                anchor=strict and t<(24,20)[k]
                                if k==j and t==cut and anchor:break
                                mode='!' if k==j and t==cut else '=' if anchor else '?'
                                before.append((dirs[k],x,y,mode))
                        if strict and cut<(24,20)[j]:continue
                        r=fit(before,83)
                        if r and (best is None or r['loss']+after['loss']<best['loss']):
                            best=dict(loss=r['loss']+after['loss'],dirs=dirs,p=r['p'],after=after['p'])
                records.append(dict(pair=j,raw=cut+1,best=best))
        opt=min(r['best']['loss'] for r in records if r['best'])
        winners=[r for r in records if r['best'] and r['best']['loss']==opt]
        print(strict,opt,[(r['pair'],r['raw'],r['best']['dirs']) for r in winners],flush=True)
        allresults.append(dict(strict=strict,minimum=opt,winners=winners,profile=[(r['pair'],r['raw'],r['best']['loss'] if r['best'] else None) for r in records]))
    strict=allresults[1]
    assert [(r['pair'],r['raw']) for r in strict['winners']]==[(1,21)]
    directions=[]
    for d,e in itertools.product((0,1,-1),repeat=2):
        before=[(d,x,y,'=' if i<24 else '?') for i,(x,y) in enumerate(pairs[0])]
        before.extend((e,x,y,'=' if i<20 else '!') for i,(x,y) in enumerate(pairs[1][:21]))
        z=fit(before,83)
        aft=fit([(1,x,y,'?') for x,y in pairs[1][21:]],83)
        if z and z['loss']+aft['loss']==strict['minimum']:directions.append((d,e))
    assert set(directions)=={(1,0),(-1,0)}
    first=list(partials(rows['E1'],rows['W1'],range(1,50),2,range(1,25)))
    second=list(partials(rows['E4'],rows['E5'],range(22,43),1,[]))
    k=max(min(len(x[3]) for x in choices) for choices in (first,second))
    cert=[]
    for choices in (first,second):
        for x in choices:
            if len(x[3])<=k and (p:=cycle_extension(x,k,rng)):
                cert.append(dict(errors=x[0],permutation=p));break
    assert len(cert)==2
    print('equal cycle type with minimum moved slots',k,[x['errors'] for x in cert])
    support=dict(minimum=k,directions=directions,witness=cert)
    here.joinpath('header_class_one_fork.json').write_text(json.dumps(dict(results=allresults,support=support,coordinates='raw[1:50),[1:43); optional hard raw[1:25),[1:21); retrospective',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (corpus,Path(__file__))})))
if __name__=='__main__':main()

