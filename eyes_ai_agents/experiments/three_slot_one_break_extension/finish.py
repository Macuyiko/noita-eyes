import json
import random
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PRIOR=BASE/'three_slot_common_opening'
SITES=BASE/'three_slot_gap_disagreements'
for path in (SITES,PRIOR):
    sys.path.insert(0,str(path))
from audit import digest, encode, load, read, transports
from exact_sites import solve_centre


def changed_hint(control,moves):
    true=control['root']
    first={c for row in control['rows'] for c in row[:52]}
    free=[c for c in true if c not in first]
    rng=random.Random(control['seed']+10000)
    for _ in range(64):
        permutation=iter(rng.sample(free,len(free)))
        hint=[c if c in first else next(permutation) for c in true]
        lengths=[len(read(row,hint,moves)[0]) for row in control['rows']]
        if 52<=min(lengths)<56:
            return hint,lengths
    raise RuntimeError('Could not construct a control hint stopping before 56')


def main():
    source,source_hash=load(HERE.parents[1]/'data/corpus.json')
    base,base_hash=load(HERE/'result.json')
    prior,prior_hash=load(PRIOR/'result.json')
    split,split_hash=load(SITES/'result.json')
    assert all(file['corpus_sha256']==source_hash for file in (base,prior,split))
    assert base['gap_sha256']==split_hash and base['model_sha256']==prior_hash
    assert sum(map(len,source['full'].values()))==1036
    chart=prior['chart']
    moves=transports(chart)
    opening=split['opening']
    target=[source['full'][k][1:] for k in ('E1','W1','E2')]
    out=dict(corpus_sha256=source_hash,base_sha256=base_hash,prior_sha256=prior_hash,
             code_sha256=digest(Path(__file__).read_bytes()),
             solver_sha256=digest((SITES/'exact_sites.py').read_bytes()),cases=[])
    deadline=time.perf_counter()+360

    for site in (33,36):
        assert str(site) in base['targets']
        t=site-1
        control=base['controls'][str(site)]
        hint,lengths=changed_hint(control,moves)
        hints=dict(plant=hint,eyes=base['targets'][str(site)][-1]['deck'])
        datasets=dict(plant=control['rows'],eyes=target)
        for depth,budget in ((56,65),(60,90),(64,110)):
            passed=True
            for kind,rows in datasets.items():
                if time.perf_counter()>deadline:
                    return
                data=[row[:depth] for row in rows]
                label=f'{site}_{kind}_{depth}'
                before=[len(read(row,hints[kind],moves)[0]) for row in rows]
                q=solve_centre(data,chart,24,budget,16,HERE/(label+'.log'),hints[kind],
                              opening=opening,runs=((28,t),(t+1,49)),break_at=t)
                q.update(kind=kind,label=label,raw_difference=site,depth=depth,budget=budget,
                         initial_lengths=before,prefix_sha256=digest(json.dumps(data).encode()))
                if 'deck' in q:
                    words,root=q['heads'],q['deck']
                    assert all(word[:24]==opening for word in words)
                    assert [p for p in range(29,50) if words[0][p-1]!=words[1][p-1]]==[site]
                    assert [encode(word,root,moves) for word in words]==data
                    hints[kind]=root
                    q['body_lengths']=[len(read(row,root,moves)[0]) for row in rows]
                    q['deck_sha256']=digest(bytes(root))
                out['cases'].append(q)
                (HERE/'exact.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
                print(label,q['status'],q['seconds'],q.get('body_lengths'),flush=True)
                if 'deck' not in q:
                    passed=False
                    break
            if not passed:
                break


if __name__=='__main__':
    main()
