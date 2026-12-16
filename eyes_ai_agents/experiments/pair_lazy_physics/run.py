import gzip
import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
import pycryptosat
import encoding
import physical

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
def clause_true(clause,v):return any(v[abs(x)]==(x>0) for x in clause)


def supplied(m,rows,chart,windows):
    outcome=physical.check(rows,chart,windows,m['n']);assert not outcome['errors']
    actions=[]
    for a,s,b,t,l in windows:
        left=outcome['histories'][a][s];right=outcome['histories'][b][t];p=[None]*m['n']
        for x,y in zip(left,right):p[x]=y
        actions.append(p)
    values=encoding.assignment(m,chart,actions)
    assert all(clause_true(c,values) for c in m['clauses'])
    return values


def phase(name,rows,windows,n=13,aux=5,limit=180,threads=16,truth=None,tinytruths=None):
    start=time.monotonic();deadline=start+limit;m=encoding.build(rows,windows,n,aux)
    raw=encoding.dimacs(m)
    with gzip.open(HERE/f'{name}.cnf.gz','wb') as f:f.write(raw)
    out=dict(name=name,input_sha256=digest(rows),windows_sha256=digest(windows),n=n,aux=aux,
             budget=limit,threads=threads,variables=m['top'],clauses=len(m['clauses']),cnf_sha256=hashlib.sha256(raw).hexdigest(),
             star_seeds=m['seeds'],star_closure=m['closure'],star_minimal=m['minimal'],
             construction_seconds=time.monotonic()-start,trace=[])
    truevalues=supplied(m,rows,truth,windows) if truth is not None else None
    solver=pycryptosat.Solver(threads=threads)
    bootstrap=time.monotonic()
    for clause in m['clauses']:solver.add_clause(clause)
    out['bootstrap_seconds']=time.monotonic()-bootstrap
    allclauses=m['clauses'][:];status='UNKNOWN_BUDGET';native=0;cuts_total=0
    with (HERE/f'{name}.candidates.jsonl').open('w',encoding='utf-8') as log:
        while time.monotonic()<deadline:
            t=time.monotonic();answer,values=solver.solve(time_limit=max(.001,deadline-t));elapsed=time.monotonic()-t;native+=elapsed
            entry=dict(iteration=len(out['trace']),native_seconds=elapsed,status='SAT' if answer is True else 'UNSAT' if answer is False else 'UNKNOWN')
            out['trace'].append(entry)
            if answer is not True:
                status='NATIVE_UNSAT_UNCERTIFIED' if answer is False else 'UNKNOWN_BUDGET';break
            assert len(values)>m['top'] and all(clause_true(c,values) for c in allclauses)
            chart=[next(s for s,v in enumerate(row) if values[v]) for row in m['q']]
            outcome,proofs=physical.cuts(m,chart,rows,windows)
            entry.update(chart_sha256=digest(chart),cuts=len(proofs))
            modelpath=HERE/f'{name}_{entry["iteration"]:05}.model.json.gz'
            with gzip.open(modelpath,'wt',encoding='utf-8') as f:json.dump(list(values),f)
            entry['model_sha256']=sha(modelpath)
            record=dict(iteration=entry['iteration'],chart=chart,proofs=proofs,model_sha256=entry['model_sha256'])
            log.write(json.dumps(record,separators=(',',':'))+'\n');log.flush()
            if not proofs:
                assert not outcome['errors'];status='FULL_PHYSICAL_KEY';out.update(chart=chart,words=outcome['words']);break
            for proof in proofs:
                clause=proof['clause'];assert not clause_true(clause,values)
                if truevalues is not None:assert clause_true(clause,truevalues)
                if tinytruths is not None:
                    for q in tinytruths:
                        v=encoding.assignment(m,q,[list(range(n)) for _ in windows])
                        assert clause_true(clause,v)
                solver.add_clause(clause);allclauses.append(clause);cuts_total+=1
    out.update(status=status,seconds=time.monotonic()-start,native_seconds=native,cuts=cuts_total,
               candidate_file_sha256=sha(HERE/f'{name}.candidates.jsonl'))
    save(f'{name}.json',out)
    print(name,status,'seconds',round(out['seconds'],3),'calls',len(out['trace']),'candidates',sum(e['status']=='SAT' for e in out['trace']),'cuts',cuts_total,flush=True)
    return out


