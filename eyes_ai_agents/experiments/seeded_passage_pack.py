"""Fit the H5 component paths, W1 continuation and pre-stutter common prefix."""
from pathlib import Path
import hashlib
import itertools
import json
import numpy as np
from seeded_passage_entry import ROOT, preparation, components, table


def pack(groups,cap):
    nodes=0
    single=[g for g in groups if len(g[0][1])==1]
    multi=[g for g in groups if len(g[0][1])>1]
    def finish(used):
        allowed={next(iter(g[0][1])):[m.bit_length()-1 for m,_ in g if not m&used] for g in single}
        owners={}
        def place(c,seen):
            for x in allowed[c]:
                if x not in seen:
                    seen.add(x)
                    if x not in owners or place(owners[x],seen):
                        owners[x]=c
                        return True
            return False
        if all(place(c,set()) for c in sorted(allowed,key=lambda c:len(allowed[c]))):
            return {c:x for x,c in owners.items()}
    def walk(groups,used):
        nonlocal nodes
        if not groups:
            return finish(used)
        nodes+=1
        if nodes>cap:
            raise TimeoutError
        available=[[p for p in opts if not p[0]&used] for opts in groups]
        i=min(range(len(groups)),key=lambda j:len(available[j]))
        for mask,p in available[i]:
            tail=walk(available[:i]+available[i+1:],used|mask)
            if tail is not None:
                return {**p,**tail}
        return None
    return walk(multi,0)


def recover(data,w,codes,length,limit):
    rows=np.array(table(int(w['seed']),83,3))
    cls=np.array(w['classes'])
    dom,left=preparation(data,w['word'],cls,rows,25)
    paths,closed=components(data['W1'][30:30+length],data['E2'][35:35+length])
    parts=[[int(c) for c in p if c>=0] for p in paths]
    used=set(itertools.chain.from_iterable(parts))
    parts += [[c] for c in range(83) if c not in used]
    closed=list(closed)+[False]*(len(parts)-len(closed))
    inverse=np.argsort(rows,axis=1)
    nodes=0
    local=None
    full=None
    packed_caps=0
    def restrict(groups,c,allowed):
        i=partof[c]
        options=[p for p in groups[i] if allowed[p[1][c]]]
        if options:
            return groups[:i]+[options]+groups[i+1:]
    partof={c:i for i,part in enumerate(parts) for c in part}
    def rewind(groups,state,t):
        nonlocal nodes,packed_caps
        if nodes>=limit:
            return
        nodes+=1
        if t==0:
            try:
                place=pack(groups,1000)
            except TimeoutError:
                packed_caps+=1
                return
            if place is not None:
                return sorted(range(83),key=lambda c:state[place[c]])
            return
        for j in range(3):
            prev=inverse[j,state]
            smaller=restrict(groups,data['W1'][t],cls[prev]==j)
            if smaller:
                res=rewind(smaller,prev,t-1)
                if res is not None:
                    return res
    def forward(groups,state,t):
        nonlocal nodes,local,full,packed_caps
        if nodes>=limit or full is not None:
            return
        nodes+=1
        if t==30+length:
            try:
                place=pack(groups,1000)
                if place is None:
                    return
                if local is None:
                    local=sorted(range(83),key=place.get)
            except TimeoutError:
                packed_caps+=1
            found=rewind(groups,np.arange(83),24)
            if found is not None:
                full=found
            return
        for j in range(3):
            smaller=restrict(groups,data['W1'][t],cls[state]==j)
            if smaller:
                forward(smaller,rows[j,state],t+1)
    for code in codes:
        state=np.arange(83)
        possible=dom.copy()
        for t in range(25,35):
            j=code%3
            code//=3
            possible[data['E2'][t]] &= cls[state]==j
            state=rows[j,state]
        mapping=np.argsort(state)[left]
        groups=[]
        for part,loop in zip(parts,closed):
            options=[]
            for x in np.flatnonzero(possible[part[0]]):
                y=int(x)
                assign={}
                for c in part:
                    if not possible[c,y] or y in assign.values():
                        break
                    assign[c]=y
                    y=int(mapping[y])
                else:
                    if not loop or y==x:
                        options.append((sum(1<<z for z in assign.values()),assign))
            if not options:
                break
            groups.append(options)
        else:
            try:
                if pack(groups,1000) is None:
                    continue
            except TimeoutError:
                packed_caps+=1
            st=left.copy()
            for t in range(30,50):
                st=rows[w['word'][t-1],st]
            forward(groups,st,50)
        if nodes>=limit or full is not None:
            break
    for deck,start in ((local,25),(full,1)):
        if deck is None:
            continue
        heads={}
        for name,end in [('W1',30+length),('E1',50),('E2',35+length)]:
            state=list(deck)
            hlist=[None]*start
            for c in data[name][start:end]:
                h=state.index(c)
                assert cls[h]>=0
                hlist.append(h)
                state=np.array(state)[inverse[cls[h]]].tolist()
            heads[name]=hlist
        assert heads['W1'][30:30+length]==heads['E2'][35:35+length]
        assert [cls[h] for h in heads['E1'][start:50]]==[cls[h] for h in heads['W1'][start:50]]
    boundaries={}
    differences=[]
    if full is not None:
        histories={}
        for name,row in data.items():
            state=list(full)
            word=[]
            for t,c in enumerate(row[1:],1):
                j=int(cls[state.index(c)])
                if j<0:
                    boundaries[name]=t
                    break
                word.append(j)
                state=np.array(state)[inverse[j]].tolist()
            histories[name]=word
        differences=[t for t,(a,b) in enumerate(zip(histories['E2'],histories['W1']),1) if a!=b]
    return dict(local=local,full=full,nodes=nodes,packing_caps=packed_caps,
                first_illegal_raw=boundaries,E2_W1_class_differences=differences)


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    source=Path(__file__).with_name('seeded_passage_entry.json')
    key=Path(__file__).with_name('seeded_stutter_sync.json')
    w=json.loads(key.read_text())['witness']
    data=json.loads(corpus.read_text())['full']
    codes=json.loads(source.read_text())['results']['free_entry_25']['passed']
    result={}
    for length in [27,20]:
        r=recover(data,w,codes,length,100000)
        result[length]=r
        print(length,r['nodes'],r['packing_caps'],bool(r['local']),bool(r['full']),flush=True)
        if r['full']:
            break
    files=[corpus,key,source,source.with_suffix('.py'),Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=result,
        coordinates='raw zero-based header-inclusive; common chart raw25 local or raw1 full',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
