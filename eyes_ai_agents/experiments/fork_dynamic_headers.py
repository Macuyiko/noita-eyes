"""Dynamic binary stutters with jointly required headers and unknown entry classes."""
from pathlib import Path
import hashlib
import json

import numpy as np
from ortools.sat.python import cp_model
from crib_seed_unknown_classes import rows_for
from fork_nine_headers import replay


def search(rows,key,moves,directions,required,budget,common=()):
    model=cp_model.CpModel()
    def slot():return model.new_int_var(0,82,'')
    def at(x,table):
        y=slot();model.add_element(x,table,y);return y
    root=[slot() for _ in range(83)]
    model.add_all_different(root)
    tags=[model.new_int_var(0,2,'') for _ in root]
    marks=[[model.new_bool_var('') for _ in root] for _ in (0,1)]
    inv=[np.argsort(r).tolist() for r in moves]
    for h in range(83):
        model.add(tags[h]==marks[0][h]+2*marks[1][h])
        for k in (0,1):model.add(tags[inv[k][h]]==0).only_enforce_if(marks[k][h])
    model.add(sum(marks[0])+sum(marks[1])==37)
    for name in required:
        k=model.new_int_var(1,1 if name in common else 2,'');model.add_element(root[rows[name][0]],tags,k)
    for j,(a,b,cut,end,exceptions) in enumerate([('E1','W1',0,50,{25,27}),('E4','E5',21,43,{23})]):
        sign=directions[j];src=int(sign<0)
        prefix=np.arange(83)
        for t in range(cut):
            for name in (a,b):
                h=at(root[rows[name][t]],np.argsort(prefix).tolist())
                model.add_element(h,tags,1)
            prefix=prefix[moves[0]]
        for k,name in ((src,a),(1-src,b)):
            h=at(root[rows[name][cut]],np.argsort(prefix).tolist())
            model.add_element(h,tags,k+1)
        entry=prefix[moves[src]];other=prefix[moves[1-src]]
        frame=other[np.argsort(entry)].tolist()
        tape=[model.new_bool_var('') for t in range(cut+1,end)]
        caches={a:{},b:{}}
        for t in range(cut+1,end):
            x,y=rows[a][t],rows[b][t]
            mapped=at(root[x],frame)
            model.add(mapped!=root[y] if t in exceptions else mapped==root[y])
            for name,state,c in ((a,entry,x),(b,other,y)):
                if name==b and t not in exceptions:continue
                if c in caches[name]:head,start=caches[name][c]
                else:head,start=at(root[c],np.argsort(state).tolist()),cut+1
                for s in range(start,t):
                    nxt=slot()
                    for k in (0,1):
                        lit=tape[s-cut-1]
                        model.add_element(head,inv[k],nxt).only_enforce_if(lit if k else lit.Not())
                    head=nxt
                model.add_element(head,tags,tape[t-cut-1]+1)
                caches[name][c]=(head,t)
    for c,h in enumerate(np.argsort(key['root'])):model.add_hint(root[c],int(h))
    for h,k in enumerate(key['tags']):model.add_hint(tags[h],k)
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.max_time_in_seconds=budget
    s.parameters.random_seed=1638
    status=s.status_name(s.solve(model))
    out=dict(required=required,common=list(common),status=status,seconds=s.wall_time,branches=s.num_branches)
    if status in ('FEASIBLE','OPTIMAL'):
        deck=np.argsort([s.value(x) for x in root]).tolist();tag=[s.value(x) for x in tags]
        assert sum(k>0 for k in tag)==37 and all(not k or tag[inv[k-1][h]]==0 for h,k in enumerate(tag))
        pt=replay(deck,tag,moves,rows)
        assert all(pt[a] for a in required)
        for j,(a,b,n,err) in enumerate([('E1','W1',50,[25,27]),('E4','E5',43,[21,23])]):
            assert min(len(pt[a]),len(pt[b]))>=n and [t for t in range(1,n) if pt[a][t]!=pt[b][t]]==err
            assert [t for t in range(n) if tag[pt[a][t]]!=tag[pt[b][t]]]==([0] if j==0 else [21])
        assert all(tag[h]==1 for h in pt['E4'][:21]+pt['E5'][:21])
        out.update(root=deck,tags=tag,stops={a:len(x) for a,x in pt.items()},key_sha256=hashlib.sha256(bytes(deck+tag)).hexdigest())
    print(required,status,round(s.wall_time,2),s.num_branches,out.get('stops'),flush=True)
    return out


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    f=here/'fork_constant_physical.json';recipe=json.loads(f.read_bytes())
    prior=here/'fork_dynamic_physical.json';key=json.loads(prior.read_bytes())['joint'][-1]
    base=np.array(rows_for(recipe['seed'])[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]]
    # The saved key is a positive control for these five headers.
    positive=search(rows,key,moves,recipe['directions'],['E2'],90)
    assert 'root' in positive
    results=[]
    for req in [['E3'],['E2','W2','E3','W3','W4']]:
        z=search(rows,results[-1] if results and 'root' in results[-1] else key,moves,recipe['directions'],req,120)
        results.append(z)
        if z['status']=='INFEASIBLE':break
    opening=[]
    if 'root' in results[-1]:
        extra=['E2','W2','E3','W3','W4']
        for common in [('W2','E3','W3','W4'),('E3',)]:
            z=search(rows,results[-1],moves,recipe['directions'],extra,120,common)
            opening.append(z)
            if 'root' in z:break
    files=[Path(__file__),corpus,f,prior,here/'crib_seed_unknown_classes.py',here/'fork_nine_headers.py']
    here.joinpath('fork_dynamic_headers.json').write_text(json.dumps(dict(positive=positive,results=results,opening=opening,
        coordinates='E1/W1 raw[0:50),E4/E5 raw[0:43), added raw0 headers; rest inspected previously',
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files})))
if __name__=='__main__':main()

