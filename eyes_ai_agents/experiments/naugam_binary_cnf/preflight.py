"""Exhaustive small physical keys and full supplied-key clause validation."""
import itertools,json,time
from pathlib import Path
from pysat.solvers import Solver
import encode as E
HERE=E.HERE;ROOT=E.ROOT
OLD=E.module('independent_old_physics',ROOT/'experiments/naugam_incremental_cnf/audit.py')
def check_stream(path,truth):
    count=0
    with path.open()as f:
        for line in f:
            if line.startswith(('c','p')):continue
            clause=list(map(int,line.split()));assert clause[-1]==0
            assert any(bool(truth[abs(lit)])==(lit>0)for lit in clause[:-1]);count+=1
    return count
def arithmetic():
    cases=0;gatechecks=0
    for kind,arity in [('and',3),('xor',2),('mux',3)]:
        c=E.Circuit();a=[c.new()for _ in range(arity)];z=c.and_(*a)if kind=='and'else c.xor(*a)if kind=='xor'else c.mux(*a)
        for values in itertools.product([False,True],repeat=arity):
            expected=all(values)if kind=='and'else values[0]^values[1]if kind=='xor'else values[1]if values[0]else values[2]
            for output in [False,True]:
                truth=bytearray(c.variables+1);truth[1]=1
                for var,v in zip(a,values):truth[var]=v
                truth[z]=output;assert E.true_clauses(c.clauses,truth)==(output==expected);gatechecks+=1
    for p in [5,7,83]:
        for offset in range(p):
            c=E.Circuit();bits=[c.new()for _ in range((p-1).bit_length())];c.upper(bits,p-1);result=c.modadd(bits,offset,p)
            meta=dict(variables=c.variables,primary=[bits],gates=c.gates)
            for value in range(1<<len(bits)):
                truth=E.extension(meta,{0:value});satisfied=E.true_clauses(c.clauses,truth);assert satisfied==(value<p)
                if value<p:
                    observed=sum((bool(truth[abs(lit)])==(lit>0))<<i for i,lit in enumerate(result));assert observed==(value+offset)%p;cases+=1
    return dict(arithmetic_assignments=cases,gate_truth_assignments=gatechecks)
def main():
    start=time.monotonic();arith=arithmetic();saved=json.loads((ROOT/'experiments/naugam_eager_cnf/preflight.json').read_text());records=[];total=0;accepted=0
    for index,case in enumerate(saved['cases']):
        rows,param,words=case['rows'],case['parameter'],case['words'];cnf,meta,tr,groups=E.build(rows,param,words,'tiny'+str(index));valid=[]
        with Solver(name='g3',bootstrap_with=cnf.clauses)as solver:
            # File-backed circuits intentionally do not retain a second in-memory
            # clause list. Read each tiny formula explicitly for the oracle.
            for line in (HERE/('tiny'+str(index)+'.raw.cnf')).read_text().splitlines():solver.add_clause(list(map(int,line.split()))[:-1])
            for perm in itertools.permutations(range(param[0])):
                total+=1;key=list(perm);decoded=OLD.decode(rows,key,param);expected=decoded is not None and all(decoded[a][u+1:u+l]==decoded[b][v+1:v+l]for a,u,b,v,l in words)
                assumptions=[]
                for card,var in meta['roots'].items():
                    pos=key.index(int(card));assumptions.extend(lit if pos>>j&1 else-lit for j,lit in enumerate(meta['primary'][var]))
                actual=solver.solve(assumptions=assumptions);assert actual==expected,(index,key,expected,actual)
                if actual:
                    valid.append(key);known=OLD.known_positions(rows,key,param,tr,groups);truth=E.extension(meta,known);assert check_stream(HERE/('tiny'+str(index)+'.cnf'),truth)==meta['clauses']
        assert len(valid)==case['valid_keys'];accepted+=len(valid);records.append(dict(case=index,keys=valid,variables=meta['variables'],clauses=meta['clauses'],cnf_sha256=meta['cnf_sha256']))
    assert total==30960 and accepted==15
    arith.update(tiny=records,physical_keys_enumerated=total,valid_keys=accepted,seconds=time.monotonic()-start)
    (HERE/'preflight.json').write_text(json.dumps(arith,indent=2)+'\n');print('PREFLIGHT PASS',arith['arithmetic_assignments'],total,accepted,round(arith['seconds'],3),flush=True)
    start=time.monotonic();src=json.loads((ROOT/'experiments/naugam_eager_cnf/source.json').read_text());control=json.loads((ROOT/'experiments/naugam_eager_cnf/control.json').read_text())['result'];rows=[src['rows'][p]for p in [0,1,2,6,7,8]]
    cnf,meta,tr,groups=E.build(rows,control['parameter'],control['words'],'control');known=OLD.known_positions(rows,src['key'],control['parameter'],tr,groups);truth=E.extension(meta,known);assert check_stream(HERE/'control.cnf',truth)==meta['clauses']
    report=dict(variables=meta['variables'],position_bits=sum(map(len,meta['primary'])),positions=len(meta['primary']),gates=len(meta['gates']),clauses=meta['clauses'],bytes=meta['cnf_bytes'],model_sha256=meta['cnf_sha256'],truth_sha256=E.digest(list(truth)),source_key_sha256=src['key_sha256'],input_sha256=E.digest(rows),seconds=time.monotonic()-start)
    (HERE/'known.json').write_text(json.dumps(report,indent=2)+'\n');print('FULL KNOWN CLAUSES PASS',json.dumps(report),flush=True)
if __name__=='__main__':main()
