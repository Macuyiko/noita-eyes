"""Minimum number of ordinary disjoint swaps in the four-copy single-edit layout."""
import hashlib
import json
from pathlib import Path
import random
from ortools.sat.python import cp_model
from four_copy_ordinary_orbits import ROOT,layout


def segments(k):
    for name,cells in layout(k).items():
        seg=[]
        for t,h in sorted(cells.items()):
            seg.append((t,h))
            if 100<=h<104:
                yield name,seg
                seg=[]
        if seg:yield name,seg


def test(rows,k,m,guard=False):
    ordinary=[i^1 if i<2*m else i for i in range(83)]
    hs=sorted(set(h for name,seg in segments(k) for _,h in seg))
    # At most one fixed slot per named head is needed, up to renaming.
    size=83 if guard else min(83,2*m+len(hs))
    model=cp_model.CpModel()
    val={}
    for h in hs:
        x=model.new_int_var(0,size-1,f'h{h}')
        y=model.new_int_var(0,size-1,f'f{h}')
        model.add_element(x,ordinary[:size],y)
        val[h]=[x,y]
    for h in range(100,104):
        for g in hs:
            if g!=h:model.add(val[h][0]!=val[g][0])
    lands={}
    last={}
    if guard:
        for h in hs:
            if 100<=h<104:continue
            model.add_allowed_assignments([val[h][0]],[(a,) for a in range(0,2*m,2)])
            for marker in range(100,104):
                model.add(val[h][1]!=val[marker][0])
    for name,seg in segments(k):
        previous={}
        if guard and name in last:
            c=last[name]
            v=model.new_int_var(0,82,f'land{name}{seg[0][0]}')
            for g in hs:model.add(v!=val[g][0])
            previous[c]=v
            lands[name,seg[0][0]]=(c,v)
        last[name]=rows[name][seg[-1][0]]
        for i,(t,h) in enumerate(seg):
            v=val[h][i%2]
            c=rows[name][t]
            if c in previous:model.add(v==previous[c])
            else:previous[c]=v
        model.add_all_different(list(previous.values()))
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=25
    solver.parameters.num_search_workers=8
    st=solver.solve(model)
    result=dict(status=solver.status_name(st),branches=solver.num_branches,seconds=solver.wall_time)
    if st not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return result
    heads={h:solver.value(v[0]) for h,v in val.items()}
    roots={}
    markers={}
    prev={}
    for name,seg in segments(k):
        land=lands.get((name,seg[0][0]))
        assigned={solver.value(land[1]):land[0]} if land else {}
        for i,(t,h) in enumerate(seg):
            slot=heads[h] if i%2==0 else ordinary[heads[h]]
            assert assigned.setdefault(slot,rows[name][t])==rows[name][t]
        spare=iter(sorted(set(range(83))-set(assigned.values())))
        deck=[assigned[j] if j in assigned else next(spare) for j in range(83)]
        assert len(set(deck))==83
        if name in prev:
            old,h=prev[name]
            markers[heads[h]]=[old.index(c) for c in deck]
        else:roots[name]=deck
        for t,h in seg:
            if 100<=h<104:prev[name]=(deck,h)
            else:deck=[deck[j] for j in ordinary]
    for name,cells in layout(k).items():
        deck=roots[name]
        for t,h in sorted(cells.items()):
            assert deck[heads[h]]==rows[name][t]
            deck=[deck[j] for j in markers.get(heads[h],ordinary)]
    if guard:
        for h in set(heads.values()):
            assert all(markers.get(h,ordinary)[g]!=h for g in heads.values())
    key=dict(ordinary=ordinary,heads=heads,exceptions=markers,roots=roots)
    result.update(key=key,key_hash=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())
    return result


def plant(k,m,guard=False):
    rng=random.Random(191300+k)
    heads={h:i for i,h in enumerate(sorted(set(h for _,seg in segments(k) for _,h in seg)))}
    perm=[i^1 if i<2*m else i for i in range(83)]
    moves={h:rng.sample(range(83),83) for h in range(100,104)}
    if guard:
        hs=sorted(heads)
        heads={h:2*i for i,h in enumerate(hs)}
        perm=[i^1 if i<82 else i for i in range(83)]
        for h,move in moves.items():
            src=move.index(heads[h])
            dst=1
            move[src],move[dst]=move[dst],move[src]
    rows={}
    roots={}
    for name,cells in layout(k).items():
        deck=rng.sample(range(83),83)
        roots[name]=deck
        rows[name]=[None]*(max(cells)+1)
        for t,h in sorted(cells.items()):
            rows[name][t]=deck[heads[h]]
            deck=[deck[j] for j in moves.get(h,perm)]
    return rows,hashlib.sha256(json.dumps([perm,heads,moves,roots],sort_keys=True).encode()).hexdigest()


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_text())['full']
    cases={}
    controls={}
    for k in (4,5,6):
        synthetic,key=plant(k,3)
        check=test(synthetic,k,3)
        assert 'key' in check
        controls[k]=dict(planted_sha=key,recovered=check['key_hash'])
        cases[k]={}
        for m in range(42):
            r=test(rows,k,m)
            cases[k][m]=r
            print(k,m,r['status'],flush=True)
            if 'key' in r:break
    guarded={}
    for k in (5,6):
        guarded[k]={}
        for m in range(5,42):
            r=test(rows,k,m,True)
            guarded[k][m]=r
            print("guarded",k,m,r["status"],flush=True)
            if "key" in r:break
    odd={}
    for k in (4,5,6):
        candidates=[]
        for name,seg in segments(k):
            for i,(t,h) in enumerate(seg):
                for u,g in seg[i+1::2]:
                    if rows[name][t]==rows[name][u]:candidates.append((u-t,name,t,u,rows[name][t]))
        odd[k]=sorted(candidates)
        assert odd[k]
        synthetic,key=plant(k,41,True)
        replay=test(synthetic,k,41,True)
        assert "key" in replay
        controls[k].update(guard_plant=key,guard_replay=replay["key_hash"])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(cases=cases,guarded=guarded,odd=odd,controls=controls,frame='Raw0 anchors W1 50/80, E2 55/90, offsets [-18,16); ordinary E2 gap. Exposed. Private panel roots.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('four_copy_ordinary_orbits.py'))})))
if __name__=='__main__':main()

