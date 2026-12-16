"""Class-first physical deck recovery from eight panels; ninth is held out."""
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from crib_seed_unknown_classes import rows_for

HERE = Path(__file__).resolve().parent
LIMIT = 1000


def future_tables(rows,tags,moves):
    dest=np.argsort(moves,axis=1)
    tables=[]
    for row in rows:
        table=np.ones((len(row)+1,83,83),dtype=bool)
        for t in range(len(row)-1,-1,-1):
            a=table[t+1][:,dest[0]].copy()
            b=table[t+1][:,dest[1]].copy()
            a[row[t]] &= tags==1
            b[row[t]] &= tags==2
            table[t]=a|b
        tables.append(table)
    return tables


def solve(rows,tags,moves,reveals,tables):
    # states map original slots to current read positions
    destinations=np.argsort(moves,axis=1)
    domain=np.ones((83,83),dtype=bool)
    for card,slot in reveals.items():
        domain[:,slot]=False
        domain[card]=False
        domain[card,slot]=True
    solutions=[];nodes=0;capped=False
    def visit(dom,times,states,checked):
        nonlocal nodes,capped
        if nodes>=LIMIT:
            capped=True
            return
        nodes+=1
        while True:
            pending=[]
            for i,row in enumerate(rows):
                while times[i]<len(row):
                    t=times[i];card=row[t];classes=tags[states[i]]
                    dom[card]&=classes>0
                    a=np.count_nonzero(dom[card] & (classes==1))
                    b=np.count_nonzero(dom[card] & (classes==2))
                    if a+b==0:return
                    if a and b:
                        pending.append((a+b,max(a,b),i))
                        break
                    states[i]=destinations[int(b>0),states[i]]
                    times[i]+=1
            if tables is not None:
                for i,t in enumerate(times):
                    if checked[i]!=t:
                        dom &= tables[i][t][:,states[i]]
                        checked[i]=t
                if not dom.any(axis=1).all():return
            if not pending:break
            # Revisit frontier if another panel has since determined its class.
            if all(len(set(tags[states[i]][dom[rows[i][times[i]]]]))==2 for _,__,i in pending):break
        match=maximum_bipartite_matching(csr_matrix(dom),perm_type='column')
        if np.any(match<0):return
        if not pending:
            solutions.append(match.tolist())
            # Every different perfect matching omits at least one matched edge.
            for c,h in enumerate(match):
                if dom[c].sum()==1:continue
                alt=dom.copy();alt[c,h]=False
                other=maximum_bipartite_matching(csr_matrix(alt),perm_type='column')
                if np.all(other>=0):
                    solutions.append(other.tolist());break
            return
        _,__,i=min(pending)
        c=rows[i][times[i]]
        for k in (0,1):
            branch=dom.copy();branch[c]&=tags[states[i]]==k+1
            visit(branch,times.copy(),states.copy(),checked.copy())
            if len(solutions)>=2 or capped:return
    visit(domain,[0]*len(rows),np.tile(np.arange(83),(len(rows),1)),[-1]*len(rows))
    return dict(nodes=nodes,cap=capped,solutions=solutions)


def decode(row,slots,tags,moves):
    deck=np.argsort(slots)
    heads=[]
    for c in row:
        h=int(np.flatnonzero(deck==c)[0]);k=int(tags[h])-1
        if k<0:break
        heads.append(h);deck=deck[moves[k]]
    return heads


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    hf=HERE/'guarded_card_hall.json'
    layouts=json.loads(hf.read_bytes())['results'];results={}
    for seed in ('1602763854','1602763856','1602763860','1602763862'):
        tags=np.array(layouts[seed]['fit']['tags'])
        base=np.array(rows_for(int(seed))[0]);moves=np.array([base,np.where(base<16,(base+1)%16,base)])
        rng=random.Random(int(seed)+1650)
        root=rng.sample(range(83),83);slots=np.argsort(root)
        order=rng.sample(range(83),83)
        lookup=rng.choices(np.flatnonzero(tags).tolist(),k=83)
        plant={};truth={}
        for name,row in data.items():
            deck=root.copy();out=[];heads=[]
            for c in row:
                h=lookup[c];out.append(deck[h]);heads.append(h)
                deck=np.array(deck)[moves[tags[h]-1]].tolist()
            plant[name]=out;truth[name]=heads
        records=[]
        for kind,ds,levels in [('plant',plant,[48,32,16,0]),('eyes',data,[0])]:
            train=[r for n,r in ds.items() if n!='E5']
            for tables in (None,future_tables(train,tags,moves)):
                for level in levels:
                    reveal={c:int(slots[c]) for c in order[:level]}
                    res=solve(train,tags,moves,reveal,tables)
                    for key in res['solutions']:
                        assert sorted(key)==list(range(83)) and all(key[c]==h for c,h in reveal.items())
                        assert all(len(decode(r,key,tags,moves))==len(r) for r in train)
                    if kind=='plant':
                        assert res['solutions'] or res['cap']
                        if len(res['solutions'])==1 and not res['cap']:
                            assert res['solutions'][0]==slots.tolist()
                            assert decode(ds['E5'],res['solutions'][0],tags,moves)==truth['E5']
                    records.append(dict(kind=kind,suffix=tables is not None,reveals=level,**res))
                    print(seed,kind,tables is not None,level,res['nodes'],res['cap'],len(res['solutions']),flush=True)
        results[seed]=dict(records=records,reveal_order=order,plant_key_hash=hashlib.sha256(bytes(root+tags.tolist()+base.tolist()+lookup)).hexdigest())
    files=[source,hf,Path(__file__),HERE/'crib_seed_unknown_classes.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,cap=LIMIT,coordinates='raw0 training all panels except E5, E5 full held out in plant; target previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':
    main()
