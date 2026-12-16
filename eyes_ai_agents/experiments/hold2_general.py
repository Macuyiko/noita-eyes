from hold2_walk import *
from functools import lru_cache
src=Path(__file__)
def f(n):return src.with_name('hold2_'+n)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@lru_cache(None)
def reps(n,k):
    # Ordered positive gaps summing to n with last gap maximal, including ties.
    q=0
    for last in range(1,n+1):
        for j in range(k):
            m=n-last-1-j*last
            if m>=k-2 and k>=2:q+=(-1)**j*math.comb(k-1,j)*math.comb(m,k-2)
    return 1 if k==1 else q
def expected(a,b,k):
    if (a|b)&1:return reps(82,k)
    return sum(reps(41,i)*reps(41,k-i) for i in range(1,k//2+1))
def orbit(a,b):
    return min(tuple(sorted((a*u%82,b*u%82))) for u in range(1,82)if math.gcd(u,82)==1)
assert {orbit(*p) for p in pairs+[(0,41),(1,42)]}=={orbit(*p)for p in itertools.combinations(range(82),2)}
assert len(pairs)==83 and len(T)==1018 and len(set(T.values()))==82
assert len({r[1] for r in D.values()})==1 and json.loads(C.read_bytes())['full']==D
proof={p:[] for p in pairs}
paths=[src,C,file,f('pack.json'),f('sched.py'),src.with_name('hold_class.py'),src.with_name('branch_min.py'),src.with_name('branch_phase.py')]
for prefix in ['bound','par','trials','walk','bfs','dist','split']:
    paths.extend(p for p in src.parent.glob('hold2_'+prefix+'.*') if p.is_file())
for tag in ['trials','bfs','dist','split']:
    hashes=json.loads(f(tag+'.json').read_bytes())
    if tag!='bfs':assert hashes==json.loads(f('trials.json').read_bytes()) and len(hashes)==83
    for row in map(json.loads,f(tag+'.jsonl').read_text().splitlines()):
        a,b,k,n=row[:4]
        if n=='timeout':continue
        assert n==(reps(82,k)if tag=='trials' else expected(a,b,k))
        if not row[5]:proof[a,b].append((k+1,tag))
out=[]
for p,r in proof.items():
    k,t=max(r);out.append(dict(pair=p,lower=k,source=t))
print(Counter(x['lower']for x in out),[x for x in out if x['lower']<7])
src.with_suffix('.json').write_text(json.dumps(dict(scope='raw zero-based header-inclusive [1,end), common reset, no ties needed, exposed',bounds=out,sha256={p.name:sha(p)for p in paths}),indent=2))
