from learn import *
from track import Encoder
def report():
    raw=[r[1:] for r in load_corpus().values()]
    configs={(i,s):(w,G) for line in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() for i,s,w,*G in [map(int,line.split())]}
    certified={}
    for p in HERE.glob('*.recipe'):
        spec=json.loads(p.read_text());i,s,k=(spec[x] for x in ('family','s','k'))
        assert 's VERIFIED' in p.with_suffix('.checked').read_text()
        E=Encoder([r[:28] for r in raw],k,s,configs[i,s][1])
        for label in spec['labels']:E.track(label)
        with p.with_suffix('.cnf').open() as f:
            assert f.readline().strip()==f'p cnf {E.vars} {len(E.clauses)}'
            assert all(tuple(map(int,line.split()))==(*clause,0) for clause,line in zip(E.clauses,f,strict=True))
        certified[i,s]=max(certified.get((i,s),0),k)
    assert certified=={(1,23):23,(2,42):14,(3,13):13,(4,22):14}
    controls={}
    for p in HERE.glob('plant*.json'):
        rec=json.loads(p.read_text())
        if rec['status']!='physical_key':continue
        i,s,k=(rec[x] for x in ('family','stride','width'));G=configs[i,s][1]
        key,words,ct=plant(raw,k,s,G,106500+i)
        if k<37:
            words=[[0 if h==0 else 1+(h-1)%(k-1) for h in row] for row in words]
            ct=[]
            for w in words:
                deck=key[:];row=[]
                for h in w:
                    row.append(deck[h])
                    deck=[deck[v] for v in (G if h==0 else [(x+s)%N for x in range(N)])]
                ct.append(row)
        assert key==rec['true_key']
        found=rec['deck'];assert sorted(found)==list(range(N))
        decoded=verify(found,[r[:rec['clip']] for r in ct],k,s,G)
        assert decoded is not None
        controls[p.name]=dict(same_key=found==key,space_disagreements=sum((x==0)!=(y==0) for a,b in zip(decoded,words) for x,y in zip(a,b)))
    summary={f'{i}/{s}':k for (i,s),k in sorted(certified.items())}
    fs=[p for p in HERE.iterdir() if p.is_file() and p.name not in ('result.json','registration.json') and p.suffix in ('.py','.json','.cnf','.drat','.log','.checked','.recipe')]
    fs.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_global_tracks/track.py',ROOT/'experiments/r3_local_schedule/eyes.jobs'])
    (HERE/'result.json').write_text(json.dumps(dict(certified=summary,controls=controls,
        sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs},coordinates='zero-based header-inclusive half-open'),indent=2))
    print(summary,controls)
if __name__=='__main__':report()
