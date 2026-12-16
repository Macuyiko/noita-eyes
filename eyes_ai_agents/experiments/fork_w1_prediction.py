"""Free-root per-component test of reuse of W1 raw34:57 at raw64:87."""
from fork_w1_joint import check
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from crib_seed_unknown_classes import rows_for
from fork_nine_headers import replay


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';r=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,r.values()))==1036
    prior=here/'fork_dynamic_headers.json';key=json.loads(prior.read_bytes())['opening'][0]
    recipe=here/'fork_constant_physical.json';conf=json.loads(recipe.read_bytes())
    base=np.array(rows_for(conf['seed'])[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];inv=[np.argsort(v) for v in moves]
    pt=replay(key['root'],key['tags'],moves,r);ident=np.arange(83)
    requests=defaultdict(list);states={}
    for name,row in r.items():
        state=ident.copy();states[name]=[state]
        end={'E1':50,'W1':50,'E4':43,'E5':43}.get(name,key['stops'][name])
        for t in range(end):
            h=pt[name][t];k=key['tags'][h]-1
            requests[row[t]].append((np.argsort(state),k))
            state=state[moves[k]];states[name].append(state)
    graph=defaultdict(list);negative=[]
    for a,b,n,bad in [('E1','W1',50,{25,27}),('E4','E5',43,{21,23})]:
        for t in range(1,n):
            x,y=r[a][t],r[b][t]
            perm=states[b][t][np.argsort(states[a][t])]
            if t in bad:negative.append((x,y,perm));continue
            graph[x].append((y,perm));graph[y].append((x,np.argsort(perm)))
    component={};domains={}
    for start in range(83):
        if start in component:continue
        pos={start:ident};pending=[start];ok=np.ones(83,dtype=bool)
        while pending:
            x=pending.pop()
            for y,m in graph[x]:
                new=m[pos[x]]
                if y in pos:ok &= pos[y]==new
                else:pos[y]=new;pending.append(y)
        for x,y,m in negative:
            if x in pos and y in pos:ok &= m[pos[x]]!=pos[y]
        for j in np.flatnonzero(ok):
            if len({v[j] for v in pos.values()})!=len(pos):ok[j]=False;continue
            tags={};blocked=set()
            for c,slots in pos.items():
                for chart,k in requests[c]:
                    h=int(chart[slots[j]])
                    if tags.setdefault(h,k)!=k:ok[j]=False
                    blocked.add(int(inv[k][h]))
            if blocked & tags.keys():ok[j]=False
        ids=np.flatnonzero(ok)
        for c,v in pos.items():
            component[c]=start;domains[c]=v[ids]
            assert key['root'].index(c) in domains[c]
    frames=states['W1'][50][None,:]
    for _ in range(14):frames=np.concatenate((frames[:,moves[0]],frames[:,moves[1]]))
    frames=frames[:,np.argsort(states['W1'][34])]
    cache={}
    def possible(x,y):
        if (x,y) not in cache:
            pred=frames[:,domains[x]]
            if component[x]==component[y]:out=np.any(pred==domains[y],axis=1)
            else:out=np.any(np.isin(pred,domains[y]) & (pred!=domains[x]),axis=1)
            cache[x,y]=out
        return cache[x,y]
    # Physical plants follow the stored opening word, then repeat the exact heads.
    rng=random.Random(1640);controls=[]
    for test in range(16):
        heads=pt['W1'][:50]+rng.choices([h for h,z in enumerate(key['tags']) if z],k=14)
        heads+=heads[34:57]
        deck=key['root'].copy();ct=[]
        for h in heads:
            ct.append(deck[h]);deck=[deck[x] for x in moves[key['tags'][h]-1]]
        code=sum((key['tags'][heads[i]]-1)<<(i-50) for i in range(50,64))
        assert ct[:50]==r['W1'][:50] and all(possible(ct[34+i],ct[64+i])[code] for i in range(23))
        controls.append(hashlib.sha256(bytes(ct)).hexdigest())
    active=np.ones(len(frames),dtype=bool);records=[]
    for i in range(23):
        x,y=r['W1'][34+i],r['W1'][64+i]
        opts=[c for c in range(83) if np.any(active & possible(x,c))]
        active &= possible(x,y)
        records.append(dict(raw=64+i,source=x,actual=y,allowed=opts,remaining=int(active.sum())))
        print(64+i,len(opts),active.sum(),flush=True)
        if not active.any():break
    joint=check(frames,domains,component,requests,states['W1'][50],inv,r['W1'],key,pt['W1'],1640)
    files=[Path(__file__),here/'fork_w1_joint.py',prior,recipe,corpus,here/'crib_seed_unknown_classes.py',here/'fork_nine_headers.py']
    here.joinpath('fork_w1_prediction.json').write_text(json.dumps(dict(records=records,joint=joint,controls=controls,
        domain_sizes={x:len(v) for x,v in domains.items()},coordinates='raw0: W1[34:57) proposed equal to W1[64:87); previously examined',
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files})))
if __name__=='__main__':main()

