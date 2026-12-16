import collections,itertools,json,time
from pysat.solvers import Solver
import prior_core
from encode import HERE,ROOT,build,values,write,sha,verify_clauses,nested,witness
from oracle import encrypt,literal_decode,physical_model

def assignment(model,n):
    found={abs(v):v>0 for v in model};assert all(v in found for v in range(1,n+1))
    return bytearray([0]+[found[v]for v in range(1,n+1)])
def possible(words,prefix):
    alive={tuple(range(len(words)))};seen=set()
    for t,c in enumerate(prefix):
        nxt=set()
        for previous in alive:
            budget=int(t>0 and c not in seen)
            for size in range(max(1,len(previous)-budget),len(previous)+1):
                for kept in itertools.combinations(previous,size):
                    if len({words[i][t]for i in kept})==1:nxt.add(kept)
        alive=nxt;seen.add(c)
    return bool(alive)

def finite_witnesses():
    root=ROOT/'experiments/naugam_prefix_core';data=json.loads((root/'result.json').read_bytes());count=0
    def step(a,h,d,s):
        a=a.copy();q=(h+d)%len(a);a[h],a[q]=a[q],a[h];return a[-s:]+a[:-s]if s else a
    for rec in data['cases']:
        n,d,s,k,key,first=(rec[x]for x in ['n','d','s','k','key','first']);headers={key[h]for h in first}
        def dfs(states,prefix,words):
            nonlocal count
            common=set.intersection(*[{state[h]for h in range(k)}for state in states])-headers
            for c in sorted(common):
                hs=[state.index(c)for state in states];word=[w+[h]for w,h in zip(words,hs)];trace=prefix+[c]
                aux=witness(word,trace);previous=set(range(len(first)));seen=set()
                for t,record in enumerate(aux):
                    current=set(record['alive']);assert current and current<=previous
                    assert record['deaths']==sorted(previous-current)
                    assert len(previous-current)<=int(t>0 and trace[t]not in seen)
                    assert all(word[i][t]==record['main']for i in current)
                    previous=current;seen.add(trace[t])
                count+=1
                if len(trace)<5:dfs([step(a,h,d,s)for a,h in zip(states,hs)],trace,word)
        dfs([step(key,h,d,s)for h in first],[],[[]for _ in first])
    assert count==267220
    return count

def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter()
    oldpath=ROOT/'experiments/naugam_opening_s10/preflight.json';old=json.loads(oldpath.read_bytes())
    fixtures=[r['fixture']for r in old['cases']]
    for param,words,expected in [([7,0,3,3],[[i,2,2,1,1,0]for i in range(3)],[6,3,6,3,6]),
                                 ([7,6,4,3],[[0,0,1,0,1,0],[1,0,0,0,0,0],[2,0,0,0,0,0]],[3,6,3,6,3])]:
        key=list(range(7));rows=encrypt(words,key,param);assert all(row[1:]==expected for row in rows)
        fixtures.append(dict(parameter=param,key=key,words=words,rows=rows))
    reports=[];total=0
    for i,case in enumerate(fixtures):
        tag='tiny'+str(i);c,z=build(case['rows'],case['parameter']);before,bz=prior_core.build(case['rows'],case['parameter'])
        assert c.clauses[:len(before.clauses)]==before.clauses
        for field in ['root','heads','edges','paths','states','opening_groups','majority_channels']:assert z[field]==bz[field]
        assert z['operations'][:len(bz['operations'])]==bz['operations'];write(tag,c,z)
        if 'key'in case:
            t=values(z,case['key'],case['words']);verify_clauses(c.clauses,t);physical_model(z,t);(HERE/(tag+'_known.bin')).write_bytes(t)
        expected=[]
        for key in itertools.permutations(range(case['parameter'][0])):
            total+=1
            if literal_decode(case['rows'],key,case['parameter'])is not None:expected.append(list(key))
        found=[]
        with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
            while solver.solve():
                t=assignment(solver.get_model(),z['variables']);verify_clauses(c.clauses,t);found.append(physical_model(z,t)['key'])
                solver.add_clause([-v if t[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
        reports.append(dict(tag=tag,fixture=case,valid_keys=expected,variables=z['variables'],clauses=z['clauses'],
            prior_clauses=z['prior_clauses'],cores=[dict(panels=b['panels'],prefix=b['prefix'])for b in z['cores']]))
        print('TINY',tag,'keys',len(found),'cores',len(z['cores']),flush=True)
    assert total==31440
    # Every binary m3/L3 input array, including inconsistent rotating majorities.
    c=prior_core.fixed_core.Circuit();heads=[[[c.var()for _ in range(2)]for _ in range(3)]for _ in range(3)]
    for step in heads:
        for vector in step:c.exactly_one(vector)
    nested(c,heads,[10,11,10]);pure=[]
    with Solver(name='cadical195',bootstrap_with=c.clauses)as solver:
        for flat in itertools.product(range(2),repeat=9):
            words=[list(flat[i*3:(i+1)*3])for i in range(3)]
            sat=solver.solve(assumptions=[heads[t][i][words[i][t]]for t in range(3)for i in range(3)])
            assert sat==possible(words,[10,11,10]);pure.append(dict(words=words,satisfiable=sat))
        bad=[[0,0,0],[0,0,1],[0,1,0]];assert not possible(bad,[10,11,10])
    witnesses=json.loads((ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json').read_bytes())['witnesses']
    for rec in witnesses:
        words=[w[:3]for w in rec['words']];rows=encrypt(words,rec['key'],rec['parameter']);c,z=build(rows,rec['parameter'])
        t=values(z,rec['key'],words);verify_clauses(c.clauses,t);physical_model(z,t)
    count=finite_witnesses();assert time.perf_counter()-start<180
    paths=[HERE/name for name in ['PLAN.md','fixed_core.py','base_oracle.py','prior_core.py','prior_oracle.py','encode.py','oracle.py','preflight.py']]
    paths+=list(HERE.glob('tiny*.cnf'))+list(HERE.glob('tiny*_schema.json'))+[oldpath,ROOT/'experiments/naugam_prefix_core/result.json',ROOT/'experiments/naugam_third_head_bound/opening_witnesses.json']
    (HERE/'preflight.json').write_text(json.dumps(dict(status='PASS',cases=reports,root_permutations=total,pure_nested=pure,
        finite_witness_cases=count,prefix_witnesses=10,rotating_majority_rejected=True,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in paths}),indent=2)+'\n')
if __name__=='__main__':main()
