"""Common reset test for the frozen N1900 key. Encode shared ciphertext prefixes once."""
import hashlib
import json
import random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from four_copy_no_doubles import ROOT,N


def test(rows,key,budget,policy=None):
    ids=IDPool()
    heads=sorted(set(key['heads'].values()))
    moves={int(h):tuple(sorted(v)) for h,v in key['moves'].items()}
    solver=Solver(name='cadical195')
    def atmost(vs):
        if len(vs)>1:
            for clause in CardEnc.atmost(vs,bound=1,vpool=ids).clauses:solver.add_clause(clause)
    def mux(sel,on,off):
        y=ids.id()
        for signal,value in ((-sel,on),(sel,off)):
            solver.add_clause([signal,-y,value]);solver.add_clause([signal,y,-value])
        return y
    root=[[ids.id() for _ in range(7)] for i in range(N)]
    wanted=set().union(*(set(row) for row in rows.values()))
    for c in sorted(wanted):
        matches=[]
        for bits in root:
            flag=ids.id();matches.append(flag)
            literals=[v if c>>j&1 else -v for j,v in enumerate(bits)]
            for lit in literals:solver.add_clause([-flag,lit])
            solver.add_clause([flag]+[-v for v in literals])
        atmost(matches)
        solver.add_clause(matches)
    decks={():root}
    choices={}
    for row in rows.values():
        prefix=()
        for c in row:
            previous=prefix;prefix=prefix+(c,)
            if prefix in decks:continue
            deck=decks[previous][:]
            vs={h:ids.id() for h in heads}
            solver.add_clause(list(vs.values()));atmost(list(vs.values()))
            for h,v in vs.items():
                for j,x in enumerate(deck[h]):solver.add_clause([-v,x if c>>j&1 else -x])
            for a,b in sorted(set(moves.values())):
                members=[v for h,v in vs.items() if moves.get(h)==(a,b)]
                active=ids.id();solver.add_clause([-active]+members)
                for v in members:solver.add_clause([active,-v])
                left=deck[a];right=deck[b]
                deck[a]=[mux(active,y,x) for x,y in zip(left,right)]
                deck[b]=[mux(active,x,y) for x,y in zip(left,right)]
            choices[prefix]=vs;decks[prefix]=deck[1:]+deck[:1]
    # At a fork, distinct output cards must occupy distinct read heads.
    forks=defaultdict(list)
    for prefix in choices:forks[prefix[:-1]].append(prefix)
    for children in forks.values():
        if len(children)>1:
            for h in heads:atmost([choices[c][h] for c in children])
    if policy=='same':
        paths=[tuple(row[:3]) for row in rows.values()]
        for length in (2,3):
            base=choices[paths[0][:length]]
            for path in paths[1:]:
                other=choices[path[:length]]
                for h in heads:solver.add_clause([-base[h],other[h]])
    elif policy:
        x,y,groups=policy
        for slot,c in [(x,66),(y,5)]:
            for j,var in enumerate(root[slot]):
                solver.add_clause([var if c>>j&1 else -var])
        for group in groups:
            indicators=[choices[(row[0],)][h] for row in rows.values() for h in group]
            if len(indicators)>5:
                for clause in CardEnc.atmost(indicators,bound=5,vpool=ids).clauses:solver.add_clause(clause)
    solver.conf_budget(budget)
    ok=solver.solve_limited()
    out=dict(status={None:'cap',False:'excluded',True:'replayed'}[ok],conflicts=solver.accum_stats()['conflicts'])
    if ok:
        positive={x for x in solver.get_model() if x>0}
        raw=[sum((x in positive)<<j for j,x in enumerate(bits)) for bits in root]
        spare=iter(sorted(set(range(N))-wanted))
        chart=[c if c in wanted else next(spare) for c in raw]
        assert len(set(chart))==N
        out['root']=chart
        for row in rows.values():
            deck=chart.copy()
            for c in row:
                h=deck.index(c);assert h in heads
                if h in moves:
                    a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
                deck=deck[1:]+deck[:1]
    solver.delete()
    return out


