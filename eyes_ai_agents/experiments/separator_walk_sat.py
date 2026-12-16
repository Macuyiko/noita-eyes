"""SAT necessary test for the common-entry guarded separator walk."""
from pathlib import Path
import hashlib,json,subprocess,tempfile
from pysat.formula import CNF
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver
root=Path(__file__).resolve().parents[1]
def run(rows,d,pair=None,cap=30000,proof=False):
    pool=IDPool()
    def sep(s,c):return pool.id(('separator',s,c))
    def ordinary(s,c):return pool.id(('letter',s,c))
    cs=[]
    for s in range(-d,d+1):
        a=s+(1 if s%2==0 else -1); b=2*s-a
        bits=[sep(s,c) for c in range(83)]
        cs.extend(CardEnc.atmost(bits,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
        for c,h in enumerate(bits):
            o=ordinary(s,c)
            cs.extend([[-h,-o],[-o,-ordinary(a,c)],[-o,-sep(a,c)],[-h,-sep(b,c)],[-o,-sep(b,c)]])
    if pair:
        cs.extend([[sep(0,pair[0])],[sep(1,pair[1])]])
    for m,row in enumerate(rows):
        def at(t,s):return pool.id((m,t,s))
        cs.append([at(0,0)])
        for t,c in enumerate(row[:d]):
            for s in range(-t,t+1,2):
                a=s+(1 if s%2==0 else -1);b=2*s-a
                x=-at(t,s);h=sep(s,c)
                cs.extend([[x,h,ordinary(s,c)],[x,h,at(t+1,a)],[x,-h,at(t+1,b)]])
    with Solver(name='glucose4' if proof else 'cadical195',bootstrap_with=cs,with_proof=proof) as sol:
        sol.conf_budget(cap)
        status=sol.solve_limited()
        res={'depth':d,'status':status,'clauses':len(cs),'stats':sol.accum_stats()}
        if proof:
            assert status is False
            with tempfile.TemporaryDirectory() as tmp:
                cnf=Path(tmp)/'model.cnf';cert=Path(tmp)/'model.drat'
                CNF(from_clauses=cs).to_file(str(cnf))
                cert.write_text('\n'.join(sol.get_proof())+'\n',encoding='ascii')
                verify=subprocess.run([str(Path(tempfile.gettempdir())/'eyes1465-drat.exe'),str(cnf),str(cert)],capture_output=True,check=True)
                assert b's VERIFIED' in verify.stdout
                res.update(verified=True,cnfSHA256=hashlib.sha256(cnf.read_bytes()).hexdigest(),proofSHA256=hashlib.sha256(cert.read_bytes()).hexdigest())
        if status:
            model={x for x in sol.get_model() if x>0}
            table={s:c for s in range(-d,d+1) for c in range(83) if sep(s,c) in model}
            seen={}
            for row in rows:
                s=0
                for c in row[:d]:
                    trigger=table.get(s)==c
                    if not trigger:seen.setdefault(s,set()).add(c)
                    s+=1 if (s%2==0)!=trigger else -1
            for s,cards in seen.items():
                a=s+(1 if s%2==0 else -1);b=2*s-a
                assert not cards&seen.get(a,set())
                assert all(table.get(k) not in cards for k in [s,a,b])
            assert all(c!=table.get(s-(1 if s%2==0 else -1)) for s,c in table.items())
            res['table']={s:c for s,c in table.items()}
        return res
raw=(root/'data/corpus.json').read_bytes()
walk=json.loads((root/'experiments/separator_walk.json').read_bytes())
rows=list(json.loads(raw)['full'].values())
out={'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'corpusSHA256':hashlib.sha256(raw).hexdigest(),'cap':30000}
for fixture in walk['tiny']:
    assert run(fixture['rs'],7,[fixture['u'],fixture['v']])['status']==(fixture['status']=='compatible')
out['tiny_oracles']=len(walk['tiny'])
for name,rs in [('plant',walk['plantRows']),('raw0',rows),('raw1',[r[1:] for r in rows])]:
    runs=[]
    for depth in [8,16,24,32,48]:
        v=run(rs,depth)
        print(name,depth,v['status'],v['stats']['conflicts'],flush=True)
        assert not (name=='plant' and v['status'] is False)
        runs.append(v)
        if v['status'] is not True:break
    out[name]=runs
    (root/'experiments/separator_walk_sat.json').write_text(json.dumps(out,indent=2))

for name,rs in [('raw0',rows),('raw1',[r[1:] for r in rows])]:
    lo,hi=24,32
    while hi-lo>1:
        d=(lo+hi)//2
        verdict=run(rs,d)['status']
        assert verdict is not None
        if verdict:lo=d
        else:hi=d
    subset=list(range(len(rs)))
    for m in subset[:]:
        trial=[i for i in subset if i!=m]
        if run([rs[i] for i in trial],hi)['status'] is False:subset=trial
    v=run([rs[i] for i in subset],hi,cap=300000,proof=True)
    out[name+'Proof']={'firstFailDepth':hi,'lastFullPass':run(rs,lo),'subset':[walk['panels'][i] for i in subset],'receipt':v}
    print(name,hi,out[name+'Proof']['subset'],v['verified'],flush=True)
(root/'experiments/separator_walk_sat.json').write_text(json.dumps(out,indent=2))