def tiny():
    rng=random.Random(737);fixtures=[]
    for k in range(12):
        windows=[(0,1,1,1,2)]
        if k<6:
            labels=rng.sample(range(7),7);heads=list(itertools.combinations(range(1,4),2));rows=[]
            inputs=[[rng.randrange(4) for _ in range(6)] for _ in range(2)];inputs[1][1:3]=inputs[0][1:3]
            for word in inputs:
                state=list(range(4));row=[]
                for op in word:
                    if op==3:c=labels[6]
                    else:
                        i,j=heads[op];c=labels[list(itertools.combinations(range(4),2)).index(tuple(sorted((state[i],state[j]))))]
                        state[0],state[i],state[j]=state[i],state[j],state[0]
                    row.append(c)
                rows.append(row)
        else:rows=[[rng.randrange(7) for _ in range(6)] for _ in range(2)]
        truths=[]
        for q in itertools.permutations(range(7)):
            if not physical.check(rows,q,windows,4)['errors']:truths.append(q)
        receipt=phase(f'tiny{k:02}',rows,windows,4,1,10,1,tinytruths=truths)
        assert receipt['status'] in ('FULL_PHYSICAL_KEY','NATIVE_UNSAT_UNCERTIFIED')
        assert bool(truths)==(receipt['status']=='FULL_PHYSICAL_KEY')
        fixtures.append(dict(rows=rows,windows=windows,feasible_charts=len(truths),receipt=receipt))
    return fixtures


def main():
    assert not (HERE/'result.json').exists(),'existing frozen result; do not repeat'
    started=time.monotonic();sourcepath=ROOT/'experiments/two_read_pivot/mechanics.py'
    spec=importlib.util.spec_from_file_location('frozen_source',sourcepath);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    corpuspath=ROOT/'data/corpus.json';full=json.loads(corpuspath.read_bytes())['full'];rows=[full[x] for x in NAMES]
    assert sum(map(len,rows))==1036
    paths=[corpuspath,sourcepath,HERE/'PLAN.md',HERE/'encoding.py',HERE/'physical.py',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in paths};fixtures=tiny()
    sources=[module.source(737000+i,list(map(len,rows))) for i in range(2)];save('sources.json',sources)
    known=[]
    for s in sources:
        m=encoding.build(s['rows'],WINDOWS);v=supplied(m,s['rows'],s['chart'],WINDOWS)
        known.append(dict(key_sha256=digest(s['chart']),clauses=len(m['clauses']),variables=m['top'],
                          star_seeds=len(m['seeds']),star_closure=len(m['closure']),star_minimal=len(m['minimal']),cnf_sha256=hashlib.sha256(encoding.dimacs(m)).hexdigest()))
    save('preflight.json',dict(hashes=hashes,tiny=fixtures,supplied=known,sources_sha256=sha(HERE/'sources.json')))
    out=dict(hashes=hashes,phases=[],complete=False,actual_unrun=True);save('result.json',out)
    for i,s in enumerate(sources):
        receipt=phase(f'source{i}',s['rows'],WINDOWS,truth=s['chart']);out['phases'].append(receipt);save('result.json',out)
        if receipt['status']!='FULL_PHYSICAL_KEY':out['stop']='unknown source recovery gate failed';break
    else:
        out['actual_unrun']=False;out['phases'].append(phase('actual',rows,WINDOWS));out['stop']='frozen phases completed'
    out.update(complete=True,seconds=time.monotonic()-started);save('result.json',out)


if __name__=='__main__':main()
