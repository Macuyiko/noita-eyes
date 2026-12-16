"""Joint phase search on the twenty tied labels. Relaxation of the full deck."""
from private_ring_three_groups import evaluate
from private_ring_support import rotate, components, ties, CORPUS, bits
import json, random, time
from pathlib import Path
from hashlib import sha256

def extend(mask,rows,depth,counts,cap):
    counts[depth]+=1
    if depth==len(rows):return True
    for m in rows[depth]:
        u=mask|m
        if u.bit_count()<=cap and extend(u,rows,depth+1,counts,cap):return True
    return False

def probe(u,x,y,counts,cap):
    left=u['W1']|rotate(u['E2'],-x)
    right=u['E4']|rotate(u['W4'],-y)
    if max(left.bit_count(),right.bit_count())>cap:return False
    rows=None
    for z in range(83):
        mask=left|rotate(right,-z)
        if mask.bit_count()>cap:continue
        if rows is None:
            rows=[[rotate(m,s) for s in range(83)] for m in sorted(
                (u[k] for k in ('E3','W3','E5','E1','W2')),key=int.bit_count,reverse=True)]
        if extend(mask,rows,0,counts,cap):return True
    return False

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    assert sum(map(len,e.values()))==60
    rng=random.Random(2087)
    for _ in range(12):
        deck=rng.sample(range(83),83)
        origin={k:rng.randrange(83) for k in data}
        origin['W1']=0
        allowed=rng.sample(range(83),37)
        plant={k:bits((origin[k]+rng.choice(allowed))%83 for t in row[1:]) for k,row in data.items()}
        assert probe(plant,origin['E2'],origin['W4']-origin['E4'],[0]*6,37)
    counts=[0]*6
    n=0
    start=time.monotonic()
    for y in range(83):
        x=(19-2*y)%83
        offsets={'W1':0,'E2':x,'E4':0,'W4':y}
        bs=components({(data[a][i],data[b][j],j-i+offsets[b]-offsets[a]) for edges in e.values() for (a,i),(b,j) in edges})
        if any(83 not in lens for _,lens in bs):continue
        for i,j,u in evaluate(data,[pos for pos,lens in bs],60):
            n+=1
            if probe(u,x,y,counts,60):
                print('partial fit',i,j,x,y,counts);return
            if time.monotonic()-start>600:raise TimeoutError
        if y%10==0:print(y,n,counts,flush=True)
    assert n==118010
    print(n,counts)
    p=Path(__file__)
    files=[p,CORPUS]+[p.with_name(v+'.py') for v in ['private_ring_three_groups','private_ring_support','weak_permutation_orbits','paperclip_hidden_predecessor']]
    p.with_suffix('.json').write_text(json.dumps(dict(cap=60,seed=2087,phase_controls=12,placements=n,nodes_by_extra_panels=counts,coordinates='raw zero-based header-inclusive, private raw1 phases',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

if __name__=='__main__':main()
