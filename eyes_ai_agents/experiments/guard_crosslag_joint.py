import hashlib,json,tempfile,subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.solvers import Solver
from pysat.formula import IDPool,CNF
from pysat.card import CardEnc
ROOT=Path(__file__).resolve().parents[1]
def formula(rows,heads,a,b):
    # Allow every individually legal extra position, even mutually incompatible extras.
    def guard(H):return all(((b if i==0 and a==0 else i)-1)%83 not in H for i in H)
    H={i for i in range(83) if guard(set(heads)|{i})}
    pool=IDPool();cs=[];one=pool.id()
    cs.append([one]);cache={}
    def either(x,y):
        if x==one or y==one or x==-y:return one
        if x==y or y==-one:return x
        if x==-one:return y
        k=tuple(sorted((x,y)))
        if k not in cache:
            z=cache[k]=pool.id();cs.extend([[-x,z],[-y,z],[-z,x,y]])
        return cache[k]
    def gate(g,yes,no):
        if yes==no:return yes
        return either(-either(-g,-yes),-either(g,-no))
    cards=sorted(set(x for row in rows for x in row));roots={x:[pool.id() for _ in range(83)] for x in cards}
    for rr in roots.values():cs.append(rr);cs.extend(CardEnc.atmost(rr,1,vpool=pool).clauses)
    for rr in zip(*roots.values()):cs.extend(CardEnc.atmost(list(rr),1,vpool=pool).clauses)
    for row in rows:
        gates=[pool.id() for _ in row]
        for c in set(row):
            last=max(t for t,x in enumerate(row) if x==c);v=[one]*83
            for t in range(last,-1,-1):
                v=[v[-1],*v[:-1]];x,y=v[a],v[b]
                v[a]=gate(gates[t],y,x);v[b]=gate(gates[t],x,y)
                if row[t]==c:
                    v=[-either(-q, -gates[t] if i==0 else gates[t] if i in H else one) for i,q in enumerate(v)]
            cs.extend([[-p,q] for p,q in zip(roots[c],v)])
    return cs
def run(args):
    a,b,rows,heads,prove=args;cs=formula(rows,heads,a,b)
    with Solver(name='glucose4' if prove else 'cadical195',bootstrap_with=cs,with_proof=prove) as s:
        s.conf_budget(30000);status=s.solve_limited()
        res={'slots':[a,b],'status':status,'clauses':len(cs),'conflicts':s.accum_stats()['conflicts']}
        if prove and status is False:
            with tempfile.TemporaryDirectory() as tmp:
                f=Path(tmp)/'formula.cnf';cert=Path(tmp)/'proof.drat';CNF(from_clauses=cs).to_file(str(f))
                cert.write_text('\n'.join(s.get_proof())+'\n',encoding='ascii')
                verify=subprocess.run([str(Path(tempfile.gettempdir())/'eyes1465-drat.exe'),str(f),str(cert)],capture_output=True,check=True)
                assert b's VERIFIED' in verify.stdout
                res.update(verified=True,cnfSHA256=hashlib.sha256(f.read_bytes()).hexdigest(),proofSHA256=hashlib.sha256(cert.read_bytes()).hexdigest())
        return res
if __name__=='__main__':
    raw=(ROOT/'data/corpus.json').read_bytes();rs=json.loads(raw)['full']
    key=json.loads((ROOT/'experiments/stutter_fork_joint_key.json').read_bytes())['key']
    src=json.loads((ROOT/'experiments/guard_crosslag_slots.json').read_bytes())
    # Physical four-window witness provides true positives for the east and west encodings.
    a,b=sorted(key['slots']);heads=key['heads']
    for pos in [[[rs['E1'][1:50],rs['E4'][1:43],rs['E5'][1:43]]],[[rs['W1'][1:50]]]]:
        assert run((a,b,pos[0],heads,False))['status'] is True
    pairs=src['eastReserve']['hits'];east=[r[1:] for r in list(rs.values())[::2]];west=[r[1:] for r in list(rs.values())[1::2]]
    out={'corpusSHA256':hashlib.sha256(raw).hexdigest(),'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'positive':2}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for name,rows in [('east',east),('west',west)]:
            out[name]=list(ex.map(run,[(a,b,rows,heads,True) for a,b in pairs]))
            print(name,[(v['slots'],v['status'],v.get('verified')) for v in out[name]],flush=True)
            pairs=[v['slots'] for v in out[name] if v['status'] is not False]
    (ROOT/'experiments/guard_crosslag_joint.json').write_text(json.dumps(out))
