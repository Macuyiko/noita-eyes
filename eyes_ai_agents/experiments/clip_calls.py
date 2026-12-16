from fresh_inputs import *
from pathlib import Path
A=Path(__file__)
W=A.with_name('clip_complete.json')
def sha(x):return hashlib.sha256(x).hexdigest()
data=json.loads(C.read_bytes())['full']
es=policies(data)[1]
def inspect(rows,key):
    ring=key['circle'];turns=key['turns']
    assert sorted(ring)==list(range(83)) and len(turns)==82
    # Globally closed on all three hidden positions.
    for p in (0,1,2):
        for h,s in enumerate(turns):
            assert (h+int(h>=p)-s)%83 in (0,1,2)
    heads={};candidates={};states=set();raw={}
    for k,row in rows.items():
        deck=ring[:]
        for i in range(1,len(row)):
            seen=row[i-1]
            v=[x for x in deck if x!=seen]
            candidates[k,i]=v
            h=v.index(row[i]);heads[k,i]=h
            s=turns[h]
            deck=deck[s:]+deck[:s]
            states.add(deck.index(row[i]))
        p=0;z=row[:1];pos={x:i for i,x in enumerate(ring)}
        for i in range(1,len(row)):
            h=heads[k,i]
            j=h+int((pos[z[-1]]-p)%83<=h)
            z.append(ring[(p+j)%83])
            p=(p+turns[h])%83
        assert z==row
        raw[k]=[heads[k,i] for i in range(1,len(row))]
    assert len(set(heads.values()))==82 and states=={0,1,2}
    assert all(heads[a]==heads[b] for a,b,*_ in es)
    return heads,candidates,raw
if __name__=='__main__':
    assert sha(W.read_bytes())=='2708d861c17ca5360e05b8a2fa43ab7d07da53dee1b5e47629366a78d5f9248c'
    keys=json.loads(W.read_bytes())
    assert len(set(tuple(k['circle']) for k in keys))==153
    groups=components(es)
    tests=[(u,v,t) for u,v,t,_ in ties(data) if not any(u in G and v in G for G in groups)]
    tests+=[(('E4',i),('E5',i),'stutter') for i in range(21,43)]
    preds=[Counter() for q in tests];scores=[];hashes=[]
    for key in keys:
        h,v,raw=inspect(data,key)
        if key['id']==0:
            A.with_name('clip_example.json').write_text(json.dumps(dict(key=key,inputs=raw),indent=1))
        count=Counter()
        for i,(a,b,tag) in enumerate(tests):
            y=v[b][h[a]];preds[i][y]+=1
            if y==data[b[0]][b[1]]:count[tag]+=1
        scores.append(count);hashes.append(sha(bytes(key['circle']+key['turns'])))
    records=[]
    for (a,b,t),p in zip(tests,preds):
        x,y=data[a[0]][a[1]],data[b[0]][b[1]]
        records.append(dict(donor=a,target=b,tag=t,x=x,y=y,hits=p[y],values=len(p),frequencies=p))
    for tag in [*WINDOWS,'stutter']:
        z=[r for r in records if r['tag']==tag]
        print(tag,len(z),min(s[tag] for s in scores),max(s[tag] for s in scores),sum(r['hits'] for r in z),sum(r['hits']==0 for r in z))
        print([(r['target'],r['x'],r['y'],r['hits'],list(r['frequencies'])[0]) for r in z if r['values']==1])
    print("noncopy",[(r["target"],r["hits"],r["values"]) for r in records if r['x']!=r['y'] and (r['hits'] or r['values']==1)])
    print("n",len(h),len(tests),Counter(sum(s[tag] for tag in WINDOWS) for s in scores))
    A.with_suffix('.json').write_text(json.dumps(dict(scope='raw[1,end), zero based header inclusive, header initially hidden, all previously exposed, forward conditional calls on original prefixes',tests=records,scores=scores,keys=hashes,files={v.name:sha(v.read_bytes()) for v in (C,P,Q,W,A)})))
