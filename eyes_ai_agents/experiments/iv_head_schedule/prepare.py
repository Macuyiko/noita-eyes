import hashlib,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()

def source(lengths,seed,n=83,cap=30):
    rng=random.Random(seed);C=list(range(n));rng.shuffle(C);R=list(range(n-1));rng.shuffle(R);S=sorted(rng.sample(range(n-1),cap));rows=[];selected=[]
    for N in lengths:
        h=rng.randrange(n);ss=[rng.choice(S) for _ in range(N-1)];D=C[:];p=D.index(h);D[0],D[p]=D[p],D[0];raw=[h]
        for s in ss:
            raw.append(D[1+s]);D[0],D[1+s]=D[1+s],D[0];old=D[1:]
            for j,k in enumerate(R):D[1+k]=old[j]
        rows.append(raw);selected.append(ss)
    G=[C[0] if x==C[0] else C[1+R[C.index(x)-1]] for x in range(n)];A=sorted(C[1+s] for s in S)
    return {'seed':seed,'C':C,'R':R,'S':S,'rows':rows,'selected':selected,'u':C[0],'G':G,'A':A,'key_sha256':digest([C,R,S])}

def main():
    assert not (P/'inputs.json').exists();prev=ROOT/'experiments/iv_membership_cnf';a=json.loads((prev/'audit.json').read_text());assert a['status']=='PASS_IV_MEMBERSHIP_CNF_AUDIT' and a['report_sha256']==sha(prev/'report.json') and a['checker_sha256']==sha(prev/'check.py');assert (P/'independent_schema.py').read_bytes()==(prev/'check.py').read_bytes();projection=json.loads((P/'projection.json').read_text());assert projection['status']=='PASS_N193_PRIMARY_PROJECTION' and projection['assignments']==12288
    previous=ROOT/'experiments/iv_native_cardinality';a=json.loads((previous/'audit.json').read_text());assert a['status']=='PASS_N192_NATIVE_CARDINALITY_AUDIT' and a['report_sha256']==sha(previous/'report.json')
    for name in ('encoding.py','independent_native.py','independent_schema.py','process.py','validation.py'):assert (P/name).read_bytes()==(previous/name).read_bytes()
    corpus=json.loads((ROOT/'data/corpus.json').read_text());actual=[corpus['full'][n] for n in corpus['names']];lengths=list(map(len,actual));assert sum(lengths)==1036 and sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';sources=[source(lengths,193001),source(lengths,193002)];views=[]
    for i,s in enumerate(sources):
        views.append({'name':'source'+str(i),'rows':s['rows']});pi=list(range(83));random.Random(193101+i).shuffle(pi);views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in s['rows']],'pi':pi})
    controls=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());old=json.loads((ROOT/'experiments/iv_reserve_bounds/report.json').read_text());pi=old['global_permutation'];datasets=[{'name':'actual','rows':actual}]+[{'name':c['name'],'rows':c['rows']} for c in controls['controls'][:2]]+[{'name':'global','rows':[[pi[x] for x in row] for row in actual]}]
    rng=random.Random(193800);booleans=[]
    for _ in range(64):booleans.append([[v if rng.randrange(2) else -v for v in rng.sample(range(1,7),3)] for _ in range(12)])
    rng=random.Random(193900);tiny=[]
    for i in range(32):
        cap=1+i%2
        if i<16:rows=source([7,7],193900+i,4,cap)['rows']
        else:
            rows=[]
            for _ in range(2):
                raw=[rng.randrange(4)]
                for _ in range(6):raw.append(rng.choice([x for x in range(4) if x!=raw[-1]]))
                rows.append(raw)
        tiny.append({'mode':'cipher','name':'tiny'+str(i),'n':4,'cap':cap,'rows':rows})
    rng=random.Random(193700);cards=[]
    for i in range(128):
        n=1+i%8;cards.append({'lits':[j+1 if rng.randrange(2) else -(j+1) for j in range(n)],'bound':i%(n+1),'bits':[bool(rng.randrange(2)) for _ in range(n)]})
    jobs={'zero':{'mode':'spin'},'spin':{'mode':'spin'},'php':{'mode':'php'},'limited':{'mode':'limited'},'batch':{'mode':'batch','booleans':booleans,'cards':cards,'tiny':tiny}}
    for ds in views+datasets:jobs[ds['name']]={'mode':'cipher','name':ds['name'],'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in ds['rows']]}
    for i,src in enumerate(sources):
        name='head_oracle'+str(i);jobs[name]={'mode':'oracle','name':name,'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in src['rows']],'head':src['u']}
    jobdir=P/'jobs';jobdir.mkdir(exist_ok=True);files={}
    for name,job in jobs.items():
        path=jobdir/(name+'.json');assert not path.exists();path.write_text(json.dumps(job,indent=2)+'\n');files[name]={'path':str(path.relative_to(P)).replace('\\','/'),'sha256':sha(path)}
    runtime=[ROOT/'experiments/header_rank_phase/.venv/Scripts/python.exe',Path('C:/Users/Seppe/AppData/Roaming/uv/python/cpython-3.11.14-windows-x86_64-none/python.exe'),ROOT/'experiments/header_rank_phase/.venv/Lib/site-packages/pysat/solvers.py',ROOT/'experiments/header_rank_phase/.venv/Lib/site-packages/pysolvers.cp311-win_amd64.pyd'];bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',prev/'audit.json',prev/'report.json',P/'PROTOCOL.md',P/'encoding.py',P/'independent_schema.py',P/'worker.py',P/'process.py',P/'prepare.py',P/'run.py',P/'validation.py',ROOT/'experiments/finnish_fixed_top/inputs.json',ROOT/'experiments/iv_reserve_bounds/report.json')}
    bindings.update({str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (P/'projection.py',P/'projection.json',P/'independent_native.py',previous/'audit.json',previous/'report.json')})
    out={'sources':sources,'source_views':views,'datasets':datasets,'jobs':files,'runtime':{str(p):sha(p) for p in runtime},'bindings':bindings,'full_seconds':120};(P/'inputs.json').write_text(json.dumps(out,indent=2)+'\n');print('Prepared frozen N193 jobs, runtime and keys (truth excluded from jobs).')
if __name__=='__main__':main()
