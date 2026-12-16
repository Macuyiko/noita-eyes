import hashlib,itertools,json,random
from concurrent.futures import ProcessPoolExecutor
from reflection_free_layout import ROOT,task,test

def brute(rows,s,n):
    for deck in itertools.permutations(range(n)):
        used=set()
        for m,row in enumerate(rows):
            d=deck[m*s%n:]+deck[:m*s%n]
            for c in row:
                h=d.index(c)
                if h:used.add(h)
                d=tuple(d[((h==0)-i)%n] for i in range(n))
        if 1 not in used and all((-h)%n not in used for h in used):return True
    return False

if __name__=='__main__':
    rng=random.Random(1478)
    for _ in range(40):
        rs=[[rng.randrange(5) for i in range(4)] for j in range(3)]
        s=rng.randrange(5)
        assert test(rs,s,4,5000,True,n=5)['status']==brute(rs,s,5)
    prior=json.loads((ROOT/'experiments/reflection_free_layout.json').read_bytes())
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())[:8]
    out={'tiny':40,'priorSHA256':hashlib.sha256((ROOT/'experiments/reflection_free_layout.json').read_bytes()).hexdigest(),'tests':{}}
    jobs=[(str(trim),[r[trim:] for r in rows],int(s),12,1000,True) for trim in range(2) for s,v in prior['tests'][str(trim)].items() if v['status']]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for name,s,res in ex.map(task,jobs):out['tests'].setdefault(name,{})[s]=res
    for name,results in out['tests'].items():print(name,{str(k):sum(v['status'] is k for v in results.values()) for k in (True,False,None)},flush=True)
    (ROOT/'experiments/reflection_free_physical.json').write_text(json.dumps(out))
