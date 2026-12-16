import importlib.util
import itertools
import json
import threading
import time
from hashlib import sha256
from pathlib import Path

from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('turnover_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def solve(rows,cards,aux,budget=120):
    began=time.monotonic();total=2*cards+2;sentinel=total-1
    history,repeat=core.stages(rows,aux,total,True)
    if repeat:
        return dict(status='INFEASIBLE_REPEAT',repeat=repeat,seconds=time.monotonic()-began,trace=[])
    pairs=list(itertools.combinations(range(total),2));pool=IDPool()
    left={p:pool.id(('L',p)) for p in pairs};right={p:pool.id(('K',p)) for p in pairs}
    clauses=[]
    for variables in (left,right):
        for i in range(total):
            clauses+=CardEnc.equals([v for p,v in variables.items() if i in p],1,
                                    vpool=pool,encoding=EncType.seqcounter).clauses
    clauses.append([left[tuple(sorted((aux,sentinel)))]])
    c0=next(iter(rows.values()))[1]
    clauses.append([right[tuple(sorted((aux,c0)))]])
    binary=set();binary_hash=sha256()
    for _,_,inverse in history:
        for p in pairs:
            clause=(-left[p],-right[tuple(sorted((inverse[p[0]],inverse[p[1]])))])
            if clause not in binary:
                binary.add(clause);binary_hash.update(f'{clause[0]},{clause[1]}\n'.encode())
    clauses.extend(binary)
    out=dict(status='UNKNOWN',trace=[],upfront_binary=len(binary),upfront_sha256=binary_hash.hexdigest())
    if cards>3:
        print('upfront clauses',len(binary),'elapsed',round(time.monotonic()-began,2),flush=True)
    cuts=set()
    with Glucose4(bootstrap_with=clauses) as solver:
        for iteration in range(512):
            remaining=budget-(time.monotonic()-began)
            if remaining<=0:
                break
            timer=threading.Timer(remaining,solver.interrupt);timer.start()
            native=time.monotonic()
            try:
                status=solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
            item=dict(iteration=iteration,status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[status],
                      seconds=time.monotonic()-native,stats=solver.accum_stats(),cuts=[])
            out['trace'].append(item)
            if status is False:
                out['status']='INFEASIBLE';break
            if status is None:
                break
            true={v for v in solver.get_model() if v>0}
            mate=[-1]*total;initial=[-1]*total
            for variables,target in ((left,mate),(right,initial)):
                for (a,b),bit in variables.items():
                    if bit in true:
                        target[a]=b;target[b]=a
            item.update(mate=mate,initial_contact=initial)
            chosen=[];bad=0
            for panel,t,inverse in history:
                forward=[0]*total
                for i,v in enumerate(inverse):
                    forward[v]=i
                contact=[forward[initial[inverse[i]]] for i in range(total)]
                groups=core.components(mate,contact)
                if len(groups)==1:
                    continue
                bad+=1
                for group in groups:
                    complement=sorted(set(range(total))-set(group))
                    group=min((group,complement),key=lambda x:(len(x),x))
                    original=sorted(inverse[i] for i in group)
                    key=tuple(group),tuple(original)
                    if key in cuts:
                        continue
                    cuts.add(key)
                    assert len(group)>2 # all two-vertex-cycle clauses were supplied
                    outside=set(range(total))-set(group);before=set(range(total))-set(original)
                    clause=[left[tuple(sorted((a,b)))] for a in group for b in outside]
                    clause +=[right[tuple(sorted((a,b)))] for a in original for b in before]
                    solver.add_clause(clause)
                    chosen.append(dict(panel=panel,raw=t,group=group,original_group=original))
                    if len(chosen)==128:
                        break
                if len(chosen)==128:
                    break
            item['bad_stages_scanned']=bad;item['cuts']=chosen
            if not chosen:
                word=core.order(mate,initial,aux)
                ranks,valid=core.decode(rows,word,aux,True);assert valid
                out.update(status='COMPATIBLE',word=word,mate=mate,initial_contact=initial,prefix_ranks=ranks)
                break
            if cards>3 and (iteration<4 or iteration%25==24):
                print('SAT candidate',iteration,'cuts',len(cuts),'elapsed',round(time.monotonic()-began,2),flush=True)
    out['seconds']=time.monotonic()-began
    return out

def main():
    original=json.loads((HERE/'result.json').read_bytes());tiny=[]
    for t in original['tiny']:
        fit=solve(t['rows'],3,6)
        assert (fit['status']=='COMPATIBLE')==(t['expected'] is not None)
        assert fit['status'] in ('COMPATIBLE','INFEASIBLE','INFEASIBLE_REPEAT')
        tiny.append(dict(rows=t['rows'],expected=t['expected'],fit=fit))
    core.solve=solve
    source=core.ROOT/'data/corpus.json';shape=json.loads(source.read_bytes())['full']
    assert sum(map(len,shape.values()))==1036
    physical=core.plant(shape)
    assert physical['word']==original['plant']['word'] and physical['rows']==original['plant']['rows']
    print('SAT known-aux plant',physical['fit']['status'],round(physical['fit']['seconds'],2),flush=True)
    paths=[source,HERE/'run.py',HERE/'result.json',HERE/'SAT_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                exhaustive_transitions=original['exhaustive_transitions'],tiny=tiny,plant=physical,
                actual_fits=0,exposed_same_plant_diagnostic=True)
    (HERE/'sat.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
