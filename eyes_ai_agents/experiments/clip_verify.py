from clip_complete import *
from clip_demo import encrypt,decrypt
import pysat
M=Path(__file__)
rng=random.Random(2137)
def sha(x):return hashlib.sha256(x).hexdigest()
def plant():
    circle=list(range(83));rng.shuffle(circle)
    circle.remove(66);circle.insert(0,66)
    table=[rng.randrange(2 if h<2 else 3) for h in range(82)]
    turns=[(h+int(h>=2)-x)%83 for h,x in enumerate(table)]
    inputs={k:[0]+rng.choices(range(82),k=len(row)-2) for k,row in data.items()}
    for G in components(es):
        h=rng.randrange(2,82)
        for k,t in G:inputs[k][t-1]=h
    rows={k:encrypt(row[0],inputs[k],circle,turns) for k,row in data.items()}
    known={66};targets={u for e in es for u in e[:2]}
    state={};seen={}
    for k,row in rows.items():
        assert decrypt(row,circle,turns)==inputs[k]
        origin=0
        for t,h in enumerate(inputs[k],1):
            origin=(origin+turns[h])%83
            if (k,t) in targets or (k,t+1) in targets:
                known.add(row[t]);state[k,t]=(circle.index(row[t])-origin)%83
            if (k,t) in targets:seen[h]=table[h]
    solution=full(rows,{x:circle.index(x) for x in known},seen,state)
    assert solution['status']=='fit'
    for k,row in rows.items():
        b=decrypt(row,solution['circle'],solution['turns'])
        assert encrypt(row[0],b,solution['circle'],solution['turns'])==row
        for a,t in targets:
            if k==a:assert b[t-1]==inputs[k][t-1]
    return [sha(bytes(circle+turns)),sha(bytes(sum(inputs.values(),[]))),len(known),solution['rounds']]
def main():
    keyfile=J.with_suffix('.json')
    assert sha(keyfile.read_bytes())=='2708d861c17ca5360e05b8a2fa43ab7d07da53dee1b5e47629366a78d5f9248c'
    z=json.loads(keyfile.read_bytes());assert len(z)==153
    hist=Counter();seen=set()
    for key in z:
        a,t=key['circle'],key['turns'];seen.add(tuple(a))
        for h in range(82):
            for p in range(3):
                assert (h+(p<=h)-t[h])%83 in range(3)
        idx={}
        for k,row in data.items():
            b=decrypt(row,a,t)
            assert encrypt(row[0],b,a,t)==row
            for i,h in enumerate(b,1):idx[k,i]=h
        assert all(idx[u]==idx[v] for u,v,*_ in es)
        assert len(idx)==1027 and len(set(idx.values()))==82
        hist[len(set(t))]+=1
    assert len(seen)==153
    ps=[plant() for _ in range(24)]
    files=[C,P,Q,M]
    for name in ['clip_project','clip_reset','clip_walk','clip_table','clip_pool','clip_complete','clip_calls','clip_example','clip_demo']:
        files.extend(v for ext in ('.py','.c','.json','.npy') if (v:=M.with_name(name+ext)).exists())
    M.with_suffix('.json').write_text(json.dumps(dict(coords='Zero based header inclusive, body raw[1,end), all nine exposed. Raw0 initially hidden. Seed 2137.',plants=ps,turns=hist,versions=[np.__version__,pysat.__version__],files={v.name:sha(v.read_bytes()) for v in files}),indent=1))
    print(len(ps),len(seen),hist)
if __name__=='__main__':main()
