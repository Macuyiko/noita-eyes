"""Single phase break. Discard all reads of dirty panel except equality equations."""
from private_ring_support import CORPUS,ties,components,bits,masks,rotate
from pathlib import Path
import random,json,time
from hashlib import sha256
from collections import Counter
R=range(83)

def signatures(data,dirty):
    edges=[(a,i,b,j,data[a][i],data[b][j]) for es in ties(data).values() for (a,i),(b,j) in es]
    assert len(edges)==60
    out=Counter()
    for cut in range(2,len(data[dirty])):
        d={}
        for a,i,b,j,v,w in edges:
            key=(a,b,v,w,j-i)
            diff=int(b==dirty and j>=cut)-int(a==dirty and i>=cut)
            if d.setdefault(key,diff)!=diff:break
        else:out[tuple((*k,r) for k,r in d.items())]+=1
    return out

def cases(data,dirty):
    seen=set()
    sig=signatures(data,dirty)
    for edges in sig:
        delta={(v,w):r for a,b,v,w,t,r in edges}
        adjust=delta[26,67]-delta[26,21]-delta[21,40]-delta[40,67]
        for jump in (range(1,83) if any(delta.values()) else [1]):
            for y in R:
                x=(19-2*y+jump*adjust)%83
                phase={'E2':x,'W1':0,'E4':0,'W4':y}
                eq=frozenset((v,w,(t+phase[b]-phase[a]+jump*r)%83) for a,b,v,w,t,r in edges)
                key=(eq,x if dirty not in ('W1','E2') else None,y if dirty not in ('W4','E4') else None)
                if key in seen:continue
                seen.add(key)
                bs=components(eq)
                if any(83 not in lens for _,lens in bs):continue
                yield [g for g,l in sorted(bs,key=lambda z:-len(z[0]))],x,y

def rolls(m):
    return [rotate(m,s) for s in R]

def fit(rows,cap):
    rows.sort(key=int.bit_count,reverse=True)
    if rows[0].bit_count()>cap:return False
    options={}
    def dfs(i,u):
        if i==len(rows):return True
        if i not in options:options[i]=rolls(rows[i])
        return any((u|z).bit_count()<=cap and dfs(i+1,u|z) for z in options[i])
    return dfs(1,rows[0])

def chart(data,g,x,y):
    m=masks(data,g)
    for a,b,s in [('W1','E2',x),('E4','W4',y)]:
        if a in m and b in m:m[a]|=rotate(m.pop(b),-s)
    return list(m.values())

def test(data,groups,x,y,stats):
    blocks=[(bits(v%83 for v in g.values()),chart(data,g,x,y)) for g in groups]
    def place(i,taken,u):
        if i==len(blocks):return True
        occ,row=blocks[i]
        for s in R if i else [0]:
            o=rotate(occ,s)
            if o&taken:continue
            w=[a|rotate(b,s) for a,b in zip(u,row)]
            stats[i]+=1
            if (i==0 or fit(w.copy(),37)) and place(i+1,taken|o,w):return True
        return False
    return place(0,0,[0]*len(blocks[0][1]))

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rng=random.Random(2088)
    for _ in range(20):
        deck=rng.sample(list(R),83)
        origin={k:rng.randrange(83) for k in data}
        heads=rng.sample(list(R),37)
        plant={k:[row[0]]+[deck[(origin[k]+t+rng.choice(heads))%83] for t in range(len(row)-1)] for k,row in data.items()}
        g={v:i for i,v in enumerate(deck)}
        assert fit(chart(plant,g,origin['E2']-origin['W1'],origin['W4']-origin['E4']),37)
    info={}
    start=time.monotonic()
    for dirty in ['W1','E2','E4','W4','E1','W2','W3','E3','E5']:
        clean={k:v for k,v in data.items() if k!=dirty}
        stats=[0]*7
        for g,x,y in cases(data,dirty):
            if test(clean,g,x,y,stats):raise ValueError((dirty,g,x,y))
            if time.monotonic()-start>600:raise TimeoutError
        info[dirty]=dict(valid_cuts=sum(signatures(data,dirty).values()),placements=stats)
        print(dirty,stats,time.monotonic()-start,flush=True)
    p=Path(__file__)
    files=[p,CORPUS]+[p.with_name(v+'.py') for v in ['private_ring_support','weak_permutation_orbits','paperclip_hidden_predecessor','paperclip_three_distances']]
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2088,controls=20,cap=37,coordinates='raw zero-based header-inclusive, first changed phase at cut',info=info,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

if __name__=='__main__':main()
