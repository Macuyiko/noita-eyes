from prepare import HERE,ROOT,hashlib,json
import sys
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def problem(tag):
    words=iter(map(int,(HERE/(tag+'.in')).read_text().split()))
    a,b=next(words),next(words)
    edges=[[(next(words),next(words)) for i in range(next(words))] for k in range(3)]
    assert next(words,None) is None and (a,b) in edges[0]
    return edges
def solution(name):
    rows=(HERE/name).read_text().splitlines()
    assert rows[0]=='FOUND'
    chart=list(map(int,rows[4].split()))
    return chart,[list(map(int,line.split())) for line in rows[1:4]]
def verify():
    raw=load_corpus();spec=[('E4',68,'W4',71,34),('W1',29,'E2',34,28),('E2',39,'E2',74,32)]
    ref=[set(zip(raw[n][a:a+l],raw[o][b:b+l])) for n,a,o,b,l in spec]
    assert list(map(set,problem('full')))==ref
    rev=[{(b,a) for a,b in ref[k]} for k in [1,0,2]]
    assert list(map(set,problem('reversed')))==rev
    assert list(map(set,problem('pair')))==ref[:2]+[set()]
    cases={}
    for q in [83,121,125,128,169,243,256]:
        if q==83:
            p,m,co=83,1,[0]
        else:
            plant=json.loads((HERE/f'plant{q}.json').read_text())
            p,m,co=plant['p'],plant['m'],plant['polynomial']
        def digits(x):return [x//p**j%p for j in range(m)]
        def pack(a):return sum((v%p)*p**i for i,v in enumerate(a))
        vals=[digits(x) for x in range(q)]
        def product(a,b):
            w=[0]*(2*m-1)
            for i,x in enumerate(a):
                for j,y in enumerate(b):w[i+j]+=x*y
            for i in reversed(range(m,len(w))):
                for j,z in enumerate(co):w[i-m+j]-=w[i]*z
            return pack(w[:m])
        add=lambda a,b:pack(x+y for x,y in zip(vals[a],vals[b]))
        sub=lambda a,b:pack(x-y for x,y in zip(vals[a],vals[b]))
        M=[[product(a,b) for b in vals] for a in vals]
        assert all(len(set(row))==q for row in M[1:])
        power=lambda i,k: field_pow(i,k,M)
        F=[[power(i,p**e) for i in range(q)] for e in range(m)]
        table=(HERE/f'field{q}.bin').read_bytes()
        assert table==b''.join(bytes(fn(i,j) for j in range(q)) for fn in [add,sub,lambda i,j:M[i][j]] for i in range(q))+b''.join(map(bytes,F))
        def replay(edges,chart,keys):
            assert len(set(chart))==len(chart)==83 and max(chart)<q
            for (a,e,b),mp in zip(keys,edges):
                assert a and all(add(M[a][F[e][chart[i]]],b)==chart[j] for i,j in mp)
        if q==83:
            for tag in ['seven','window_15_24','fitinv']:
                replay(problem(tag),*solution(tag+'.83'))
            for tag in ['window_14_22','window_15_25','leftinv','rightinv','skipinv']:
                assert (HERE/(tag+'.83')).read_text().split()[:2]==['EXHAUSTED','558092']
            continue
        for tag in ['plant'+str(q),'pair']:
            replay(problem(tag),*solution(f'{tag}.{q}'))
        replay(problem('plant'+str(q)),plant['chart'],plant['keys'])
        if q==128:replay(problem('seven'),*solution('seven.128'))
        cases[q]={}
        for tag in ['full','reversed']:
            status,*nums=(HERE/f'{tag}.{q}').read_text().split()
            nums=list(map(int,nums))
            assert status=='EXHAUSTED' and nums[0]==(q-1)**2*m*m*q and nums[3]==nums[2]*m
            cases[q][tag]=nums
    for tag,ix in [('seven',range(15,22)),('window_15_24',range(15,24)),('window_14_22',range(14,22)),('window_15_25',range(15,25))]:
        assert list(map(set,problem(tag)))==ref[:2]+[{(raw['E2'][39+i],raw['E2'][74+i]) for i in ix}]
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix not in ('.md',) and p.name not in ('result.json','registration.json','ledger_before.bin','manifest_before.bin')]
    (HERE/'result.json').write_text(json.dumps(dict(cases=cases,coordinates='zero-based header-inclusive half-open',corpus_sha256=sha(ROOT/'data/corpus.json'),hashes={p.name:sha(p) for p in sorted(files)}),indent=2))
def field_pow(x,k,M):
    y=1
    while k:
        if k&1:y=M[y][x]
        x=M[x][x];k//=2
    return y
if __name__=='__main__':verify()
