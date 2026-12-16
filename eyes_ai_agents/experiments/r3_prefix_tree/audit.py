from pathlib import Path
from collections import Counter
from statistics import median
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def read(name):
    return [tuple(map(int,l.split())) for l in (HERE/name).read_text().splitlines()]
def bodies(name):
    return [list(r[1:]) for r in read(name)]
def extent(row,key,k,s,G):
    p=list(key);out=[];heads=[]
    for c in row:
        h=p.index(c)
        if h>=k:break
        out.append(p[h]);heads.append(h)
        p=[p[i] for i in (G if h==0 else [(v+s)%83 for v in range(83)])]
    assert out==row[:len(heads)]
    return len(heads)
maps={r[:3]:r[3:] for r in read('eyes.jobs')}
rows=bodies('eyes.in')
assert rows==[r[1:] for r in load_corpus().values()]
assert len(maps)==191
report={}
for fname,k in [('eyes12',12),('eyes28',28),('seed28',28),('positive_full',137)]:
    r=read(fname+'.out')
    assert len(r)==len(set(j[:3] for j in r))
    if fname!='positive_full':assert set(j[:3] for j in r)==set(maps)
    ext=[]
    for i,s,w,v,n,d,*key in r:
        assert v in (-1,0,1)
        if v==1:
            assert sorted(key)==list(range(83))
            lengths=[extent(row,key,w,s,maps[i,s,w]) for row in rows]
            assert all(n>=min(len(row),k) for n,row in zip(lengths,rows))
            ext.append(dict(job=[i,s,w],lengths=lengths,key_hash=hashlib.sha256(bytes(key)).hexdigest()))
    report[fname]=dict(statuses=Counter(j[3] for j in r),prefix_keys=ext)
for name,recheck in [('eyes28','recheck_tree'),('seed28','recheck_seed')]:
    assert {r[:3] for r in read(name+'.out') if r[3]==0}=={r[:3] for r in read(recheck+'.out') if r[3]==0}
for tag in ('plants28','seed_plants28'):
    outputs=read(tag+'.out')
    paths=sorted(HERE.glob('plant*.jobs'))
    assert len(paths)==len(outputs)==20
    for p,out in zip(paths,outputs):
        j=read(p.name)[0];assert j[:3]==out[:3] and out[3]!=0
        if out[3]==1:
            key=out[6:]
            assert len(set(key))==83
            assert all(extent(r,key,j[2],j[1],j[3:])>=28 for r in bodies(p.stem+'.in'))
    report[tag]=Counter(j[3] for j in outputs)
fs=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.in','.out','.jobs','.cpp','.py')]+[ROOT/'data/corpus.json',ROOT/'experiments/r3_shared_prefix/scan.cpp',ROOT/'experiments/r3_trigger_domains/sweep.cpp']
report.update(coordinates='zero-based header-inclusive half-open',sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in fs})
(HERE/'result.json').write_text(json.dumps(report,indent=2))
print([(k,len(v['prefix_keys']),median(n for a in v['prefix_keys'] for n in a['lengths']) if v['prefix_keys'] else None) for k,v in report.items() if isinstance(v,dict) and 'prefix_keys' in v])

