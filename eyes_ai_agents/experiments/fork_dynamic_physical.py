"""Shared dynamic suffix after the E4/E5 binary-class fork."""
from pathlib import Path
import hashlib
import json
import numpy as np
from ortools.sat.python import cp_model
from crib_seed_unknown_classes import rows_for


def solve(rows,moves,directions,horizon,constant,budget,known=None,east1=1):
    n=len(moves[0]);r0,r1=moves;inv=[np.argsort(r) for r in moves]
    delta=r1[np.argsort(r0)];ea,eb=directions
    left=int(ea<0);fork=int(eb<0)
    ident=np.arange(n);pre=ident.copy()
    for _ in range(21):pre=pre[r0]
    model=cp_model.CpModel()
    def variable():return model.new_int_var(0,n-1,'')
    pos=[variable() for _ in ident];model.add_all_different(pos)
    tag=[model.new_int_var(0,2,'') for _ in ident]
    marks=[[model.new_bool_var('') for _ in ident] for k in range(2)]
    for i in ident:
        model.add(tag[i]==marks[0][i]+2*marks[1][i])
        for k in (0,1):
            model.add(tag[inv[k][i]]==0).only_enforce_if(marks[k][i])
    model.add(sum(marks[0])+sum(marks[1])==37)
    def lookup(x,table):
        v=variable();model.add_element(x,table.tolist(),v);return v
    def read(h,k):
        model.add_element(h,tag,k+1)
    def align(pair,span,exceptions,perm):
        for t in span:
            x,y=[rows[name][t] for name in pair]
            v=lookup(pos[x],perm)
            if t in exceptions:model.add(v!=pos[y])
            else:model.add(v==pos[y])
    align(('E1','W1'),range(1,50),{25,27},delta if ea==1 else np.argsort(delta))
    align(('E4','E5'),range(22,43),{23},pre[(delta if eb==1 else np.argsort(delta))[np.argsort(pre)]])
    physical={'E1':[left],'W1':[1-left],'E4':[0]*21+[fork],'E5':[0]*21+[1-fork]}
    for name,bits in physical.items():
        state=ident.copy()
        for t,k in enumerate(bits):
            read(lookup(pos[rows[name][t]],np.argsort(state)),k)
            state=state[moves[k]]
    def suffix(pair,start,end,common,source,errors,linear):
        bits=[0 if linear else model.new_bool_var(f'bit{pair[0]}_{t}') for t in range(start,end)]
        for name,k,times in [(pair[0],source,list(range(start,end))),(pair[1],1-source,[t for t in errors if t<end])]:
            # Equal heads at every other E5 suffix cell follow from the common
            # class schedule and the already imposed relative-card equations.
            entry=common[moves[k]]
            cache={}
            for t in times:
                c=rows[name][t]
                if c in cache:h,j=cache[c]
                else:h,j=lookup(pos[c],np.argsort(entry)),start
                if linear:
                    trans=ident.copy()
                    for _ in range(t-j):trans=inv[0][trans]
                    if t>j:h=lookup(h,trans)
                else:
                    for s in range(j,t):
                        # Only the 16 slots where the rows differ depend on this bit.
                        z=variable()
                        model.add_element(h,inv[0].tolist(),z).only_enforce_if(bits[s-start].Not())
                        model.add_element(h,inv[1].tolist(),z).only_enforce_if(bits[s-start])
                        h=z
                cache[c]=(h,t)
                read(h,bits[t-start])
        return bits
    bits=suffix(('E4','E5'),22,horizon,pre,fork,[23],constant)
    early=suffix(('E1','W1'),1,east1,ident,left,[25,27],False)
    if known:
        for i,k in enumerate(np.argsort(known['root'])):model.add_hint(pos[i],int(k))
        for i,k in enumerate(known['tags']):model.add_hint(tag[i],k)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=budget;solver.parameters.random_seed=1637
    status=solver.status_name(solver.solve(model))
    out=dict(horizon=horizon,east1=east1,constant=constant,status=status,branches=solver.num_branches,seconds=solver.wall_time)
    if status in ('FEASIBLE','OPTIMAL'):
        root=np.argsort([solver.value(x) for x in pos]);tags=[solver.value(x) for x in tag]
        assert sum(k>0 for k in tags)==37
        assert all(not k or tags[inv[k-1][i]]==0 for i,k in enumerate(tags))
        fitbits=[0 if constant else solver.value(b) for b in bits]
        for name in ('E4','E5'):physical[name]=physical[name]+fitbits
        earlybits=[solver.value(b) for b in early]
        for name in ('E1','W1'):physical[name]=physical[name]+earlybits
        stops={};decoded={}
        for name,ct in rows.items():
            state=root.copy();heads=[]
            for t,c in enumerate(ct):
                h=int(np.argsort(state)[c]);k=tags[h]
                if not k:break
                if t<len(physical.get(name,[])):assert k==1+physical[name][t]
                heads.append(h);state=state[moves[k-1]]
            assert len(heads)>=len(physical.get(name,[]))
            decoded[name]=heads;stops[name]=len(heads)
        assert [i for i in range(21,horizon) if decoded['E4'][i]!=decoded['E5'][i]]==[t for t in (21,23) if t<horizon]
        assert [i for i in range(1,east1) if decoded['E1'][i]!=decoded['W1'][i]]==[t for t in (25,27) if t<east1]
        out.update(e1_tape=earlybits,root=root.tolist(),tags=tags,tape=fitbits,stops=stops)
    print(horizon,east1,constant,status,round(solver.wall_time,2),solver.num_branches,out.get('stops'),flush=True)
    return out


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=here/'fork_constant_physical.json';key=json.loads(prior.read_bytes())
    base=np.array(rows_for(key['seed'])[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];ea,eb=key['directions'];tags=np.array(key['tags'])
    rng=np.random.default_rng(1637);plant={}
    for pair,stop,cut,errors,sign in [(('E1','W1'),50,0,(25,27),ea),(('E4','E5'),43,21,(23,),eb)]:
        decks=[np.array(key['root']),np.array(key['root'])];texts=[[],[]]
        for t in range(stop):
            bit=0 if t<cut else int(rng.integers(2))
            cls=[bit,bit] if t!=cut else [int(sign<0),int(sign>0)]
            h=[int(rng.choice(np.flatnonzero(tags==1+k))) for k in cls]
            if t!=cut and t not in errors:h[1]=h[0]
            if t in errors and h[1]==h[0]:h[1]=int(next(x for x in np.flatnonzero(tags==1+bit) if x!=h[0]))
            for i in (0,1):
                texts[i].append(int(decks[i][h[i]]));decks[i]=decks[i][moves[cls[i]]]
        plant.update(zip(pair,texts))
    # Known-key plant for physical encoding validation, not blind recovery.
    control=solve(plant,moves,key['directions'],27,False,25,key)
    assert 'root' in control
    results=[]
    for h,constant,cap in [(43,True,40),(26,False,35),(30,False,50),(43,False,75)]:
        z=solve(rows,moves,key['directions'],h,constant,cap,next((v for v in reversed(results) if 'root' in v),key))
        results.append(z)
        if not constant and z['status']=='INFEASIBLE':break
    joint=[]
    for end,cap in [(25,45),(37,65),(50,120)]:
        last=next((v for v in reversed(results+joint) if 'root' in v),key)
        z=solve(rows,moves,key['directions'],43,False,cap,last,end)
        joint.append(z)
        if z['status']=='INFEASIBLE':break
    files=[Path(__file__),prior,corpus,here/'crib_seed_unknown_classes.py']
    here.joinpath('fork_dynamic_physical.json').write_text(json.dumps(dict(results=results,joint=joint,control=control,plant_sha256=hashlib.sha256(json.dumps(plant).encode()).hexdigest(),
        coordinates='retrospective N1636 fixed directions/errors; physical E4/E5 raw[0:horizon) and E1/W1 raw[0:east1); 37 heads',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()

