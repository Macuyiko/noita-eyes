from short import HERE,ROOT,load_corpus
from pathlib import Path
import hashlib,random,json
N=83
def window(k,s,t):
    return {(t*s+i)%N for i in range(k)}

def orbit_audit():
    rng=random.Random(105601)
    data={}
    for k in range(1,42):
        for s in range(k,N-k+1):
            windows=[window(k,s,t) for t in range(4)]
            a,b,c=windows[1:]
            assert a.isdisjoint(b) and b.isdisjoint(c)
            for _ in range(2):
                deck0=rng.sample(range(N),N)
                views=[]
                for _ in range(2):
                    deck=deck0[:]
                    for t in range(1,4):
                        deck=deck[s:]+deck[:s]
                        buf=deck[:k];rng.shuffle(buf);deck[:k]=buf
                        if t==2:
                            assert set(deck[:k])=={deck0[p] for p in b}
                        if t==3:
                            assert set(deck[:k]).isdisjoint(deck0[p] for p in b)
                    views.append(deck)
            data[f'{k}/{s}']=sorted(b)
    assert len(data)==1722
    for _ in range(200):
        k=rng.randrange(1,42)
        heads=rng.sample(range(N),k)
        other=sorted(set(range(N))-set(heads))
        dest=rng.sample(other,k)
        rest=sorted(set(range(N))-set(dest))
        rng.shuffle(rest)
        fixed=dict(zip(heads+other,dest+rest))
        b={fixed[fixed[h]] for h in heads}
        for branch in range(2):
            deck=list(range(N))
            for t in range(1,4):
                deck=[deck[fixed[i]] for i in range(N)]
                values=[deck[i] for i in heads];rng.shuffle(values)
                for i,v in zip(heads,values):deck[i]=v
                if t==2:assert {deck[h] for h in heads}==b
                if t==3:assert {deck[h] for h in heads}.isdisjoint(b)
    return len(data)

def run():
    raw=load_corpus()
    assert raw['W1'][1:25]==raw['E2'][1:25]
    assert raw['W1'][28]==raw['E2'][27]==52
    tests=orbit_audit()
    prefix=[tuple(map(int,l.split())) for l in (HERE/'pair.out').read_text().splitlines()]
    assert len(prefix)==9 and [r[1] for r in prefix]==[1,0,1]*3
    suffix=[tuple(map(int,l.split())) for l in (HERE/'suffix.out').read_text().splitlines()]
    assert {(s,v) for s,b,v in suffix if b==24}=={(s,0) for s in (44,45,47)}
    short=json.loads((HERE/'short.json').read_text())
    plant_record={}
    for s,k in ((44,39),(45,38),(47,36)):
        assert set(short[str(s)][0]).isdisjoint(short[str(s)][1])
        assert set(short[str(s)][1])==window(k,s,2)
        assert (HERE/f'eyes{s}.out').read_text().splitlines()==[f'{s} 0 1 0']
        plant=json.loads((HERE/f'plant{s}.json').read_text())
        ct=[[int(x) for x in ln.split()][1:] for ln in (HERE/f'plant{s}.in').read_text().splitlines()]
        def encrypt(key,w):
            key=key[:];out=[]
            for h in w:
                out.append(key[h]);key=[key[(i+s)%N] for i in range(N)]
                if h==0:key=key[26::-1]+key[27:]
            return out
        assert [encrypt(plant['key'],w) for w in plant['words']]==ct
        lines=(HERE/f'plant{s}.out').read_text().splitlines()
        n,res,nodes,probes=map(int,lines[0].split())
        assert n==s and res in (1,-1)
        plant_record[s]=dict(status=res,nodes=nodes,probes=probes,source_key_sha256=hashlib.sha256(bytes(plant['key'])).hexdigest())
        if res==1:
            key=list(map(int,lines[1].split()))
            assert sorted(key)==list(range(N))
            for r in ct:
                d=key[:];w=[]
                for v in r:
                    h=d.index(v);assert h<k;w.append(h)
                    d=d[s:]+d[:s]
                    if h==0:d[:27]=d[:27][::-1]
                assert encrypt(key,w)==r
            plant_record[s]['returned_key_sha256']=hashlib.sha256(bytes(key)).hexdigest()
    fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.in','.out','.json') and p.name not in ('result.json','registration.json')]
    fs.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_front_exact/strong.cpp',ROOT/'experiments/r3_trigger_domains/sweep.cpp'])
    (HERE/'result.json').write_text(json.dumps(dict(scope='Any fixed base permutation with Q supported on the read set and structurally no doubles',
        windows_checked=tests,controls=plant_record,coordinates='zero-based header-inclusive half-open',
        sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs}),indent=2))

if __name__=='__main__':run()

