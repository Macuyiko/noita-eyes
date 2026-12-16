import gzip
import hashlib
import importlib.util
import itertools
import json
import time
from pathlib import Path
import pycryptosat
import base
import replay
from circuit import Circuit

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
WINDOWS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
def sat(c,v):return any(v[abs(x)]==(x>0) for x in c)


def dump_cnf(name,top,clauses):
    blob=('p cnf '+str(top)+' '+str(len(clauses))+'\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)).encode()
    with gzip.open(HERE/name,'wb') as f:f.write(blob)
    return hashlib.sha256(blob).hexdigest()


def supplied(m,rows,q,windows):
    result=replay.check(rows,q,windows,m['n']);assert not result['errors'];actions=[]
    for a,s,b,t,l in windows:
        left,right=result['histories'][a][s],result['histories'][b][t];p=[None]*m['n']
        for x,y in zip(left,right):p[x]=y
        actions.append(p)
    v=base.assignment(m,q,actions);assert all(sat(c,v) for c in m['clauses']);return v


def transition_oracles():
    n=4;pairs=list(itertools.combinations(range(n),2));total=7
    bits=[[1+c*n+x for x in range(n)] for c in range(total)];normal=[1+total*n+c for c in range(total)]
    m=dict(n=n,top=total*n+total,bits=bits,normal=normal)
    units=[]
    for c in range(total):
        units.append([normal[c] if c<6 else -normal[c]])
        for x in range(n):units.append([bits[c][x] if c<6 and x in pairs[c] else -bits[c][x]])
    counts=dict(legal=0,illegal=0,wrong_next_unsat=0)
    for initial in itertools.permutations(range(n)):
        for c in range(total):
            circuit=Circuit(m,[[c]],[],initial=list(initial));circuit.extend([1]);solver=pycryptosat.Solver(threads=1)
            for clause in units+circuit.clauses:solver.add_clause(clause)
            got,values=solver.solve(time_limit=2)
            expected=c==6 or initial[0] not in pairs[c]
            assert got is expected
            if expected:
                counts['legal']+=1;after=list(initial)
                if c<6:
                    i,j=sorted(initial.index(x) for x in pairs[c]);after[0],after[i],after[j]=initial[i],initial[j],initial[0]
                actual=[next(x for x,v in enumerate(row) if values[v]) for row in circuit.heads[0][-1]]
                assert actual==after
                wrong=circuit.heads[0][-1][0][(after[0]+1)%n]
                assert solver.solve(assumptions=[wrong],time_limit=2)[0] is False;counts['wrong_next_unsat']+=1
            else:counts['illegal']+=1
    save('transition_oracles.json',counts);print('transition oracles',counts,flush=True);return counts


def phase(name,rows,windows,n=13,aux=5,limit=180,threads=16,truth=None,tinytruths=None):
    start=time.monotonic();deadline=start+limit;m=base.build(rows,windows,n,aux);circuit=Circuit(m,rows,windows)
    clauses=m['clauses']+circuit.clauses;baselen=len(clauses)
    basehash=dump_cnf(name+'.base.cnf.gz',circuit.top,clauses)
    solver=pycryptosat.Solver(threads=threads);boot=time.monotonic()
    for clause in clauses:solver.add_clause(clause)
    boot=time.monotonic()-boot
    truebase=supplied(m,rows,truth,windows) if truth is not None else None
    out=dict(name=name,n=n,aux=aux,budget=limit,threads=threads,input_sha256=digest(rows),windows_sha256=digest(windows),
             base_cnf_sha256=basehash,base_variables=circuit.top,base_clauses=baselen,
             construction_bootstrap_seconds=time.monotonic()-start,bootstrap_seconds=boot,trace=[])
    status='UNKNOWN_BUDGET';native=0;chunks=[]
    with (HERE/f'{name}.candidates.jsonl').open('w',encoding='utf-8') as log:
        while time.monotonic()<deadline:
            t=time.monotonic();answer,values=solver.solve(time_limit=max(.001,deadline-t));elapsed=time.monotonic()-t;native+=elapsed
            entry=dict(iteration=len(out['trace']),native_seconds=elapsed,status='SAT' if answer is True else 'UNSAT' if answer is False else 'UNKNOWN',
                       depths=circuit.depths(),variables=circuit.top,clauses=len(clauses),linked_cells=len(circuit.links))
            out['trace'].append(entry)
            if answer is not True:status='NATIVE_UNSAT_UNCERTIFIED' if answer is False else 'UNKNOWN_BUDGET';break
            assert len(values)==circuit.top+1 and all(sat(clause,values) for clause in clauses)
            q=[next(s for s,v in enumerate(row) if values[v]) for row in m['q']]
            outcome=replay.check(rows,q,windows,n);entry['chart_sha256']=digest(q)
            modelpath=HERE/f'{name}_{entry["iteration"]:04}.model.json.gz'
            with gzip.open(modelpath,'wt',encoding='utf-8') as f:json.dump(list(values),f)
            entry['model_sha256']=sha(modelpath)
            record=dict(iteration=entry['iteration'],chart=q,errors=outcome['errors'],model_sha256=entry['model_sha256'])
            if not outcome['errors']:
                status='FULL_PHYSICAL_KEY';out.update(chart=q,words=outcome['words']);log.write(json.dumps(record)+'\n');log.flush();break
            depths=circuit.depths()
            for error in outcome['errors']:
                if error['kind']=='prefix':
                    p=error['panel'];assert error['end']>=depths[p];depths[p]=max(depths[p],error['end']+1)
                else:
                    a,s,b,t,l=windows[error['window']];k=error['offset']
                    depths[a]=max(depths[a],s+k+1);depths[b]=max(depths[b],t+k+1)
            extra,events=circuit.extend(depths);assert extra
            chunkname=f'{name}.chunk{len(chunks):03}.cnf.gz';chunkhash=dump_cnf(chunkname,circuit.top,extra)
            chunk=dict(name=chunkname,cnf_sha256=chunkhash,variables=circuit.top,clauses=len(extra),events=events,depths=depths,linked_cells=len(circuit.links))
            chunks.append(chunk);record.update(requested_depths=depths,chunk=len(chunks)-1)
            if truebase is not None:
                v=circuit.assignment(truebase,truth);assert all(sat(clause,v) for clause in extra)
            if tinytruths is not None:
                for qtrue in tinytruths:
                    v=circuit.assignment(supplied(m,rows,qtrue,windows),qtrue);assert all(sat(clause,v) for clause in extra)
                # Exact rejected-chart test on the tiny circuit, not a full fit hint.
                check=pycryptosat.Solver(threads=1)
                for clause in clauses+extra:check.add_clause(clause)
                assert check.solve(assumptions=[m['q'][c][s] for c,s in enumerate(q)],time_limit=2)[0] is False
            for clause in extra:solver.add_clause(clause)
            clauses.extend(extra);log.write(json.dumps(record,separators=(',',':'))+'\n');log.flush()
            print(name,'refine',entry['iteration'],'depths',depths,'vars',circuit.top,'clauses',len(clauses),flush=True)
    out.update(status=status,seconds=time.monotonic()-start,native_seconds=native,chunks=chunks,
               final_depths=circuit.depths(),final_variables=circuit.top,final_clauses=len(clauses),
               linked_cells=len(circuit.links),constant=circuit.true,candidate_file_sha256=sha(HERE/f'{name}.candidates.jsonl'))
    save(name+'.json',out)
    print(name,status,'seconds',round(out['seconds'],3),'calls',len(out['trace']),'prefixes',circuit.depths(),flush=True);return out


def main():
    assert not (HERE/'result.json').exists(),'existing result; no repeat'
    started=time.monotonic();oldpath=ROOT/'experiments/pair_lazy_physics/preflight.json';old=json.loads(oldpath.read_bytes())
    sourcespath=ROOT/'experiments/pair_lazy_physics/sources.json';oldsources=json.loads(sourcespath.read_bytes())
    sourcecode=ROOT/'experiments/two_read_pivot/mechanics.py'
    spec=importlib.util.spec_from_file_location('source_recipe',sourcecode);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    corpuspath=ROOT/'data/corpus.json';full=json.loads(corpuspath.read_bytes())['full'];rows=[full[x] for x in NAMES];assert sum(map(len,rows))==1036
    fresh=module.source(738000,list(map(len,rows)));sources=[oldsources[0],oldsources[1],fresh];save('sources.json',sources)
    paths=[corpuspath,oldpath,sourcespath,sourcecode,HERE/'PLAN.md',HERE/'base.py',HERE/'replay.py',HERE/'circuit.py',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
    transitions=transition_oracles();fixtures=[]
    for i,item in enumerate(old['tiny']):
        tinyrows=item['rows'];windows=item['windows'];truths=[]
        for q in itertools.permutations(range(7)):
            if not replay.check(tinyrows,q,windows,4)['errors']:truths.append(q)
        receipt=phase(f'tiny{i:02}',tinyrows,windows,4,1,10,1,tinytruths=truths)
        assert receipt['status'] in ('FULL_PHYSICAL_KEY','NATIVE_UNSAT_UNCERTIFIED')
        assert bool(truths)==(receipt['status']=='FULL_PHYSICAL_KEY')
        fixtures.append(dict(rows=tinyrows,windows=windows,feasible_charts=len(truths),receipt=receipt))
    known=[]
    for i,s in enumerate(sources):
        m=base.build(s['rows'],WINDOWS);circuit=Circuit(m,s['rows'],WINDOWS);circuit.extend(list(map(len,s['rows'])))
        v=circuit.assignment(supplied(m,s['rows'],s['chart'],WINDOWS),s['chart'])
        assert all(sat(clause,v) for clause in m['clauses']+circuit.clauses)
        name=f'known{i}.cnf.gz';h=dump_cnf(name,circuit.top,m['clauses']+circuit.clauses)
        known.append(dict(source=i,key_sha256=digest(s['chart']),variables=circuit.top,clauses=len(m['clauses'])+len(circuit.clauses),
                          cnf_sha256=h,events=circuit.events,constant=circuit.true))
        print('full known',i,'PASS',circuit.top,len(m['clauses'])+len(circuit.clauses),flush=True)
    save('preflight.json',dict(hashes=hashes,transitions=transitions,tiny=fixtures,known=known,sources_sha256=sha(HERE/'sources.json')))
    out=dict(hashes=hashes,phases=[],complete=False,actual_unrun=True);save('result.json',out)
    for name,s in [('paired',sources[0]),('fresh',fresh)]:
        receipt=phase(name,s['rows'],WINDOWS,truth=s['chart']);out['phases'].append(receipt);save('result.json',out)
        if receipt['status']!='FULL_PHYSICAL_KEY':out['stop']='unknown source recovery gate failed';break
    else:
        out['actual_unrun']=False;out['phases'].append(phase('actual',rows,WINDOWS));out['stop']='frozen phases completed'
    out.update(complete=True,seconds=time.monotonic()-started);save('result.json',out)


if __name__=='__main__':main()
