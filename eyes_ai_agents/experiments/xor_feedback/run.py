import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def inverse(previous,current,K):
    z=(current-K)%83
    return [z^previous]+([(z+83)^previous] if z+83<=127 else [])
def pairs(c):
    return [(name,i,a[i-1],a[i]) for name,a in c.items() for i in range(2,2*len(a)//3)]
def bounds(c):
    out=[]
    for K in range(83):
        forced={}
        for name,i,prev,cur in pairs(c):
            candidates=inverse(prev,cur,K)
            if len(candidates)==1:forced.setdefault(candidates[0],[name,i,prev,cur])
        out.append(dict(K=K,forced_count=len(forced),witnesses=sorted(forced.items())))
    return out
def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036 and len(pairs(c))==670
    # Exhaustive preimages for a small modulus analogue, before target bounds.
    tiny=0
    for K in range(5):
        for prev in range(5):
            for cur in range(5):
                z=(cur-K)%5;candidate=[z^prev]+([(z+5)^prev] if z+5<=7 else [])
                assert sorted(candidate)==[p for p in range(8) if ((p^prev)+K)%5==cur];tiny+=1
    rng=random.Random(245001);S=set(range(2,53,2));plants=[]
    for K in [0,17,82]:
        full={};truth={}
        for name,a in c.items():
            raw=[rng.randrange(83)];plain=[]
            for i in range(1,len(a)):
                legal=[p for p in sorted(S) if ((p^raw[-1])+K)%83!=raw[-1]];p=rng.choice(legal)
                raw.append(((p^raw[-1])+K)%83);plain.append(p)
                assert [x for x in inverse(raw[-2],raw[-1],K) if x in S]==[p]
            full[name]=raw;truth[name]=plain
        b=bounds(full)[K];assert {x for x,w in b['witnesses']}<=S
        plants.append(dict(K=K,S=sorted(S),full=full,truth=truth,true_forced_bound=b['forced_count']))
    actual=bounds(c);controlpath=P.parent/'omission_actual/inputs.json';old=json.loads(controlpath.read_text())
    control=dict(zip(c,old['control']['rows']));comp=bounds(control)
    assert [x['forced_count'] for x in actual]==[x['forced_count'] for x in comp]
    r=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
           control_input_sha256=sha(controlpath),actual=actual,control_counts=[x['forced_count'] for x in comp],
           minimum_forced=min(x['forced_count'] for x in actual),
           cap_survivors={str(cap):[x['K'] for x in actual if x['forced_count']<=cap] for cap in [26,37,41]},
           plants=plants,tiny_preimages=tiny,coordinates='Current raw position, zero-based header-inclusive; prefix [2:floor2n/3)')
    (P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(minimum_forced=r['minimum_forced'],maximum_forced=max(x['forced_count'] for x in actual),cap_survivors=r['cap_survivors'],plants=len(plants))))
if __name__=='__main__':main()
