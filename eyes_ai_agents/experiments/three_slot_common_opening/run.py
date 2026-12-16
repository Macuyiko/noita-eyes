import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CORPUS=ROOT/'data/corpus.json'
PAIR=HERE.parent/'three_slot_common_components/pair.json'
NAMES=('E1','W1','E2')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def action(deck,head,attach):
    out=list(deck)
    h,t,z=head,head+1,attach
    out[h],out[t],out[z]=deck[z],deck[h],deck[t]
    return out


def trace(rows,chart,root):
    seen=[]
    for row in rows:
        deck=list(root)
        words=[]
        for c in row:
            h=deck.index(c)
            if h%2!=1:
                break
            u=(h-1)//2
            words.append(u)
            deck=action(deck,h,chart[u])
        seen.append(words)
    return seen


def plant(rows,chart,seed,make_h1=False):
    rng=random.Random(seed)
    root=rng.sample(range(2*len(chart)+1),2*len(chart)+1)
    tree={(): ([],root,[])}
    used={}
    for i,row in enumerate(rows):
        for t,c in enumerate(row):
            prior,new=tuple(row[:t]),tuple(row[:t+1])
            if new in tree:
                continue
            text,deck,word=tree[prior]
            picked=used.setdefault(prior,set())
            if make_h1 and i==2 and 75<=t<105:
                assert not picked
                actor=word[t-35]
            else:
                actor=rng.choice([x for x in range(len(chart)) if x not in picked])
            picked.add(actor)
            h=2*actor+1
            tree[new]=text+[deck[h]],action(deck,h,chart[actor]),word+[actor]
    samples=[tree[tuple(r)][0] for r in rows]
    words=trace(samples,chart,root)
    assert all(u==tree[tuple(r)][2] for u,r in zip(words,rows))
    if make_h1:
        assert words[2][40:70]==words[2][75:105]
    return samples,dict(deck=root,heads=words,seed=seed)


def solve(rows,chart,seconds,workers,log=None,hint=None,h1=False):
    m=cp_model.CpModel()
    n=2*len(chart)+1
    nodes={}
    edges={}
    for row in rows:
        for t in range(len(row)):
            prior=tuple(row[:t])
            nodes.setdefault(prior,set()).update(row[t:])
            edges.setdefault(prior,set()).add(row[t])
    states={prefix:{c:m.new_int_var(0,n-1,f'p{i}_{c}') for c in sorted(cards)}
            for i,(prefix,cards) in enumerate(nodes.items())}
    root=states[()]
    m.add_all_different(root.values())
    actors={}
    for i,(prefix,choices) in enumerate(edges.items()):
        before=states[prefix]
        head_vars=[]
        for c in sorted(choices):
            child=prefix+(c,)
            u=m.new_int_var(0,len(chart)-1,f'u{i}_{c}')
            actors[child]=u
            h=before[c]
            m.add(h==2*u+1)
            head_vars.append(u)
            if child not in states:
                continue
            z=m.new_int_var(0,n-1,f'z{i}_{c}')
            m.add_element(u,list(chart),z)
            for other,new in states[child].items():
                if other==c:
                    m.add(new==h+1)
                    continue
                old=before[other]
                on_tail=m.new_bool_var(f't{i}_{c}_{other}')
                on_attach=m.new_bool_var(f'a{i}_{c}_{other}')
                m.add(old==h+1).only_enforce_if(on_tail)
                m.add(old!=h+1).only_enforce_if(~on_tail)
                m.add(old==z).only_enforce_if(on_attach)
                m.add(old!=z).only_enforce_if(~on_attach)
                m.add(new==z).only_enforce_if(on_tail)
                m.add(new==h).only_enforce_if(on_attach)
                m.add(new==old).only_enforce_if([~on_tail,~on_attach])
        if len(head_vars)>1:
            m.add_all_different(head_vars)

    relationships={}
    def same(a,b):
        ids=a.index,b.index
        key=tuple(sorted(ids))
        if key not in relationships:
            switch=m.new_bool_var(f'e{key[0]}_{key[1]}')
            m.add(a==b).only_enforce_if(switch)
            m.add(a!=b).only_enforce_if(~switch)
            relationships[key]=switch
        return relationships[key]

    count=0
    registered=set()
    for row in rows:
        previous={}
        for b,c in enumerate(row):
            if c in previous:
                a=previous[c]
                marker=tuple(row[:b+1]),a
                if b-a<=8 and marker not in registered:
                    registered.add(marker)
                    u,v=[actors[tuple(row[:t+1])] for t in (a,b)]
                    center=[actors[tuple(row[:t+1])] for t in range(a+1,b)]
                    m.add_bool_or([same(p,q) for p in (u,v) for q in center])
                    count+=1
            previous[c]=b
    if h1:
        assert len(rows)==3 and len(rows[2])>=105
        e2=rows[2]
        for t in range(40,70):
            m.add(actors[tuple(e2[:t+1])]==actors[tuple(e2[:t+36])])

    hints=0
    if hint:
        deck=list(hint)
        known={():deck}
        visited=set()
        for row in rows:
            for t,c in enumerate(row):
                prefix=tuple(row[:t])
                if prefix not in known:
                    break
                prior=known[prefix]
                if prefix not in visited:
                    visited.add(prefix)
                    for card,variable in states[prefix].items():
                        m.add_hint(variable,prior.index(card))
                        hints+=1
                h=prior.index(c)
                child=prefix+(c,)
                if h%2!=1:
                    break
                if child not in known:
                    u=(h-1)//2
                    m.add_hint(actors[child],u)
                    hints+=1
                    known[child]=action(prior,h,chart[u])

    s=cp_model.CpSolver()
    s.parameters.max_time_in_seconds=seconds
    s.parameters.num_search_workers=workers
    s.parameters.random_seed=1201
    if log:
        messages=[]
        s.parameters.log_search_progress=True
        s.parameters.log_to_stdout=False
        s.log_callback=messages.append
    verdict=s.solve(m)
    result=dict(status=s.status_name(verdict),seconds=s.wall_time,branches=s.num_branches,conflicts=s.num_conflicts,
                edges=len(actors),return_clauses=count,hints=hints,h1=h1)
    if log:
        log.write_text('\n'.join(messages),encoding='utf-8')
        result['log_sha256']=sha(log.read_bytes())
    if verdict in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        d=[None]*n
        for c,p in root.items():
            d[s.value(p)]=c
        free=iter(sorted(set(range(n))-root.keys()))
        d=[next(free) if c is None else c for c in d]
        words=trace(rows,chart,d)
        assert all(len(w)==len(r) for w,r in zip(words,rows))
        if h1:
            assert words[2][40:70]==words[2][75:105]
        result.update(deck=d,heads=words)
    return result


