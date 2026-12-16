"""First-read predecessor constraints for an arbitrary common Naugam root."""
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
ROOT=Path(__file__).resolve().parents[1]
N=83


def records(rows):
    for name,row in rows.items():
        seen=Counter()
        for t,c in enumerate(row):
            if c not in seen:
                yield name,t,c,seen.copy()
            seen[c]+=1


def analyze(rows,D,S,K,root=None,depth=4,budget=15000,edges=(),pins=()):
    ids=IDPool()
    slots=[[ids.id() for c in range(N)] for j in range(N)]
    solver=Solver(name='cadical195')
    def exactly(vs):
        solver.add_clause(vs)
        for cl in CardEnc.atmost(vs,bound=1,vpool=ids).clauses:solver.add_clause(cl)
    for vs in slots:exactly(vs)
    for vs in zip(*slots):exactly(list(vs))
    baseline=[set(range(N)) for c in range(N)]
    conditions={}
    for n,t,c,seen in records(rows):
        if not t:
            baseline[c].intersection_update(range(K))
            continue
        history=tuple(sorted(seen))
        bounds=[sum(v//(k+1) for v in seen.values()) for k in range(depth+1)]
        for j in baseline[c].copy():
            need=next((v for v in range(min(t,N-1)+1) if (j+t*S-v*D)%N<K),N)
            if need>t:baseline[c].remove(j);continue
            k=next((k for k in range(1,depth+1) if need>bounds[k]),None)
            if k is not None:
                key=(c,j,history);conditions[key]=min(k,conditions.get(key,depth+1))
    for c,dom in enumerate(baseline):
        for j in set(range(N))-dom:solver.add_clause([-slots[j][c]])
    projected={}
    for (c,j,history),k in conditions.items():
        if j not in baseline[c]:continue
        projected.setdefault((c,j),[]).append((k,set(history)))
    # Eliminate adjacent label pairs which cannot meet all panels' one-neighbor restrictions.
    # AC below also enforces that adjacent slots hold different cards.
    pair=[[set() for _ in range(N)] for _ in range(N)]
    for c,dom in enumerate(baseline):
        for j in dom:
            pre=(j-D)%N
            allowed={b for b in range(N) if b!=c and pre in baseline[b]}
            for k,seen in projected.get((c,j),()):
                if k==1:allowed&=seen
            pair[j][c]=allowed
    total_pairs=sum(len(x) for r in pair for x in r)
    domains=[{c for c in range(N) if j in baseline[c]} for j in range(N)]
    old=None
    while old!=domains:
        old=[d.copy() for d in domains]
        for j,dom in enumerate(old):
            pre=(j-D)%N;nxt=(j+D)%N
            forward=set().union(*(pair[nxt][b] for b in old[nxt]))
            domains[j]={c for c in dom if c in forward and pair[j][c]&old[pre]}
    for j,d in enumerate(domains):
        for c in set(range(N))-d:solver.add_clause([-slots[j][c]])
    for (c,j),conds in projected.items():
        if c not in domains[j]:continue
        for k,seen in conds:
            alternatives=[slots[(j-i*D)%N][b] for i in range(1,k+1) for b in sorted(seen&domains[(j-i*D)%N])]
            solver.add_clause([-slots[j][c]]+alternatives)
    if root is not None:
        for j,c in enumerate(root):solver.add_clause([slots[j][c]])
    for a,b in edges:
        for j in range(N):solver.add_clause([-slots[j][a],slots[(j+D)%N][b]])
    for c,j in pins:solver.add_clause([slots[j][c]])
    solver.conf_budget(budget)
    ok=solver.solve_limited()
    out=dict(D=D,S=S,K=K,status={True:'possible',False:'excluded',None:'cap'}[ok],conflicts=solver.accum_stats()['conflicts'],
             baseline_slots=sum(map(len,baseline)),arc_slots=sum(map(len,domains)),surviving_adjacent_pairs=total_pairs,
             conditions=len(conditions))
    out['baseline_adjacent_pairs']=sum(sum(len({b for b in range(N) if b!=c and (j-D)%N in baseline[b]}) for j in dom) for c,dom in enumerate(baseline))
    if ok:
        positive={v for v in solver.get_model() if v>0}
        chart=[next(c for c,v in enumerate(vs) if v in positive) for vs in slots]
        # Independent check on the completed circle. Count consecutive unread
        # predecessors directly rather than inspecting SAT clauses.
        for n,t,c,seen in records(rows):
            j=chart.index(c);k=0
            while k<depth and chart[(j-(k+1)*D)%N] not in seen:k+=1
            maximum=sum(v//(k+1) for v in seen.values())
            assert any((j+t*S-v*D)%N<K for v in range(maximum+1))
        out['root']=chart
    solver.delete()
    return out


def physical_check(size,root,word,D,S):
    deck=root.copy();seen=Counter();passive=Counter()
    for c in word:
        h=deck.index(c);j=root.index(c)
        if c not in seen:
            k=0
            while k<size-1 and root[(j-(k+1)*D)%size] not in seen:k+=1
            # With all the other cards untouched there have been zero moves.
            assert passive[c]<=sum(v//(k+1) for v in seen.values())
        q=(h+D)%size;passive[deck[q]]+=1;seen[c]+=1
        deck[h],deck[q]=deck[q],deck[h];deck=deck[-S:]+deck[:-S]


def plant(rows,D,S,K,rng):
    root=rng.sample(range(N),N);out={}
    for n,r in rows.items():
        deck=root.copy();line=[]
        for _ in r:
            h=rng.randrange(K);line.append(deck[h]);j=(h+D)%N
            deck[h],deck[j]=deck[j],deck[h];deck=deck[-S:]+deck[:-S]
        out[n]=line
    return root,out


if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    for word in itertools.product(range(5),repeat=6):
        physical_check(5,list(range(5)),word,1,2)
    rng=random.Random(37)
    for _ in range(100):
        physical_check(11,rng.sample(range(11),11),rng.choices(range(11),k=75),rng.randrange(1,11),rng.randrange(11))
    results={}
    for D,S,K in [(2,39,41),(30,11,37),(33,8,41),(33,9,37)]:
        key=f'{D}/{S}/{K}'
        root,control=plant(rows,D,S,K,rng)
        chk=analyze(control,D,S,K,root);assert chk['status']=='possible'
        ans=analyze(rows,D,S,K)
        print(key,ans['status'],ans['baseline_slots'],ans['arc_slots'],ans['baseline_adjacent_pairs'],ans['surviving_adjacent_pairs'],flush=True)
        results[key]=dict(target=ans,control=chk,plant_sha256=hashlib.sha256(json.dumps(control,sort_keys=True).encode()).hexdigest())
    openings=Path(__file__).with_name('naugam_normalized_prefixes.json')
    profiles={}
    for name,item in json.loads(openings.read_bytes())['joint'].items():
        w=item['witness'];D,S,K=(w[k] for k in ('D','S','K'))
        chart=w['root'];heads={n:r[0] for n,r in rows.items()}
        partners={h:chart[(chart.index(h)+D)%N] for h in heads.values()}
        pins=[(c,chart.index(c)) for c in sorted({c for r in rows.values() for c in r[:7]})]
        sets={'six_or_fewer':[(heads[n],c) for n,c in w['targets'].items()],'all_nine':sorted(partners.items())}
        profile={mode:analyze(rows,D,S,K,edges=edges)['status'] for mode,edges in sets.items()}
        profile['observed_opening_slots']=analyze(rows,D,S,K,pins=pins)['status']
        profiles[name]=profile
        print(name,profile)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=results,opening_profiles=profiles,coordinates='raw0 shared start, all first appearances over nine full panels',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,openings)})))
