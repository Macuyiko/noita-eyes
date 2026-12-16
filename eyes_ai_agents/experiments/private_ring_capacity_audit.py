"""Independent per-label mask construction and planted free-phase check."""
from pathlib import Path
from hashlib import sha256
import json,random
from private_ring_three_groups import evaluate,check
from private_ring_support import CORPUS,ties,components

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data);p=Path(__file__)
    rng=random.Random(2087)
    for _ in range(12):
        deck=rng.sample(range(83),83)
        origin={k:rng.randrange(83) for k in data}
        origin['W1']=0
        allowed=rng.sample(range(83),37)
        plant={k:[row[0]]+[deck[(origin[k]+t+rng.choice(allowed))%83] for t in range(len(row)-1)] for k,row in data.items()}
        blocks=[{deck[i]:i-base for i in range(base,base+n)} for base,n in [(0,7),(20,7),(40,6)]]
        pairs=evaluate(plant,blocks,37)
        assert check(plant,[r for r in pairs if r[:2]==(20,40)],origin['E2'],origin['W4']-origin['E4'],37)[0]<=37
    prior=p.with_name('private_ring_three_groups.json')
    ref=json.loads(prior.read_bytes())['results']
    counts=[0,0,0]
    for y in range(83):
        x=(19-2*y)%83
        offsets={'W1':0,'E2':x,'E4':0,'W4':y}
        bs=components({(data[a][i],data[b][j],j-i+offsets[b]-offsets[a]) for edges in e.values() for (a,i),(b,j) in edges})
        if any(83 not in lens for _,lens in bs):
            assert str(y) not in ref
            continue
        groups=sorted([pos for pos,lens in bs],key=lambda g:-len(g))[:3]
        rows=[]
        for g in groups:
            charts=[]
            for shift in range(83):
                slots={v:(r+shift)%83 for v,r in g.items()}
                masks={k:sum(1<<j for j in {(slots[v]-t-offsets.get(k,0))%83 for t,v in enumerate(row[1:]) if v in slots}) for k,row in data.items()}
                charts.append((set(slots.values()),masks))
            rows.append(charts)
        def rotations(mask):
            cur=mask
            for i in range(83):
                yield cur
                cur=(cur>>1)|((cur&1)<<82)
        a,ma=rows[0][0];n=0
        for b,mb in rows[1]:
            if a&b:continue
            for c,mc in rows[2]:
                if (a|b)&c:continue
                n+=1
                u={k:ma[k]|mb[k]|mc[k] for k in data}
                left=u['W1']|u['E2'];right=u['E4']|u['W4']
                if max(left.bit_count(),right.bit_count())>53:continue
                for shifted in rotations(right):
                    z=left|shifted
                    if z.bit_count()>53:continue
                    counts[1]+=1
                    if all(any((z|m).bit_count()<=53 for m in rotations(u[k])) for k in data if k not in offsets):counts[2]+=1
        assert n==ref[str(y)]['placements']
        counts[0]+=n
    print(counts)
    assert counts[2]==0
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2087,plants=12,placements=counts[0],four_panel_survivors=counts[1],nine_panel_survivors=counts[2],cap=53,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,prior,CORPUS,p.with_name('private_ring_three_groups.py'),p.with_name('private_ring_support.py'))}),indent=1))

if __name__=='__main__':main()
