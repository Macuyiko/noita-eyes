from concurrent.futures import ThreadPoolExecutor
import gzip,hashlib,importlib.util,itertools,json,subprocess,sys,time
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PREV=ROOT/'experiments/triple_action_cnf'
sys.path.insert(0,str(PREV))
spec=importlib.util.spec_from_file_location('h5_independent_regenerator',PREV/'proof_audit.py');regen=importlib.util.module_from_spec(spec);spec.loader.exec_module(regen)
CHECKER=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def masks(n):return [sum(1<<x for x in t) for t in itertools.combinations(range(n),3)]
def image(m,p):return sum(1<<p[x] for x in range(len(p)) if m>>x&1)
def physical(rows):
    trace={}
    for n,row in rows.items():
        board=[-1]+list(range(83));trace[n]=[]
        for c in row:
            old=board.index(-1);new=board.index(c);trace[n].append([old,new]);board[old],board[new]=board[new],board[old]
    return trace
def cardtype(p):
    unseen=set(range(len(p)));out=[]
    while unseen:
        start=min(unseen);x=start;length=0
        while x in unseen:unseen.remove(x);x=p[x];length+=1
        assert x==start;out.append(length)
    return sorted(out)
def gauge(cases):
    expected=set()
    for size in (3,4):
        for support in itertools.combinations(range(9),size):
            for tail in itertools.permutations(support[1:]):
                cyc=(support[0],)+tail;p=list(range(9))
                for a,b in zip(cyc,cyc[1:]+cyc[:1]):p[a]=b
                expected.add(tuple(p))
    assert len(expected)==924
    coverage=set()
    for p in cases:
        orbit=set()
        for left in itertools.permutations(range(3)):
            for right in itertools.permutations(range(3,9)):
                h=left+right;q=[None]*9
                for x in range(9):q[h[x]]=h[p[x]]
                orbit.add(tuple(q))
        assert not coverage.intersection(orbit);coverage.update(orbit)
    assert coverage==expected
    return len(coverage)
def witness(maps,w):
    chart=w['chart'];assert chart[0]==7 and sorted(chart)==sorted(masks(9))
    for m,p in zip(maps,w['actions']):
        assert sorted(p)==list(range(9))
        assert all(image(chart[x],p)==chart[y] for x,y in m.items())
def tiny():
    n=4;ms=masks(n);count=len(ms);records=0;accepted=0
    maps=[{0:1,1:0},{1:2,3:0}]
    for last in itertools.permutations(range(n)):
        top,clauses,counters=regen.regenerate(n,maps,last)
        for tail in itertools.permutations(ms[1:]):
            chart=[ms[0]]+list(tail)
            for action in itertools.permutations(range(n)):
                values=[False]*(top+1)
                for x,mask in enumerate(chart):
                    values[1+x*count+ms.index(mask)]=True
                    for c in range(n):values[1+count*count+x*n+c]=bool(mask>>c&1)
                for a,b in enumerate(action):values[1+count*count+count*n+a*n+b]=True
                for v,prefix in counters:values[v]=any(values[x] for x in prefix)
                got=all(any(values[abs(l)]==(l>0) for l in clause) for clause in clauses)
                expected=all(image(chart[x],p)==chart[y] for m,p in zip(maps,(action,last)) for x,y in m.items())
                assert got==expected;records+=1;accepted+=got
    assert records==3456 and accepted>0
    return dict(cases=records,accepted=accepted)
def verify_proof(rec):
    name=rec['name'];path=HERE/(name+'.cnf');raw=gzip.open(HERE/(name+'.cnf.gz'),'rb').read();path.write_bytes(raw)
    assert sha(HERE/(name+'.drup'))==rec['proof_sha256'];begin=time.monotonic()
    try:
        proc=subprocess.run([str(CHECKER),str(path),str(HERE/(name+'.drup'))],capture_output=True,text=True,timeout=60)
        output=proc.stdout+proc.stderr;(HERE/(name+'.proof.log')).write_text(output)
        passed=proc.returncode==0 and 's VERIFIED' in output
        status='CHECKED_UNSAT' if passed else 'PROOF_CHECK_FAILED'
        out=dict(name=name,status=status,exit_code=proc.returncode,seconds=time.monotonic()-begin,log_sha256=sha(HERE/(name+'.proof.log')))
    except subprocess.TimeoutExpired:out=dict(name=name,status='UNKNOWN_PROOF_TIMEOUT',seconds=time.monotonic()-begin)
    print(name,out['status'],round(out['seconds'],3),flush=True);return out