def plant(rows,key):
    rng=random.Random(37)
    root=rng.sample(range(N),N)
    moves={int(h):v for h,v in key['moves'].items()}
    heads=sorted(set(key['heads'].values()))
    # Preserve the target's full raw ciphertext prefix tree as a plaintext trie.
    tries={};used=defaultdict(set);out={}
    for name,row in rows.items():
        deck=root.copy();prefix=();values=[]
        for c in row:
            child=prefix+(c,)
            if child not in tries:
                h=rng.choice(sorted(set(heads)-used[prefix]))
                used[prefix].add(h);tries[child]=h
            h=tries[child];values.append(deck[h]);prefix=child
            if h in moves:
                a,b=moves[h];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        out[name]=values
    return out,root


def diversity(key):
    from itertools import permutations
    heads=set(key['heads'].values())
    rules={int(h):p for h,p in key['moves'].items()}
    def landing(x,h):
        a,b=rules.get(h,(-1,-1))
        return ((a if x==b else b if x==a else x)-1)%N
    counts=defaultdict(int);extremes=[]
    for x,y in permutations(range(N),2):
        groups=defaultdict(list)
        for h in sorted(heads-{x,y}):
            g=landing(x,h)
            j=landing(landing(y,h),g)
            if g in heads and j in heads:groups[g,j].append(h)
        if sum(map(len,groups.values()))<9:continue
        smallest=next(m for m in range(1,10) if sum(min(m,len(v)) for v in groups.values())>=9)
        counts[smallest,len(groups)]+=1
        if smallest==5:extremes.append((x,y,list(groups.values())))
    return {str(k):v for k,v in sorted(counts.items())},extremes


def job(args):
    label,rows,key,budget,*policy=args
    return label,test(rows,key,budget,*policy)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('four_copy_no_doubles.json')
    target=json.loads(source.read_bytes())['full']
    model=json.loads(prior.read_bytes())['results'][0];key=model['key']
    tasks=[];controls={}
    for start in (0,1):
        rows={n:r[start:] for n,r in target.items()}
        control,root=plant(rows,key)
        controls[start]=dict(root=root,input_sha256=hashlib.sha256(json.dumps(control,sort_keys=True).encode()).hexdigest())
        for data,tag in [(rows,'target'),(control,'control')]:
            for length in (4,8,12,16,24):
                tasks.append((f'{tag}/{start}/{length}',{n:r[:length] for n,r in data.items()},key,25000))
    distribution,extremes=diversity(key)
    for length in (8,12):
        rows={n:r[:length] for n,r in target.items()}
        for policy in ['same',*extremes]:
            tag='same' if policy=='same' else f'five-{policy[0]}-{policy[1]}'
            tasks.append((f'{tag}/0/{length}',rows,key,50000,policy))
    for name,r in target.items():
        tasks.append((f'private/{name}/24',{name:r[:24]},key,25000))
    # Carry the two extreme readings past the end of the literal opening.
    rows={n:r[:28] for n,r in target.items()}
    for policy in ['same',*extremes]:
        tag='same' if policy=='same' else f'five-{policy[0]}-{policy[1]}'
        tasks.append((f'{tag}/0/28',rows,key,250000,policy))
    with ProcessPoolExecutor(max_workers=8) as pool:
        out=dict(pool.map(job,tasks))
    for k,v in out.items():print(k,v['status'],v['conflicts'])
    for label,v in out.items():
        if v['status']!='replayed' or not (label.startswith('same/') or label.startswith('five-')):continue
        from collections import Counter
        words=[]
        for row in target.values():
            deck=v['root'].copy();word=[]
            for c in row[:3]:
                h=deck.index(c);word.append(h)
                if str(h) in key['moves']:
                    a,b=key['moves'][str(h)];deck[a],deck[b]=deck[b],deck[a]
                deck=deck[1:]+deck[:1]
            words.append(tuple(word[1:]))
        counts=sorted(Counter(words).values(),reverse=True)
        assert counts==([9] if label.startswith('same/') else [5,2,2])
        v['opening_plaintext_multiplicities']=counts
    assert all(v['status']!='excluded' for k,v in out.items() if k.startswith('control'))
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,source,Path(__file__))}
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,controls=controls,diversity=distribution,hashes=hashes,key_sha256=model['key_sha256'],coordinates='start 0 or 1 header inclusive, length in cells')))
