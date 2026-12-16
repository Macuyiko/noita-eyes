from branch_phase import *
from hold_class import tokens
import math,random
file=Path(__file__)
def trace(rows):
    return {(k,i):c for k,r in rows.items()for i,c in enumerate(tokens(r[2:],r[1]),2)}
T=trace(D)
ties=weak(D)
assert len(ties)==60
def col(i):return [('W1',i),('E2',i+5),('W1',i+30),('E2',i+40)]
def tied(a,b):
    s={a}
    for _ in range(60):
        for x,y in ties:
            if x in s or y in s:s.update((x,y))
    return b in s
four=[i for i in range(40,52) if all(tied(col(i)[0],c)for c in col(i))]
assert four==[40,41,42,44,45,47,48,50,51]
def tt(i):return [T[x]for x in col(i)]
assert tt(45)==tt(48)==tt(43) and tt(41)==tt(47) and tt(42)==tt(50)
def west(i):return T['E4',i],T['W4',i+3]
wt={a[1] for a,b in ties if a[0]=='E4'}
assert wt=={68,69,70,73,77,84,86,90,94,95,97,98,100}
assert west(69)==west(86) and west(70)==west(95)==west(100)
assert west(68)[0]==west(90)[0] and west(68)[1]!=west(90)[1]
def count(n,l,r,equal,zero,nonzero=(),local=None):
    # delta = running difference of second-class usage counts, mod n
    states={0:1}
    for i in range(l,r):
        new=Counter()
        for d,w in states.items():
            if (i in zero and d) or (i in nonzero and not d):continue
            for x,y in itertools.product(range(2),repeat=2):
                if x!=y and (i in equal or (local and i in local and not d)):continue
                new[(d+x-y)%n]+=w
        states=new
    return sum(states.values())
def stutter(n,k,l,start,end):
    assert D[k][1:start]==D[l][1:start]
    lit={i for i in range(start,end)if D[k][i]==D[l][i]}
    eq={i for i in range(start,end)if T[k,i]==T[l,i]}
    assert lit-eq==({39}if k=='E4'else set()) and eq<=lit
    return dict(raw=[start,end],same_token=sorted(eq),all_pairs=4**(end-start),
        automatic=count(n,start,end,[],[],local=eq),
        same_input_at_same_token_reunions=count(n,start,end,[],eq,local=eq),
        all_literal_inputs=count(n,start,end,lit,eq,lit-eq,local=eq))
def check_four(n):
    # each variable is a 4-bit vector, corresponding to aligned class choices
    # Compare one copy to another. At nine tied columns differences are zero.
    allowed=[v for v in itertools.product((-1,0,1),repeat=3)
             if all(sum(x for i,x in zip([43,46,49],v)if a<=i<b)%n==0
             for a,b in [(45,48),(41,47),(42,50)])]
    assert allowed==[(0,0,0)]
def stats(n):
    check_four(n)
    w=count(n,68,101,wt,{68,69,70,86,95,100},{90})
    # independently count by the three disjoint blocks
    def balance(k):
        return sum(math.comb(2*k,k+j) for j in range(-k,k+1) if j%n==0)
    assert w==2**13*balance(12)*(balance(6)-balance(3)**2)*balance(2)
    return dict(west_weak=2**53,west=w,west_local=balance(6)-balance(3)**2,
      east1=stutter(n,'E1','W1',25,50),east4=stutter(n,'E4','E5',21,43))
def word(pair):
    # extra necessary test on a common 12-bit class string
    countok=0;forced=[]
    for b in itertools.product(range(2),repeat=12):
        p=list(itertools.accumulate((pair[x]for x in b),initial=0))
        if all((p[j]-p[i])%82 or b[i]==b[j] for i,j in [(1,7),(2,10),(3,5),(3,8),(5,8)]):
            countok+=1
    return countok
def controls():
    out=[]
    for seed in range(22480,22510):
        rng=random.Random(seed)
        deck=rng.sample(range(83),83)
        a,b=[(2,3),(16,22),(1,42)][seed%3]
        kind=[rng.randrange(2) for _ in range(37)]
        common=rng.choices(range(37),k=12)
        r={};tapes={};positions={}
        for k in range(4):
            pre=11+k*5;d=deck[:];outrow=[None];rot=0
            tape=[0]+rng.choices(range(37),k=pre-1)+common
            tapes[k]=tape
            for i,h in enumerate(tape,1):
                pos=(h+rot)%82
                positions[k,i]=pos
                outrow.append(d[pos]);d[pos],d[82]=d[82],d[pos]
                rot=(rot+(a,b)[kind[h]])%82
            r[k]=outrow
        tt=trace(r)
        chart={c:i for i,c in enumerate(deck[:82])};chart[deck[82]]=0
        assert all(chart[c]==positions[key]for key,c in tt.items())
        for k in range(1,4):
            assert len({(chart[tt[k,i+5*k]]-chart[tt[0,i]])%82 for i in range(12,24)})==1
        out.append(hashlib.sha256(bytes(deck+kind+[a,b])).hexdigest())
    return out
if __name__=='__main__':
    data={n:stats(n)for n in (82,41,2)}
    assert data[41]==data[82]
    def norm(a,b):return min(((x*u%82,y*u%82)for u in range(1,82)if math.gcd(u,82)==1 for x,y in [(a,b),(b,a)]),key=lambda p:((p[1]-p[0])%82,p))
    pairs=sorted({norm(a,b)for a,b in itertools.combinations(range(82),2)}-{(0,41)})
    assert len(pairs)==84
    values={str(p):word(p)for p in pairs}
    print(data[82],data[2],Counter(values.values()))
    print({k:v for k,v in values.items() if v!=4096})
    paths=[C,file]+[file.with_name(x+'.py')for x in ('branch_phase','branch_min','hold_class')]
    out=dict(coordinates='raw zero-based header-inclusive [start,end), body reset at raw 1',four=four,tokens={i:tt(i) for i in range(40,52)},counts=data,words=values,plant_hashes=controls(),hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in paths})
    file.with_suffix('.json').write_text(json.dumps(out,indent=2))
