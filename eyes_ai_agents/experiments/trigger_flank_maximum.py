"""Maximize flank equalities at frozen cuts and trigger cells, refitting only roots."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF
from private_trigger_cores import fit,P
from private_period_clock import edges

HERE=Path(__file__).resolve().parent

class Refitter:
    def __init__(self,data,windows,triggers,ordinary):
        self.data=data
        self.triggers=triggers
        self.ordinary=ordinary
        self.steps={}
        for p,row in data.items():
            pos=0;walk=[]
            for t in range(len(row)):
                walk.append(pos)
                pos=(pos+ordinary+int((p,t) in triggers))%P
            self.steps[p]=walk
        self.base=[(p,t,q,s) for (p,c),t,(q,f),s in edges(data,windows)]

    def solve_slots(self,parts):
        from ortools.sat.python import cp_model
        model=cp_model.CpModel()
        tied={u for part in parts for u in part}
        singles=[{(p,c):0} for p,row in self.data.items() for c in sorted(set(row)) if (p,c) not in tied]
        slots={}
        for i,part in enumerate(parts+singles):
            opts=set(range(P))
            for (p,c),rel in part.items():
                for t,card in enumerate(self.data[p]):
                    if card!=c:continue
                    o=(self.steps[p][t]-rel)%P
                    if (p,t) in self.triggers:opts.intersection_update([o])
                    else:opts.discard(o)
            if not opts:return 'no',None
            shift=model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(opts)),f'origin{i}')
            for u,rel in part.items():
                if not rel:slots[u]=shift;continue
                slot=model.new_int_var(0,P-1,'')
                wrap=model.new_bool_var('')
                model.add(slot==shift+rel-P*wrap)
                slots[u]=slot
        for p,row in self.data.items():model.add_all_different([slots[p,c] for c in sorted(set(row))])
        solver=cp_model.CpSolver()
        solver.parameters.num_search_workers=8
        solver.parameters.max_time_in_seconds=20
        status=solver.solve(model)
        if status==cp_model.INFEASIBLE:return 'no',None
        if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return 'unknown',None
        roots={};decoded={}
        for p,row in self.data.items():
            root=[None]*P
            for c in set(row):root[solver.value(slots[p,c])]=c
            spare=iter(sorted(set(range(P))-set(row)))
            root=[next(spare) if c is None else c for c in root]
            deck=root.copy();word=[]
            for t,c in enumerate(row):
                h=deck.index(c);word.append(h)
                assert (h==0)==((p,t) in self.triggers)
                move=(self.ordinary+int(h==0))%P
                deck=deck[move:]+deck[:move]
            roots[p]=root;decoded[p]=word
        return 'yes',dict(ordinary=self.ordinary,special=(self.ordinary+1)%P,roots=roots,decoded=decoded)

    def probe(self,extra,physical=False):
        adj=defaultdict(list)
        for p,t,q,s in self.base+extra:
            u=(p,self.data[p][t]);v=(q,self.data[q][s])
            delta=(self.steps[q][s]-self.steps[p][t])%P
            adj[u].append((v,delta));adj[v].append((u,-delta))
        seen=set();parts=[]
        for u in adj:
            if u in seen:continue
            pos={u:0};queue=[u]
            for a in queue:
                for v,delta in adj[a]:
                    d=(pos[a]+delta)%P
                    if v not in pos:pos[v]=d;queue.append(v)
                    elif pos[v]!=d:return 'no',None
            if len({(p,v) for (p,c),v in pos.items()})!=len(pos):return 'no',None
            seen.update(pos);parts.append(pos)
        if not physical:return 'open',None
        key,cap=fit(self.data,parts,self.steps,self.ordinary,self.triggers,budget=15000)
        if cap:
            status,key=self.solve_slots(parts)
            if key is None:return status,None
        if key:
            assert all(key['decoded'][p][t]==key['decoded'][q][s] for p,t,q,s in self.base+extra)
            return 'yes',key
        return ('unknown' if cap else 'no'),None

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_trigger_nine.json'
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    r=json.loads(prior.read_bytes())
    frozen=r['witness'];ref=Refitter(data,r['windows'],set(map(tuple,frozen['triggers'])),frozen['key']['ordinary'])
    flanks=[tuple(z[:4]) for z in r['unfitted_flanks']]
    def query(ids,physical):
        return ref.probe([flanks[i] for i in ids],physical)
    singles=[];cores=[]
    for i in range(len(flanks)):
        status,_=query([i],True)
        singles.append(status)
        if status=='no':cores.append([i])
    best=None
    for _ in range(500):
        f=WCNF()
        for i in range(len(flanks)):f.append([i+1],weight=1)
        for core in cores:f.append([-(i+1) for i in core])
        with RC2(f) as opt:model=set(opt.compute())
        chosen=[i for i in range(len(flanks)) if i+1 in model]
        status,key=query(chosen,True)
        if status=='yes':
            actual=[i for i,(p,t,q,s) in enumerate(flanks) if key['decoded'][p][t]==key['decoded'][q][s]]
            assert chosen==actual
            best=dict(chosen=actual,key=key,sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
            break
        if status=='unknown':break
        core=chosen.copy()
        graph_only=query(chosen,False)[0]=='no'
        for i in chosen:
            trial=[j for j in core if j!=i]
            if query(trial,not graph_only)[0]=='no':core=trial
        assert core
        cores.append(core)
    # Positive control at the original fitting coordinates: construct extra
    # equalities directly from the independently replayable original plaintext.
    pt=frozen['key']['decoded'];plant=[]
    for p,t,q,s in flanks:
        ix=next((k for k,h in enumerate(pt[q]) if h==pt[p][t] and (q,k)!=(p,t)),None)
        if ix is not None:plant.append((p,t,q,ix))
    control,_=ref.probe(plant,True)
    assert control=='yes'
    out=dict(flanks=flanks,singletons=singles,forbidden=cores,maximum=best,
             planted_count=len(plant),scope='All nine panels raw header-inclusive. Frozen N1681 cuts 1/2, trigger cells W1[60],W4[21]. Refitted private roots. Prior exposure, no language or structural guard.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__),HERE/'private_trigger_cores.py',HERE/'private_period_clock.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print('single',singles.count('yes'),singles.count('no'),singles.count('unknown'),'maximum',None if not best else len(best['chosen']),'cores',cores,'control',len(plant))
if __name__=='__main__':main()
