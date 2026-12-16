import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
VERIFIER=ROOT/'experiments/rank_routed_certificate/audit.py'
spec=importlib.util.spec_from_file_location('independent_rank_proof',VERIFIER); V=importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
WORDS=V.A.WORDS; NAMES=V.A.NAMES
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def system(rows):
    names=[['initial',c] for c in range(83)]+[['post',p,t] for p,row in enumerate(rows) for t in range(len(row))]
    post={tuple(v[1:]):j for j,v in enumerate(names) if v[0]=='post'}; equations=[]
    def before(p,t):
        previous=[j for j in range(t) if rows[p][j]==rows[p][t]]
        return post[p,previous[-1]] if previous else rows[p][t]
    def add(indices,rhs,kind,coordinates):
        counts=Counter(indices); equations.append(dict(variables=sorted(v for v,n in counts.items() if n%2),rhs=rhs,kind=kind,coordinates=coordinates))
    for w,(a,s,b,t,l) in enumerate(WORDS):
        for k in range(1,l):
            add([before(a,s+k),before(b,t+k)],0,'equal_before',[w,a,s+k,b,t+k])
            add([post[a,s+k],post[b,t+k]],0,'equal_after',[w,a,s+k,b,t+k])
    model=dict(variables=names,equations=equations); ints=V.integers(rows,WORDS,model)
    for j,e in enumerate(ints): add([v for v,c in e['coefficients'] if c%2],e['rhs']%2,'integer_mod2',[j])
    return model,ints

def native(s,ints,r):
    if r is None: return
    assert r['system_sha256']==digest(dict(model=s,integers=ints)) and r['workers']==16 and r['seed']==664 and r['time_cap']==60 and r['hints']==0
    if r['status'] in ('OPTIMAL','FEASIBLE'):
        bits=r['assignment']; assert len(bits)==len(s['variables']) and all(v in (0,1) for v in bits)
        assert digest(bits)==r['assignment_freeze_sha256']
        assert all(sum(bits[v] for v in e['variables'])%2==e['rhs'] for e in s['equations'])
        assert all(sum(c*bits[v] for v,c in e['coefficients'])==e['rhs'] for e in ints)
    else: assert r['status'] in ('UNKNOWN','INFEASIBLE') and 'assignment' not in r

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    sources=json.loads((ROOT/'experiments/affine_rank_routing/result.json').read_bytes())['controls']
    assert [c['id'] for c in result['controls']]==[s['id'] for s in sources]
    for s,c in zip(sources,result['controls']):
        model,ints=system(s['rows']); V.verify(model,ints,c['proof'],s['truth'])
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; rows=[full[n] for n in NAMES]; assert sum(map(len,rows))==1036
    model,ints=system(rows); assert model==result['model'] and json.loads(json.dumps(ints))==result['integers']
    assert {e['kind'] for e in model['equations']}=={'equal_before','equal_after','integer_mod2'}
    final=V.verify(model,ints,result['proof']); status=result['proof']['status']
    if status=='UNSAT': assert result['native_control'] is None and result['native_target'] is None and not result['gate_pass']
    else:
        sm,si=system(sources[0]['rows']); native(sm,si,result['native_control']); native(model,ints,result['native_target'])
        assert result['gate_pass']==('assignment' in result['native_control'])
    kinds=Counter(s['kind'] for s in result['proof']['steps'])
    report=dict(status='PASS',recognizer_status=status,independently_certified_unsat=status=='UNSAT',
                scope='raw0 shared membership threeprimary trimmed words no routing equations',
                variables=len(model['variables']),original_xors=len(model['equations']),integer_equalities=len(ints),
                proof_aliases=dict(kinds),rounds=result['proof']['rounds'],final_contradiction=final,
                exposed_positive_trajectories=len(sources),native_solver_used=result['native_target'] is not None,
                no_physical_key_or_plaintext=True,receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                independent_verifier_sha256=hashlib.sha256(VERIFIER.read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report))

if __name__=='__main__': main()
