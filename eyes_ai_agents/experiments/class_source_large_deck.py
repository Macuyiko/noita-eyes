"""Physically complete folded candidate on an unconstrained larger deck."""
import hashlib
import json
from pathlib import Path
from class_source_paths import obligations,fold
from class_source_meeting import case_data,ROOT


def build(raw,plain,cls):
    heads,edges=fold(obligations(raw,plain,cls),sorted(cls))
    vertices=sorted(set(heads.values())|{u for u,g in edges}|set(edges.values()))
    ids={u:i for i,u in enumerate(vertices)}
    heads={c:ids[u] for c,u in heads.items()}
    forward={(ids[u],g):ids[v] for (u,g),v in edges.items()}
    inverse={(v,g):u for (u,g),v in forward.items()}
    assert len(inverse)==len(forward)
    size=len(ids)
    fixed={}
    for p,text in plain.items():
        init={}
        for t,c in enumerate(raw[p]):
            if c in init.values():
                continue
            v=heads[text[t]]
            for j in range(t-1,-1,-1):
                g=cls[text[j]]
                if (v,g) not in inverse:
                    inverse[v,g]=size
                    forward[size,g]=v
                    size+=1
                v=inverse[v,g]
            assert v not in init
            init[v]=c
        fixed[p]=init
    size=max(size,83)
    perms={}
    for g in set(cls.values()):
        row=[forward.get((v,g)) for v in range(size)]
        spare=iter(sorted(set(range(size))-{x for x in row if x is not None}))
        perms[g]=[next(spare) if x is None else x for x in row]
        assert sorted(perms[g])==list(range(size))
    initial={}
    for p,init in fixed.items():
        spare=iter(sorted(set(range(size))-set(init.values())))
        deck=[init[v] if v in init else next(spare) for v in range(size)]
        initial[p]=deck.copy()
        for h,c in zip(plain[p],raw[p]):
            assert deck[heads[h]]==c
            moved=[None]*size
            for u,v in enumerate(perms[cls[h]]):
                moved[v]=deck[u]
            deck=moved
    return dict(size=size,folded_vertices=len(ids),key_sha256=hashlib.sha256(json.dumps(
        [heads,perms,initial],sort_keys=True).encode()).hexdigest())


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    src=ROOT/'experiments/inverse_successor_head/result.json'
    models=Path(__file__).with_name('class_source_nonreturns.json')
    raw={p:r[2:] for p,r in json.loads(path.read_text())['full'].items()}
    case=next(c for c in json.loads(src.read_text(encoding='utf8'))['cases'] if c['name']=='actual' and c['profile']=='printable')
    plain=case_data(raw,case)
    reports={str(r['k']):build(raw,plain,r['classes']) for r in json.loads(models.read_text())['results'] if r['case']=='actual'}
    print(reports)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(reports=reports,coords='raw2:end private IVs',
        hashes={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in
        [path,src,models,Path(__file__),Path(__file__).with_name('class_source_paths.py'),Path(__file__).with_name('class_source_meeting.py')]})))