def tiny():
    chart=[0,1]
    rng=random.Random(1201)
    roots=list(itertools.permutations(range(5)))
    trials=[]
    for i in range(36):
        d=rng.choice(roots)
        rows=[]
        for _ in range(3):
            row=[]
            current=d
            for u in rng.choices(range(2),k=7):
                h=2*u+1
                row.append(current[h])
                current=action(current,h,chart[u])
            rows.append(row)
        if i%2:
            rows[1][i%7]=rng.randrange(5)
        expected=any(all(len(v)==7 for v in trace(rows,chart,x)) for x in roots)
        report=solve(rows,chart,2,1)
        assert report['status']==('OPTIMAL' if expected else 'INFEASIBLE')
        trials.append(expected)
    return dict(roots=len(roots),cases=len(trials),accepted=sum(trials))


def main():
    source=CORPUS.read_bytes()
    full=json.loads(source)['full']
    assert sum(map(len,full.values()))==1036
    original=PAIR.read_bytes()
    pair=json.loads(original)['fits']['first']
    chart,deck=pair['chart'],pair['deck']
    orig=trace([full[p] for p in NAMES],chart,deck)
    assert orig[0]==pair['words']['E1'] and orig[1]==pair['words']['W1']
    rows=[full[p][1:] for p in NAMES]
    initial={p:[len(x) for x in trace(rows,chart,action(deck,2*orig[idx][0]+1,chart[orig[idx][0]]))]
                  for idx,p in enumerate(NAMES[:2])}
    control,known=plant(rows,chart,1201001)
    result=dict(corpus_sha256=sha(source),code_sha256=sha(Path(__file__).read_bytes()),
                pair_sha256=sha(original),pair_raw0=list(map(len,orig)),pair_body_root=initial,
                plant=known,chart=chart,tiny=tiny(),cases=[])
    last={}

    def launch(tag,lines,depth,limit,h1=False):
        sample=[r[:depth] for r in lines]
        ident=f'{tag}_{depth or "full"}'+('_h1' if h1 else '')
        result0=solve(sample,chart,limit,16,HERE/(ident+'.log'),last.get(tag),h1)
        result0.update(label=ident,kind=tag,depth=depth,data_sha256=sha(json.dumps(sample).encode()))
        if 'deck' in result0:
            last[tag]=result0['deck']
            lengths=[len(x) for x in trace(lines,chart,result0['deck'])]
            result0['first_unreadable_raw']=[length+1 if length<len(r) else None for r,length in zip(lines,lengths)]
        result['cases'].append(result0)
        dest=HERE/'result.json'
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        tmp.replace(dest)
        print(ident,result0['status'],result0['seconds'],result0.get('first_unreadable_raw'),flush=True)
        return 'deck' in result0

    for depth,limit in ((40,18),(64,30),(84,50),(None,75)):
        if not launch('plant',control,depth,limit) or not launch('eyes',rows,depth,limit):
            return
    h1control,h1known=plant(rows,chart,1201002,True)
    result['h1plant']=h1known
    if launch('plant_h1',h1control,None,75,True):
        launch('eyes',rows,None,75,True)


if __name__=='__main__':
    main()
