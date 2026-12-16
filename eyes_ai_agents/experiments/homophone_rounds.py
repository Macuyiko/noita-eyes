"""Exact partition of output symbols into independent cyclic or shuffled homophone rounds."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from ortools.sat.python import cp_model
from paperclip_hidden_predecessor import CORPUS,ties

def round_offset(seq,n):
    for skip in range(n):
        if len(set(seq[:skip]))!=len(seq[:skip]):continue
        if all(len(set(seq[i:i+n]))==len(seq[i:i+n]) for i in range(skip,len(seq),n)):return skip
    return None

def cycle_order(group,seqs):
    successor={};pred={}
    for seq in seqs:
        for x,y in zip(seq,seq[1:]):
            if successor.setdefault(x,y)!=y or pred.setdefault(y,x)!=x:return None
    def path(x):
        order=[x]
        while order[-1] in successor and successor[order[-1]] not in order:
            order.append(successor[order[-1]])
        return order
    order=[z for x in group if x not in pred for z in path(x)]
    if not order:order=path(group[0])
    return order if len(order)==len(group) else None

def feasible(group,rows,kind):
    alphabet=set(group)
    seqs=[[x for x in row if x in alphabet] for row in rows]
    if kind=='cycle':return cycle_order(group,seqs) is not None
    return all(round_offset(s,len(group)) is not None for s in seqs)

def partitions(rows,labels,kind):
    ok={x:set() for x in labels}
    for x,y in combinations(labels,2):
        if feasible((x,y),rows,kind):ok[x].add(y)
    groups=[]
    def extend(prefix,opts):
        for x in sorted(opts):
            g=prefix+(x,)
            if not feasible(g,rows,kind):continue
            groups.append(g)
            extend(g,opts&ok[x])
    extend((),set(labels))
    return groups

def verify(groups,rows,kind):
    for g in groups:
        seqs=[[x for x in row if x in g] for row in rows]
        if kind=='cycle':
            order=cycle_order(g,seqs)
            assert all(not seq or all(x==order[(order.index(seq[0])+i)%len(order)] for i,x in enumerate(seq)) for seq in seqs)
        else:
            for seq in seqs:
                offset=round_offset(seq,len(g));assert offset is not None
                # Explicitly complete both partial boundary bags into permutations.
                pieces=[seq[:offset]]+[seq[i:i+len(g)] for i in range(offset,len(seq),len(g))]
                for piece in pieces:
                    bag=piece+[x for x in g if x not in piece]
                    assert sorted(bag)==list(g)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rows=[row[1:] for row in data.values()]
    edge=Counter(tuple(sorted((data[k][t],data[j][u]))) for es in ties(data).values() for (k,t),(j,u) in es)
    path=Path(__file__);out={}
    rng=random.Random(2079)
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for kind in ('cycle','bag'):
            # Plant complete rounds, truncate both ends varying by panel.
            plant=[]
            for j in range(9):
                seq=[]
                for _ in range(15):
                    bag=list(range(4))
                    if kind=='bag':rng.shuffle(bag)
                    seq+=bag
                plant.append(seq[j:len(seq)-j])
            assert tuple(range(4)) in partitions(plant,list(range(4)),kind)
            assert not feasible((0,1),[[0,0,0,1]],kind)
            gs=partitions(rows,list(range(83)),kind)
            weights=[sum(edge[p] for p in combinations(g,2)) for g in gs]
            results={}
            for task in ('minimum','retain'):
                m=cp_model.CpModel()
                select=[m.new_bool_var('group') for _ in gs]
                for x in range(83):m.add_exactly_one(v for g,v in zip(gs,select) if x in g)
                if task=='minimum':m.minimize(sum(select))
                else:m.maximize(84*sum(v*w for v,w in zip(select,weights))-sum(select))
                sol=cp_model.CpSolver()
                sol.parameters.num_search_workers=16;sol.parameters.max_time_in_seconds=45
                sol.parameters.log_search_progress=True;sol.parameters.log_to_stdout=False
                log.write('\nTEST '+kind+' '+task+'\n')
                sol.log_callback=lambda msg:log.write(msg+'\n')
                st=sol.solve(m)
                r=dict(status=sol.status_name(st),bound=sol.best_objective_bound,branches=sol.num_branches,conflicts=sol.num_conflicts,seconds=sol.wall_time)
                if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                    chosen=[g for g,v in zip(gs,select) if sol.value(v)]
                    verify(chosen,rows,kind)
                    r.update(alphabet=len(chosen),retained=sum(edge[p] for g in chosen for p in combinations(g,2)),groups=chosen)
                results[task]=r
                print(kind,task,r['status'],r.get('alphabet'),r.get('retained'),r['bound'],flush=True)
            out[kind]=dict(groups_by_size=Counter(map(len,gs)),fits=results)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,seed=2079,coordinates='raw zero-based header-inclusive, all bodies raw1:end',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('paperclip_hidden_predecessor.py'))}),indent=1))

if __name__=='__main__':main()
