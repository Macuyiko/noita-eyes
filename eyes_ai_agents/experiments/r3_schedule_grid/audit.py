from grid_learn import HERE,ROOT,Schedule,verify,load_corpus,plant
from collections import Counter
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(ROOT/'experiments/r3_global_tracks'))
from track import Encoder

def main():
    batch=json.loads((HERE/'grid.json').read_text())
    rows=[r[1:] for r in load_corpus().values()]
    config={tuple(map(int,l.split()[:3])):tuple(map(int,l.split()[3:])) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines()}
    jobs={}
    for p in HERE.glob('eyes*.json'):
        r=json.loads(p.read_text());case=tuple(r[k] for k in ('family','stride','width'));jobs[case]=r
    assert set(jobs)==set(map(tuple,batch['jobs']))
    stat=Counter(r['status'] for r in jobs.values())
    assert stat=={'unsat':11,'physical_key':5,'schedule_cap':168}
    statuses={}
    for case,r in jobs.items():
        i,s,k=case;G=config[case]
        if r['status']=='physical_key':
            key=r['deck']
            assert sorted(key)==list(range(83))
            assert verify(key,[a[:28] for a in rows],k,s,G) is not None
        if r['status']=='unsat':
            tag='proof_'+'_'.join(map(str,case))
            assert any('s VERIFIED' in f.read_text() for f in HERE.glob(tag+'*.checked'))
            spec=json.loads((HERE/(tag+'.json')).read_text())
            E=Encoder([a[:28] for a in rows],k,s,G)
            for c in spec['labels']:E.track(c)
            with (HERE/(tag+'.cnf')).open() as f:
                assert f.readline().strip()==f'p cnf {E.vars} {len(E.clauses)}'
                for clause,line in zip(E.clauses,f,strict=True):
                    assert tuple(map(int,line.split()))==(*clause,0)
            statuses[tag]=len(spec['labels'])
    extension=[json.loads(p.read_text()) for p in HERE.glob('extend*.json')]
    assert len(extension)==5 and all(r['status']=='schedule_cap' for r in extension)
    controls=[json.loads(p.read_text()) for p in HERE.glob('plant*.json')]
    assert len(controls)==4 and all(r['status']=='schedule_cap' for r in controls)
    fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.json','.log','.cnf','.drat','.checked') and p.name not in ('result.json','registration.json')]
    fs.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_local_schedule/fused2.out',
               ROOT/'experiments/r3_schedule_learning/learn.py',ROOT/'experiments/r3_global_tracks/track.py'])
    (HERE/'result.json').write_text(json.dumps(dict(statuses=stat,verified=statuses,remaining=173,
        coordinates='zero-based header-inclusive half-open',
        sha256={p.relative_to(ROOT).as_posix():hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in fs}),indent=2))
    print(stat,statuses)
if __name__=='__main__':main()

