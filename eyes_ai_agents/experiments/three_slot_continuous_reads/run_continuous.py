import json
import random
import sys
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
LAYER=BASE/'three_slot_layer_domains'
ORIGIN=BASE/'three_slot_origin_extension'
SHARED=BASE/'three_slot_shared_reads'
CORPUS=HERE.parents[1]/'data/corpus.json'
NAMES=('E1','W1','E2')
RUNS=((28,49),)
for source in (PRIOR,LAYER):
    sys.path.insert(0,str(source))
from run import action, sha
from audit import encode, read, transports
from marked import check as sample_cut
from run_layers import check_witness, propagate
from exact_continuous import solve_centre


def plant(rows, chart, opening, seed):
    rng=random.Random(seed)
    root=rng.sample(range(83),83)
    k=len(chart)
    moves=transports(chart)
    states=[root.copy() for _ in rows]
    words=[[] for _ in rows]
    observed=[[] for _ in rows]

    def act(panel,u):
        h=2*u+1
        words[panel].append(u)
        observed[panel].append(states[panel][h])
        states[panel]=action(states[panel],h,chart[u])

    for t in range(max(map(len,rows))):
        if t<len(opening):
            for panel in range(3):
                act(panel,opening[t])
            continue
        if t<56:
            equal=rows[0][t]==rows[1][t]
            if equal or any(lo<=t<hi for lo,hi in RUNS):
                same=[a for a in range(k) if (states[0][2*a+1]==states[1][2*a+1])==equal]
                if not same:
                    return None
                a=b=rng.choice(same)
            else:
                a=rng.randrange(k)
                b=rng.choice([a2 for a2 in range(k) if states[1][2*a2+1]!=states[0][2*a+1]])
            act(0,a)
            act(1,b)
            c=rng.choice([u for u in range(k) if u not in (a,b)]) if t==24 else rng.randrange(k)
            act(2,c)
        else:
            for panel,row in enumerate(rows):
                if t<len(row):
                    act(panel,rng.randrange(k))
    assert all(observed[i]==encode(words[i],root,moves) for i in range(3))
    assert [a==b for a,b in zip(observed[0][:56],observed[1][:56])]==[a==b for a,b in zip(rows[0][:56],rows[1][:56])]
    assert len({row[24] for row in observed})==3
    assert all(words[0][lo:hi]==words[1][lo:hi] for lo,hi in RUNS)
    return observed,root,words


def partial_hint(root, opening, rows, chart, seed):
    known=set(rows[0][:len(opening)])
    rng=random.Random(seed)
    remaining=rng.sample([c for c in root if c not in known],len(root)-len(known))
    unknown=iter(remaining)
    hint=[c if c in known else next(unknown) for c in root]
    assert encode(opening,hint,transports(chart))==rows[0][:len(opening)]
    return hint


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    records=(PRIOR/'result.json',PRIOR/'marked.json',ORIGIN/'common.json',SHARED/'result.json')
    bodies={p.relative_to(BASE).as_posix():p.read_bytes() for p in records}
    prior,mark,extension,shared=map(json.loads,bodies.values())
    assert all(r['corpus_sha256']==sha(raw) for r in (prior,mark,extension,shared))
    chart=prior['chart']
    moves=transports(chart)
    rows=[full[name][1:] for name in NAMES]
    previous=next(c for c in extension['cases'] if c['kind']=='eyes' and c['depth']==52)
    opening=previous['heads'][0][:24]
    assert all(w[:24]==opening for w in previous['heads'])
    assert opening==shared['opening']
    for seed in range(1206001,1206065):
        case=plant(rows,chart,opening,seed)
        if case is not None:
            control,key,words=case
            break
    else:
        raise RuntimeError('No matched physical control in 64 attempts')
    pivot=read(control[0][:24],key,moves)[1]
    result=dict(corpus_sha256=sha(raw),inputs={path:sha(v) for path,v in bodies.items()},
                source={p.relative_to(BASE).as_posix():sha(p.read_bytes()) for p in
                        (Path(__file__),HERE/'exact_continuous.py',LAYER/'run_layers.py',PRIOR/'marked.py')},
                plant=dict(seed=seed,attempts=seed-1206000,rows=control,deck=key,words=words,deck_sha256=sha(bytes(key))),
                opening=opening,raw_tied_runs=[[a+1,b+1] for a,b in RUNS],cases=[])
    controls=sample_cut(control,chart,24,pivot)
    hints={name:partial_hint(recent,opening,data,chart,seed)
           for name,recent,data,seed in (('plant',key,control,1206066),('eyes',previous['deck'],rows,1206067))}
    result['initial_hints']={tag:sha(bytes(root)) for tag,root in hints.items()}
    datasets={}
    for tag,data,support in (('plant',control,controls),('eyes',rows,mark['cases']['eyes'])):
        slots,actors,history=propagate(data,chart)
        assert slots is not None
        if tag=='plant':
            result['plant']['physical_position_checks']=check_witness(data,chart,key,slots,actors)
            support=dict(single={str(k):v for k,v in support['single'].items()},pairs=support['pairs'])
        datasets[tag]=(data,slots,actors,support)
        result[tag+'_propagation']=history
    dest=HERE/'result.json'

    for depth,budget in ((52,80),(56,100)):
        for tag,(data,slots,actors,support) in datasets.items():
            sample=[row[:depth] for row in data]
            label=f'{tag}_{depth}'
            case=solve_centre(sample,chart,24,budget,16,HERE/(label+'.log'),hints[tag],
                              support=support,domains=slots,actors=actors,opening=opening,runs=RUNS)
            case.update(label=label,kind=tag,depth=depth,budget=budget,prefix_sha256=sha(json.dumps(sample).encode()))
            if 'deck' in case:
                root,decoded=case['deck'],case['heads']
                assert all(decoded[0][lo:hi]==decoded[1][lo:hi] for lo,hi in RUNS)
                assert [encode(w,root,moves) for w in decoded]==sample
                hints[tag]=root
                case['deck_sha256']=sha(bytes(root))
                lengths=[len(read(row,root,moves)[0]) for row in data]
                case['first_unreadable_raw']=[n+1 if n<len(row) else None for n,row in zip(lengths,data)]
                agreement={}
                for lo,hi in RUNS:
                    a,b=[read(row[:lo],root,moves)[1] for row in data[:2]]
                    relative=dict(zip(a,b))
                    assert all(relative[x]==y for x,y in zip(data[0][lo:hi],data[1][lo:hi]))
                    agreement[str(lo+1)]=sum(x==y for x,y in relative.items())
                case['pre_run_agreeing_slots']=agreement
            result['cases'].append(case)
            tmp=dest.with_suffix('.tmp')
            tmp.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
            tmp.replace(dest)
            print(label,case['status'],case['seconds'],case.get('first_unreadable_raw'),flush=True)
            if 'deck' not in case:
                return


if __name__=='__main__':
    main()
