import itertools,json,time
from pysat.solvers import Solver
import nested_core
from encode import HERE,ROOT,sha,build,values,write,verify_clauses,additions
from oracle import physical_model,encrypt

def stationary(rows,key,param):
    n,d,s,k=param;result=[]
    for row in rows:
        origin=list(key);word=[]
        for t,code in enumerate(row):
            pos=origin.index(code);h=(pos+t*s)%n
            if h>=k:return None
            word.append(h);q=(pos+d)%n;origin[pos],origin[q]=origin[q],origin[pos]
        result.append(word)
    return result

def maximal(words,prefix):
    states={tuple(range(len(words)))};seen=set()
    for t,code in enumerate(prefix):
        nxt=set();budget=int(t>0 and code not in seen)
        for current in states:
            for head in {words[i][t]for i in current}:
                kept=tuple(i for i in current if words[i][t]==head)
                if len(current)-len(kept)<=budget:nxt.add(kept)
        states=nxt;seen.add(code)
    return bool(states)

def truth(model,n):
    m={abs(v):v>0 for v in model};assert len(m)>=n
    return bytearray([0]+[m[v]for v in range(1,n+1)])

def pure():
    c=nested_core.prior_core.fixed_core.Circuit();heads=[[[c.var()for _ in range(2)]for _ in range(3)]for _ in range(3)]
    for step in heads:
        for vector in step:c.exactly_one(vector)
    prefix=[10,11,10];steps=nested_core.nested(c,heads,prefix)
    z=dict(cores=[dict(panels=[0,1,2],prefix=prefix,steps=steps)],heads=[h for step in heads for h in step],paths=[[0]+[t*3+i for t in range(3)]for i in range(3)])
    new=c.clauses+additions(z);rows=[]
    with Solver(name='cadical195',bootstrap_with=c.clauses)as old,Solver(name='cadical195',bootstrap_with=new)as solver:
        for flat in itertools.product(range(2),repeat=9):
            words=[list(flat[3*i:3*i+3])for i in range(3)];assume=[heads[t][i][words[i][t]]for t in range(3)for i in range(3)]
            a=old.solve(assumptions=assume);b=solver.solve(assumptions=assume);assert b==maximal(words,prefix)and(not b or a)
            rows.append(dict(words=words,optional=a,maximal=b))
    example=next(r for r in rows if r['words']==[[0,0,0],[0,0,0],[0,0,1]])
    assert example['optional']and not example['maximal']
    return rows

def main():
    start=time.perf_counter();assert not(HERE/'preflight.json').exists()
    oldpath=ROOT/'experiments/naugam_core_s13/preflight.json';old=json.loads(oldpath.read_bytes());records=[];total=0
    for rec in old['cases']:
        fixture=rec['fixture'];c,z=build(fixture['rows'],fixture['parameter']);tag=rec['tag'];write(tag,c,z)
        expected=[]
        for key in itertools.permutations(range(fixture['parameter'][0])):
            total+=1;words=stationary(fixture['rows'],key,fixture['parameter'])
            if words is not None:
                expected.append(list(key));t=values(z,key,words);verify_clauses(c.clauses,t);physical_model(z,t)
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=truth(solver.get_model(),z['variables']);verify_clauses(c.clauses,t);found.append(physical_model(z,t)['key'])
                solver.add_clause([-v if t[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected==rec['valid_keys']
        records.append(dict(tag=tag,valid_keys=expected,added_clauses=z['maximal_added_clauses'],fixture=fixture))
        print('TINY',tag,len(expected),'keys',z['maximal_added_clauses'],'new clauses',flush=True)
    assert total==31440
    arrays=pure();wpath=ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json'
    for rec in json.loads(wpath.read_bytes())['witnesses']:
        words=[w[:3]for w in rec['words']]
        rows=encrypt(words,rec['key'],rec['parameter']);c,z=build(rows,rec['parameter']);t=values(z,rec['key'],words);verify_clauses(c.clauses,t);physical_model(z,t)
    paths=[HERE/name for name in ['PLAN.md','preflight.py','encode.py','oracle.py','nested_core.py','nested_oracle.py','fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py']]+[oldpath,wpath]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))
    report=dict(status='PASS',root_permutations=total,cases=records,pure=arrays,known83_openings=10,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    (HERE/'preflight.json').write_text(json.dumps(report,indent=2)+'\n');print('PREFLIGHT PASS',report['seconds'],flush=True)
if __name__=='__main__':main()
