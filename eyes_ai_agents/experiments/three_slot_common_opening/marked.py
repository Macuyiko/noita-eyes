import itertools
import json
from pathlib import Path

import numpy as np
from numba import njit
from ortools.sat.python import cp_model

from centre import boundary
from run import CORPUS, HERE, NAMES, action, plant, sha


def graph(chart,marks):
    n=2*len(chart)+1
    edges=[set() for _ in range(marks+1)]
    spans={}
    for pos in itertools.permutations(range(n),marks):
        begin=0
        for a in pos:
            begin=begin*n+a
        for actor,z in enumerate(chart):
            h=2*actor+1
            t=h+1
            emit=1+pos.index(h) if h in pos else 0
            after=tuple(t if x==h else z if x==t else h if x==z else x for x in pos)
            end=0
            for x in after:
                end=end*n+x
            edges[emit].add((begin,end))
        spans[begin]=pos
    adjacent=np.asarray([edge for v in edges for edge in sorted(v)],np.int32)
    offsets=np.cumsum([0,*map(len,edges)],dtype=np.int32)
    mask=np.asarray([i in spans for i in range(n**marks)],np.bool_)
    return adjacent,offsets,mask


@njit(cache=True)
def follow(table,offsets,initial,modes,backwards):
    active=initial.copy()
    future=np.zeros(len(initial),np.bool_)
    for mode in modes:
        future[:]=False
        for i in range(offsets[mode],offsets[mode+1]):
            a,b=table[i]
            if backwards:
                a,b=b,a
            if active[a]:
                future[b]=True
        active,future=future,active
    return active


def projection(rows,cut,marks,network):
    moves,offsets,initial=network
    as_index={c:i+1 for i,c in enumerate(marks)}
    prefix=rows[0][:cut]
    assert all(r[:cut]==prefix for r in rows)
    choices=follow(moves,offsets,initial,np.array([as_index.get(c,0) for c in prefix],np.int32),False)
    for row in rows:
        signed=np.array([as_index.get(c,0) for c in row[cut:][::-1]],np.int32)
        after=follow(moves,offsets,initial,signed,True)
        choices&=after
    return set(np.flatnonzero(choices).tolist())


def tiny():
    checks=0
    for chart in ([0],[0,0],[0,1]):
        n=2*len(chart)+1
        for count in (1,2):
            table,offsets,_=graph(chart,count)
            choices=[set() for _ in range(count+1)]
            for deck in itertools.permutations(range(n)):
                state=[deck.index(x) for x in range(count)]
                number=state[0] if count==1 else state[0]*n+state[1]
                for u,z in enumerate(chart):
                    h=2*u+1
                    observed=deck[h]
                    updated=action(deck,h,z)
                    slots=[updated.index(x) for x in range(count)]
                    new=slots[0] if count==1 else slots[0]*n+slots[1]
                    choices[observed+1 if observed<count else 0].add((number,new))
                    checks+=1
            for j,which in enumerate(choices):
                assert set(map(tuple,table[offsets[j]:offsets[j+1]]))==which
    return checks


def constraints(domains,pairs):
    if any(not d for d in domains.values()) or any(not cand for _,_,cand in pairs):
        return dict(status='EMPTY_DOMAIN')
    model=cp_model.CpModel()
    pos={c:model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(d)),f'x{c}') for c,d in sorted(domains.items())}
    model.add_all_different(pos.values())
    for a,b,table in pairs:
        model.add_allowed_assignments([pos[a],pos[b]],sorted(table))
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=16
    s.parameters.max_time_in_seconds=12
    status=s.solve(model)
    result=dict(status=s.status_name(status),seconds=s.wall_time,branches=s.num_branches)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        vals={c:s.value(v) for c,v in pos.items()}
        assert len(set(vals.values()))==len(vals)
        assert all((vals[a],vals[b]) in table for a,b,table in pairs)
        result['cut_slots']=vals
    return result


def check(rows,chart,cut,known):
    n=2*len(chart)+1
    pool=sorted(set(c for row in rows for c in row))
    tables={marks:graph(chart,marks) for marks in (1,2)}
    q={a:projection(rows,cut,(a,),tables[1]) for a in pool}
    if known:
        for a,p in q.items():
            assert known.index(a) in p
    chosen=sorted(itertools.combinations(pool,2),key=lambda c:(len(q[c[0]])*len(q[c[1]]),c))[:24]
    computed=[]
    stats=[]
    for a,b in chosen:
        found={(i//n,i%n) for i in projection(rows,cut,(a,b),tables[2])}
        base={(i,j) for i,j in itertools.product(q[a],q[b]) if i!=j}
        assert found<=base
        if known:
            assert (known.index(a),known.index(b)) in found
        stats.append(dict(labels=[a,b],single_product=len(base),positions=sorted(found)))
        computed.append((a,b,found))
    gate=constraints(q,computed)
    return dict(single={a:sorted(p) for a,p in q.items()},pairs=stats,gate=gate,
                states=[len(tables[i][0]) for i in (1,2)])


def main():
    raw=CORPUS.read_bytes()
    records=json.loads(raw)
    assert sum(map(len,records['full'].values()))==1036
    original=(HERE/'result.json').read_bytes()
    baseline=json.loads(original)
    assert baseline['corpus_sha256']==sha(raw)
    chart=baseline['chart']
    rows=[records['full'][name][1:] for name in NAMES]
    control,witness=plant(rows,chart,1201001)
    assert witness==baseline['plant']
    cut=24
    deck=boundary(witness['deck'],control[0][:cut],chart)
    report=dict(code_sha256=sha(Path(__file__).read_bytes()),corpus_sha256=sha(raw),prior_sha256=sha(original),
                cut=cut,tiny=tiny(),cases={})
    for name,dataset,known in [('plant',control,deck),('eyes',rows,None)]:
        result=check(dataset,chart,cut,known)
        report['cases'][name]=result
        print(name,result['gate']['status'],len(result['single']),min(map(len,result['single'].values())),
              sum(p['single_product']-len(p['positions']) for p in result['pairs']),flush=True)
    (HERE/'marked.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