def main():
    result=json.loads((HERE/'result.json').read_bytes());inputs=json.loads((HERE/'inputs.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    trace=physical(rows);actual=[]
    for a,s,e,b,t in inputs['windows']:
        m={}
        for k in range(e-s):
            for x,y in zip(trace[a][s+k],trace[b][t+k]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);actual.append(m)
    assert actual==[{int(k):v for k,v in m.items()} for m in inputs['actual']]
    coverage=gauge(inputs['cases']);small=tiny()
    # Stutter cycle-type restriction is carried from N723's separately audited
    # complete inventory. Bind exact map and independently check its signature.
    old=json.loads((ROOT/'experiments/moving_triple_cycle_types/result.json').read_bytes())
    prior=old['phases'][0]['result'];assert actual[-1]=={int(k):v for k,v in prior['maps'][-1].items()}
    assert prior['records'][-1]['allowed']==[[1,1,1,1,1,1,3],[1,1,1,1,1,4]]
    stutter=actual[-1];assert sum(x==y for x,y in stutter.items())==10 and len(stutter)==14
    # Post-search diagnostic, without fitting: H5 genuinely rejects the old
    # H1/H3/stutter chart. This establishes non-redundancy, not causal attribution
    # of any newly certified UNSAT branch to H5.
    oldmodel=ROOT/'experiments/incremental_triple_words/actual_case007_t32_ctx1.model.json'
    signed=set(json.loads(oldmodel.read_bytes()));ms=masks(9)
    oldchart=[ms[next(t for t in range(84) if 1+x*84+t in signed)] for x in range(84)]
    old_profile=[]
    for m in actual:
        edges=sorted(m.items())
        lhs=Counter(tuple((oldchart[x]>>c)&1 for x,y in edges) for c in range(9))
        rhs=Counter(tuple((oldchart[y]>>c)&1 for x,y in edges) for c in range(9))
        mismatches=[dict(pattern=list(p),source_cards=lhs[p],target_cards=rhs[p]) for p in sorted(lhs.keys()|rhs.keys()) if lhs[p]!=rhs[p]]
        old_profile.append(dict(extends=not mismatches,mismatches=mismatches))
    assert [r['extends'] for r in old_profile]==[True,True,False,True]
    for src,rec in zip(inputs['sources'],result['sources']):
        maps=[{int(k):v for k,v in m.items()} for m in src['maps']]
        witness(maps,src);witness(maps,rec['witness'])
    for rec in result['sources']+result['actual']:
        maps=actual if rec['name'].startswith('actual') else [{int(k):v for k,v in m.items()} for m in inputs['sources'][int(rec['name'][-1])]['maps']]
        raw=gzip.open(HERE/(rec['name']+'.cnf.gz'),'rb').read();assert hashlib.sha256(raw).hexdigest()==rec['cnf_sha256']
        top,clauses=regen.parse(raw);expected,formula,_=regen.regenerate(9,maps,rec['last'])
        assert top==expected==rec['variables'] and clauses==formula and len(clauses)==rec['clauses']
        if rec['status']=='SAT':
            signed=set(json.loads((HERE/(rec['name']+'.model.json')).read_bytes()))
            assert sha(HERE/(rec['name']+'.model.json'))==rec['model_sha256']
            assert all(any(l in signed for l in c) for c in clauses)
            witness(maps,rec['witness'])
    with ThreadPoolExecutor(max_workers=4) as pool:
        proofs=list(pool.map(verify_proof,[r for r in result['actual'] if r['status']=='UNSAT_UNCERTIFIED']))
    # Checker acceptance and false-empty-clause rejection sanity checks.
    for tag,cnf,proof,expected in [('valid','p cnf 1 2\n1 0\n-1 0\n','0\n',True),('invalid','p cnf 1 1\n1 0\n','0\n',False)]:
        (HERE/(tag+'.cnf')).write_text(cnf);(HERE/(tag+'.drup')).write_text(proof)
        p=subprocess.run([str(CHECKER),str(HERE/(tag+'.cnf')),str(HERE/(tag+'.drup'))],capture_output=True,text=True,timeout=10)
        assert ('s VERIFIED' in p.stdout+p.stderr)==expected
    out=dict(passed=all(p['status']=='CHECKED_UNSAT' for p in proofs),proofs=proofs,tiny=small,canonical_actions_covered=coverage,
             old_chart_profiles=old_profile,
             actual_unresolved=[r['name'] for r in result['actual'] if r['status']=='UNKNOWN'],
             hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [HERE/'check.py',HERE/'result.json',HERE/'inputs.json',CHECKER,PREV/'proof_audit.py',ROOT/'experiments/moving_triple_cycle_types/result.json',oldmodel]})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
