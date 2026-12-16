import importlib.util
import json
import threading
import time
from pathlib import Path

from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('contact_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def key_for(rows,aux,model,closure,budget):
    began=time.monotonic();pool=IDPool();clauses=[];lookup=[];class_ids=[]
    groups=model['groups'];values=closure['values']
    for kind in range(2):
        ids={j:pool.id((kind,j)) for j,value in enumerate(values[kind]) if value!=0}
        raw=[0]*len(core.PAIRS)
        for j,v in ids.items():
            for e in groups[kind][j]:
                raw[e]=v
            if values[kind][j]==1:
                clauses.append([v])
        for vertex in range(84):
            incident=[raw[e] for e,p in enumerate(core.PAIRS) if vertex in p and raw[e]]
            assert incident and len(incident)==len(set(incident))
            clauses+=CardEnc.equals(incident,1,vpool=pool,encoding=EncType.seqcounter).clauses
        lookup.append(raw);class_ids.append(ids)
    binary=set()
    for inverse in model['inverses']:
        for e,(a,b) in enumerate(core.PAIRS):
            left=lookup[0][e];right=lookup[1][core.edge(inverse[a],inverse[b])]
            if left and right:
                binary.add((-left,-right))
    clauses.extend(sorted(binary))
    history,_,_,error=core.states(rows,aux);assert error is None
    out=dict(auxiliary=aux,status='UNKNOWN',active_classes=list(map(len,class_ids)),
             binary_clauses=len(binary),trace=[])
    cuts=set()
    with Glucose4(bootstrap_with=clauses) as solver:
        for iteration in range(512):
            remaining=budget-(time.monotonic()-began)
            if remaining<=0:
                break
            timer=threading.Timer(remaining,solver.interrupt);timer.start();native=time.monotonic()
            try:
                status=solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
            item=dict(iteration=iteration,status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[status],
                      seconds=time.monotonic()-native,stats=solver.accum_stats(),cuts=[])
            out['trace'].append(item)
            if status is False:
                out['status']='EXCLUDED_SAT';break
            if status is None:
                break
            true={v for v in solver.get_model() if v>0}
            matchings=[]
            for raw in lookup:
                matching=[-1]*84
                for e,(a,b) in enumerate(core.PAIRS):
                    if raw[e] in true:
                        matching[a]=b;matching[b]=a
                assert all(matching[i]>=0 and matching[matching[i]]==i for i in range(84))
                matchings.append(matching)
            mate,initial=matchings
            item.update(mate=mate,initial_contact=initial)
            chosen=[]
            for (panel,t),inverse in history.items():
                forward=[0]*84
                for i,v in enumerate(inverse):
                    forward[v]=i
                contact=[forward[initial[inverse[i]]] for i in range(84)]
                components=core.packet.components(mate,contact)
                if len(components)==1:
                    continue
                for group in components:
                    complement=sorted(set(range(84))-set(group))
                    group=min((group,complement),key=lambda x:(len(x),x))
                    original=sorted(inverse[i] for i in group)
                    key=tuple(group),tuple(original)
                    if key in cuts:
                        continue
                    cuts.add(key);assert len(group)>2
                    outside=set(range(84))-set(group);before=set(range(84))-set(original)
                    crossing={lookup[0][core.edge(a,b)] for a in group for b in outside}
                    crossing.update(lookup[1][core.edge(a,b)] for a in original for b in before)
                    crossing.discard(0);solver.add_clause(sorted(crossing))
                    chosen.append(dict(panel=panel,raw=t,group=group,original_group=original))
                    if len(chosen)==128:
                        break
                if len(chosen)==128:
                    break
            item['cuts']=chosen
            if not chosen:
                word=core.packet.order(mate,initial,aux)
                ranks,valid=core.packet.decode(rows,word,aux);assert valid
                conflict=None
                for wid,(p,s,q,t,n) in enumerate(core.WINDOWS):
                    if ranks[p][s-1:s+n-2]!=ranks[q][t-1:t+n-2]:
                        conflict=wid;break
                if conflict is None:
                    out.update(status='RECOVERED',word=word,mate=mate,initial_contact=initial,ranks=ranks)
                    break
                item['wrong_word']=conflict
                selected=sorted(v for ids in class_ids for v in ids.values() if v in true)
                solver.add_clause([-v for v in selected])
            if iteration<3 or iteration%50==49:
                print('J',aux,'candidate',iteration,'cuts',len(cuts),'elapsed',round(time.monotonic()-began,2),flush=True)
    out['seconds']=time.monotonic()-began
    return out

def recover(rows,budget=120):
    began=time.monotonic();outcomes=[];open_cases=[]
    for aux in range(83):
        model,error=core.build(rows,aux)
        if error:
            outcomes.append(dict(auxiliary=aux,status='EXCLUDED_NECESSITY',reason=error['reason']));continue
        closure,error=core.propagate(model,aux,next(iter(rows.values()))[1])
        if error:
            outcomes.append(dict(auxiliary=aux,status='EXCLUDED_NECESSITY',reason=error['reason']));continue
        open_cases.append((aux,model,closure))
    print('open auxiliaries',[j for j,_,_ in open_cases],flush=True)
    selected=None
    for aux,model,closure in open_cases:
        remaining=budget-(time.monotonic()-began)
        if remaining<=0:
            outcomes.append(dict(auxiliary=aux,status='UNRUN_BUDGET'));continue
        fit=key_for(rows,aux,model,closure,min(60,remaining));outcomes.append(fit)
        if fit['status']=='RECOVERED':
            selected=fit;break
    return dict(outcomes=outcomes,selected=selected,seconds=time.monotonic()-began,
                remaining_auxiliary_cases=[j for j,_,_ in open_cases if all(r['auxiliary']!=j for r in outcomes)])

def main():
    source=core.ROOT/'data/corpus.json';shape=json.loads(source.read_bytes())['full']
    assert sum(map(len,shape.values()))==1036
    plants=[]
    for i in range(3):
        p=core.generate(shape,623000+i)
        fit_rows={name:p['rows'][name] for name in core.TRAIN}
        fit=recover(fit_rows)
        selected=fit['selected'];gate=False
        if selected is not None:
            held={name:p['rows'][name] for name in core.EVAL}
            decoded,valid=core.packet.decode(held,selected['word'],selected['auxiliary'])
            pairs=[(a,b) for name in core.EVAL for a,b in zip(decoded[name],p['plain'][name],strict=True)]
            correct=sum(a==b for a,b in pairs)
            gate=valid and 10*correct>=9*len(pairs)
            selected.update(heldout_valid=valid,heldout_correct=correct,heldout_size=len(pairs))
        p.update(fit=fit,gate=gate);plants.append(p)
        print('plant',i,'gate',gate,'seconds',round(fit['seconds'],2),flush=True)
        if not gate:
            break
    paths=[source,HERE/'run.py',core.DEPENDENCY,HERE/'JOINT_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},plants=plants,
                recovery_gate=len(plants)==3 and all(p['gate'] for p in plants),actual_key_fits=0,
                fit_panels=core.TRAIN,evaluation_panels=core.EVAL)
    (HERE/'joint.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
