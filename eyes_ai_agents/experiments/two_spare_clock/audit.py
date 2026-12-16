from construct import main as construct
from inputs import load_corpus,HERE,ROOT,spec
from itertools import product
import hashlib,json,random
from period import bounds,viable
def cnf(rows,P):
    clauses={(-1,),tuple(range(1,P+1))}
    for row in rows:
        last={}
        for t,v in enumerate(row):
            if v in last:
                u=last[v];x=1+u%P;ys={1+i%P for i in range(u+1,t)}
                if x not in ys:
                    clauses.add(tuple(sorted({-x}|ys)))
                    clauses.add(tuple(sorted({x}|{-y for y in ys})))
            last[v]=t
    return clauses
def satisfiable(clauses):
    while clauses:
        shortest=min(clauses,key=len)
        if not shortest:return False
        v=shortest[0]
        def assign(z):
            return {tuple(i for i in clause if i!=-z) for clause in clauses if z not in clause}
        if len(shortest)>1:return satisfiable(assign(v)) or satisfiable(assign(-v))
        clauses=assign(v)
    return True
def direct(row,w,phase):
    for t,c in enumerate(row):
        if c in row[:t]:
            u=max(k for k in range(t) if row[k]==c)
            if not any(w[(i+phase)%len(w)]==w[(u+phase)%len(w)] for i in range(u+1,t)):return False
    return True
def audit():
    corpus=load_corpus();results=json.loads((HERE/'witnesses.json').read_text())
    summary={};rng=random.Random(103901)
    for i in range(120):
        p=rng.randrange(2,9);rows=[[rng.randrange(13) for _ in range(30)] for _ in range(2)]
        brute=any(any(w) and all(direct(row,w,0) for row in rows) for w in ([0,*tail] for tail in product((0,1),repeat=p-1)))
        assert brute==bool(viable(bounds(rows,p)))==satisfiable(cnf(rows,p))
    for begin in (0,1):
        rows=[v[begin:] for v in corpus.values()]
        for p in range(2,29):assert satisfiable(cnf(rows,p))==(p==28)
        for p in range(2,6):
            for tail in product((0,1),repeat=p-1):
                w=[0,*tail]
                assert not any(w) or not all(any(direct(row,w,i) for i in range(p)) for row in rows)
        survivors=[w for w in product((0,1),repeat=6) if any(w) and not all(w) and all(any(direct(row,w,i) for i in range(6)) for row in rows)]
        canonical={min(tuple(v^flip for v in w[i:]+w[:i]) for i in range(6) for flip in (0,1)) for w in survivors}
        assert len(survivors)==12 and canonical=={(0,0,1,0,1,1)}
        for src in ('common','free_phase'):
            ex=results[str(begin)][src]
            for row,word,phase in zip(rows,ex['words'],ex['phases'],strict=True):
                state=ex['init'].copy();actual=[]
                for t,h in enumerate(word):
                    j=81+ex['clock'][(t+phase)%len(ex['clock'])];actual.append(state[h]);state[h],state[j]=state[j],state[h]
                assert actual==row and ex['perm']==list(range(81))
            ex['key_hash']=hashlib.sha256(bytes(ex['init']+ex['perm']+ex['clock']+ex['phases'])).hexdigest()
        allm=[int(s) for s in (HERE/f'min{begin}.list').read_text().splitlines()]
        assert len(set(allm))==len(allm)==834
        clauses=cnf(rows,28)
        assert all(all(any(bool((mask>>(abs(v)-1))&1)==(v>0) for v in cl) for cl in clauses) for mask in allm)
        summary[begin]={k:results[str(begin)][k]['key_hash'] for k in ('common','free_phase')}
    plant=json.loads((HERE/'plant.json').read_text())
    assert [int(v) for v in (HERE/'plant.out').read_text().split()][2:10]==[1]*8
    for a,i,b,j,n in spec:assert plant['words'][a][i+1:i+n]==plant['words'][b][j+1:j+n]
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in list(HERE.glob('*.py'))+list(HERE.glob('*.cpp'))+list(HERE.glob('*.out'))+list(HERE.glob('*.in'))+list(HERE.glob('*.list'))+[HERE/'witnesses.json',HERE/'plant.json',ROOT/'data/corpus.json']}
    (HERE/'result.json').write_text(json.dumps(dict(keys=summary,plant_key=hashlib.sha256(bytes(plant['init']+plant['perm']+plant['schedule'])).hexdigest(),sha256=hashes,coordinates='zero-based header-inclusive half-open'),indent=2))
if __name__=='__main__':audit()


