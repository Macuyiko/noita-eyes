from collections import Counter
import hashlib,itertools,json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];P=83
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
observed=dict(H3=[list(e) for e in dict.fromkeys(zip(rows['E4'][68:102],rows['W4'][71:105]))],
              H5=[list(e) for e in dict.fromkeys(zip(rows['W1'][29:57],rows['E2'][34:62]))])
assert observed==r['cases'][0]['maps']
for name,u,v,label in [('E3',20,102,47),('W3',13,97,48),('W3',24,108,11)]:
    assert rows[name][u]==rows[name][v]==label and (v-u)%83 in [1,82]
    assert all(u<s<=v for s in range(62,69))
assert all(b!=a for pairs in observed.values() for a,b in pairs)

def signature(T):return tuple(T.get(i,i) for i in range(83))

# Independent finite enumeration on possible moved supports. Every distance<=2
# permutation moves <=4 labels. A support containing the three mandatory labels
# has size3 or4. Enumerate all permutations on those supports and count cycles.
expected=set();mandatory={11,47,48}
for support in [sorted(mandatory)]+[sorted(mandatory|{x}) for x in range(83) if x not in mandatory]:
    for images in itertools.permutations(support):
        T=dict(zip(support,images))
        if any(T[x]==x for x in support):continue
        seen=set();cycles=0
        for x in support:
            if x in seen:continue
            cycles+=1;y=x
            while y not in seen:seen.add(y);y=T[y]
        if len(support)-cycles<=2:expected.add(signature(T))
Ts=[{int(k):v for k,v in T.items()} for T in r['candidates']]
assert len(Ts)==len(expected)==242 and {signature(T) for T in Ts}==expected

def equations(maps,T,d):
    inv={v:k for k,v in T.items()};ee=[]
    for name in ['H3','H5']:
        for x,y in maps[name]:
            if name=='H3':x,y=inv.get(x,x),inv.get(y,y)
            ee.append((x,y,d if name=='H3' else 1))
    return ee

def verify_survival(ee):
    parent=list(range(83));weight=[0]*83
    def find(x):
        if parent[x]==x:return x,0
        y,v=find(parent[x]);weight[x]=(weight[x]+v)%83;parent[x]=y
        return y,weight[x]
    used=set()
    for x,y,d in ee:
        used|={x,y};rx,wx=find(x);ry,wy=find(y)
        if rx==ry:assert (wy-wx-d)%83==0
        else:parent[ry]=rx;weight[ry]=(d+wx-wy)%83
    slots=set()
    for x in used:
        slot=find(x);assert slot not in slots;slots.add(slot)

proofs=survivors=0;summary={}
for case in r['cases']:
    covered=set()
    for ti,d,cert in case['rejections']:
        assert (ti,d) not in covered and 0<=ti<242 and 1<=d<=82;covered.add((ti,d))
        ee=equations(case['maps'],Ts[ti],d);coeff=Counter();rhs=0
        for entry in cert['path']:
            assert entry and abs(entry)<=len(ee)
            x,y,z=ee[abs(entry)-1];sign=1 if entry>0 else -1
            coeff[y]+=sign;coeff[x]-=sign;rhs+=sign*z
        coeff={k:v%83 for k,v in coeff.items() if v%83}
        if cert['kind']=='cycle':assert not coeff and rhs%83!=0
        else:
            assert cert['kind']=='collision';a,b=cert['labels'];assert a!=b
            assert coeff=={a:82,b:1} and rhs%83==0
        proofs+=1
    for ti,d in case['survivors']:
        assert (ti,d) not in covered and 0<=ti<242 and 1<=d<=82;covered.add((ti,d))
        verify_survival(equations(case['maps'],Ts[ti],d));survivors+=1
    assert len(covered)==19844
    truth=case['truth']
    if truth:
        assert sorted(truth['q'])==list(range(83))
        ti,d=truth['T_index'],truth['d'];assert [ti,d] in case['survivors']
        for x,y,k in equations(case['maps'],Ts[ti],d):assert (truth['q'][y]-truth['q'][x]-k)%83==0
    summary[case['name']]=len(case['survivors'])
assert summary['actual']==0
out=dict(status='PASS',proofs_checked=proofs,relaxation_survivors_checked=survivors,summary=summary,
    result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
    checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
