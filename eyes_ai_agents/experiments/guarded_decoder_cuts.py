"""Refine a common root using necessary clauses from failed deterministic decryptions."""
from pathlib import Path
import hashlib
import itertools
import json
import time
import numpy as np
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195
from guarded_pair_paths import unary,geometry,relation
from crib_seed_unknown_classes import rows_for


def search(rows,moves,tags,first,depths,cap):
    n=len(tags);pool=IDPool();fixed=[];entry=[]
    for row in rows:
        state=np.arange(n);word=[]
        for c in row[:12]:
            k=tags[np.argsort(state)[first[c]]]-1
            assert k>=0
            word.append(k);state=state[moves[k]]
        fixed.append(word);entry.append(state)
    dom=unary(rows,moves,tags,fixed)
    choices=[np.flatnonzero(d) for d in dom]
    lits=[{int(h):pool.id((c,int(h))) for h in hs} for c,hs in enumerate(choices)]
    ends=np.cumsum([0]+list(map(len,rows)));flat=np.concatenate(rows);words=np.array(fixed)
    nx,mask=geometry(moves,tags);pairs={};installed=set();results=[]
    with Cadical195() as sat:
        for i in range(n):
            for vals in (list(lits[i].values()),[d[i] for d in lits if i in d]):
                sat.append_formula(CardEnc.equals(vals,1,vpool=pool,encoding=EncType.seqcounter).clauses)
        slots=np.array(first);rounds=0
        for depth in depths:
            start=time.monotonic();best=0;cuts=0;status='budget';verified=None
            while time.monotonic()-start<cap and cuts<15000:
                rounds+=1;stops=[];bad=[]
                for row,state in zip(rows,entry):
                    alternatives=set()
                    for t in range(12,len(row)):
                        c=row[t];values=tags[np.argsort(state)]
                        label=values[slots[c]]
                        if label==0:
                            if t<depth:
                                alternatives.update(lits[c][h] for h in choices[c] if values[h])
                                bad.append(sorted(alternatives))
                            break
                        if t<depth:
                            alternatives.update(lits[c][h] for h in choices[c] if values[h]==3-label)
                        state=state[moves[label-1]]
                    else:t=len(row)
                    stops.append(t)
                best=max(best,min(stops))
                if bad:
                    for clause in bad:sat.add_clause(clause)
                    cuts+=len(bad)
                else:
                    failed=0
                    for x,y in itertools.combinations(range(n),2):
                        if (x,y) not in pairs:
                            pairs[x,y]=relation(flat,ends,words,12,x,y,nx,mask)
                        rel=pairs[x,y]
                        if rel[slots[x],slots[y]]:continue
                        assert (x,y) not in installed
                        installed.add((x,y));failed+=1
                        for h in choices[x]:
                            js=choices[y][rel[h,choices[y]]]
                            if len(js)<len(choices[y]):
                                sat.add_clause([-lits[x][h],*[lits[y][v] for v in js]])
                    if not failed:
                        status='compatible';verified=dict(slots=slots.tolist(),stops=stops);break
                sat.conf_budget(3000)
                decision=sat.solve_limited()
                while decision is None and time.monotonic()-start<cap:
                    sat.conf_budget(3000);decision=sat.solve_limited()
                if decision is None:break
                if not decision:status='infeasible';break
                model=set(sat.get_model())
                slots=np.array([next(h for h,v in d.items() if v in model) for d in lits])
            results.append(dict(depth=depth,status=status,best_actual=best,witness=verified,decoder_clauses=cuts,
                pair_tables=len(installed),rounds=rounds,seconds=time.monotonic()-start))
            print(depth,status,best,cuts,len(installed),round(time.monotonic()-start,1),flush=True)
            if status!='compatible':break
    return results


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=list(json.loads(corpus.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    f=here/'guarded_card_hall.json';h=json.loads(f.read_bytes())['results']
    p=here/'guarded_pair_paths.json';pri=json.loads(p.read_bytes())['results']
    results={}
    for seed,prev in pri.items():
        base=np.array(rows_for(int(seed))[0]);d=np.arange(83);d[:16]=(np.arange(16)+1)%16
        moves=np.array([base,d[base]]);tags=np.array(h[seed]['fit']['tags']);first=np.array(prev['full']['slots'])
        print(seed,flush=True)
        results[seed]=search(rows,moves,tags,first,(16,20,24),40)
    files=[Path(__file__),corpus,f,p,here/'guarded_pair_paths.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_decoder_cuts.json').write_text(json.dumps(dict(results=results,
        coordinates='raw0 all nine, physical prefixes plus full corpus pair viability; N1644 frozen layouts/openings; retrospective',
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files})))
if __name__=='__main__':main()
