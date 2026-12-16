from run import *
from fractions import Fraction
def direct(circle,word,d):
    arr=list(circle)
    for x in word:
        i=arr.index(x);j=(i+d)%len(arr);arr[i],arr[j]=arr[j],arr[i]
    return tuple(arr)
def samecircle(a,b):
    return len(a)==len(b) and tuple(a) in [tuple(b[i:]+b[:i]) for i in range(len(b))]
def check():
    rng=random.Random(103100)
    for n in range(4,9):
        for _ in range(6):
            left=rng.sample(range(n),3);right=rng.sample(range(n),3)
            sets=sorted(set(left+right));f=dict(zip(left,right));ok=0
            for tail in permutations(sets[1:]):
                ring=[sets[0],*tail]
                ok+=samecircle([f[x] for x in ring if x in f],[x for x in ring if x in right])
            assert unseen_exact(f.items())==Fraction(ok,factorial(len(sets)-1))
    # Check the maximum repeat-crossing bound on every short trace for a five-card ring.
    from itertools import product
    for seq in product(range(5),repeat=4):
        arr=list(range(5));hits=Counter()
        for x in seq:
            i=arr.index(x);j=(i+1)%5;hits[arr[j]]+=1;arr[i],arr[j]=arr[j],arr[i]
        for v in range(5):assert hits[v]<=len(set(seq)-{v})+seq.count(v)
    root=list(map(int,(HERE/'witness.out').read_text().splitlines()[-1].split()))
    assert sorted(root)==list(range(83))
    physical=[root[(pow(33,-1,83)*i)%83] for i in range(83)]
    pt={};passives={}
    for n,row in C.items():
        deck=physical[:];p=[];hist=Counter();track=[dict(hist)]
        for x in row:
            i=deck.index(x);p.append(i);j=(i+33)%83
            hist[deck[j]]+=1;deck[i],deck[j]=deck[j],deck[i]
            deck=deck[-8:]+deck[:-8];track.append(dict(hist))
        # Replay the full physical encryption path from the decoded inputs.
        deck=physical[:];out=[]
        for i in p:
            out.append(deck[i]);j=(i+33)%83;deck[i],deck[j]=deck[j],deck[i];deck=deck[75:]+deck[:75]
        assert out==row
        pt[n]=p;passives[n]=track
    matches={tag:sum(a==b for a,b in zip(pt[n][s:s+l],pt[m][t:t+l])) for tag,n,s,m,t,l in SPECS}
    assert matches['H5']==28
    bounds=json.loads((HERE/'bounds.json').read_text())
    def verify_step(s,used):
        tag,n,i,m,j,l=next(z for z in SPECS if z[0]==s['tag'])
        mapping=dict(zip(C[n][i:i+l],C[m][j:j+l]))
        if s['reverse']:
            n,m=m,n;i,j=j,i;mapping={y:x for x,y in mapping.items()}
        sel=dict(s['edges']);assert all(mapping[x]==y for x,y in sel.items())
        a=set(sel);b=set(sel.values())
        visits=sum(v in a for v in C[n][:i])+sum(v in b for v in C[m][:j])
        assert visits==s['visits']
        size=len(a);k=len(a&b);r=len(b-(used|a))
        if not used:
            bound=(Fraction(2**visits*factorial(size-1)*comb(2*r,r),factorial(size+r-1)) if k else Fraction(2**visits,factorial(size-1)))
        else:bound=Fraction(2**visits,factorial(r if r<size else r-1))
        assert bound==Fraction(s['bound']);return bound,used|a|b
    for s in bounds['single'].values():verify_step(s,set())
    for joint in bounds['joint'].values():
        used=set();v=Fraction(1)
        for s in joint['steps']:
            b,used=verify_step(s,used);v*=b
        assert v==Fraction(joint['bound'])
    endpoints=[('E4',68,77),('W4',71,79),('W1',29,79),('E2',34,77)]
    upper=[len(set(C[n][:i])-{x})+C[n][:i].count(x) for n,i,x in endpoints]
    assert upper==[47,51,24,28]
    assert [(77,79),(79,77)]==[(x,C[n][t+C[m][s:s+l].index(x)]) for x,n,t,m,s,l in [(77,'W4',71,'E4',68,34),(79,'E2',34,'W1',29,28)]]
    sigma=8*pow(33,-1,83)%83
    assert [v for v in range(-upper[0]-upper[2],upper[1]+upper[3]+1) if (v+1-8*sigma)%83==0]==[11]
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(matches=matches,physical_root=physical,distinct_heads=len(set(sum(pt.values(),[]))),bounds=bounds,
                passive_bounds=upper,required_net=11,corpus_sha256=sha(ROOT/'data/corpus.json'),
                coordinates='zero-based header-inclusive half-open',hashes={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.suffix!='.md' and p.name not in ['result.json','registration.json','ledger_before.bin','manifest_before.bin']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2));print(matches,result['distinct_heads'])
if __name__=='__main__':check()
