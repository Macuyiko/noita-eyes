"""Root constraints when each panel is cut at its first card label."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from pysat.solvers import Cadical195
from naugam_header_pair_cuts import groups,prune
from naugam_header_root_join import formula,attempts

root=Path(__file__).resolve().parents[1]


def tables(rows,headers,first):
    pairsets=[]
    for row,h in zip(rows,headers):
        marked=sorted({tuple(sorted((a,c))) for a in (first,h) for c in range(83) if c!=a})
        pairsets.append(dict(groups([row],[0],marked)))
    return pairsets


def relations(headers,first,z,pairsets):
    # Gauge the first common body card to slot zero on the uncut deck.
    # If the header's root slot is x, panel cut is z-x.
    coords=np.arange(83)
    sets=np.ones((83,83),dtype=bool)
    sets[first]=coords==0
    rules={}
    for h,tables_ in zip(headers,pairsets):
        def relation(a,b):
            return tables_[a,b] if a<b else tables_[b,a].T
        phases=(z-coords)%83
        sets[h] &= relation(h,first)[z,phases]
        for c in range(83):
            if c in (h,first):
                continue
            physical=(coords[None,:]+phases[:,None])%83
            valid=relation(h,c)[z,physical] & relation(first,c)[phases[:,None],physical]
            pair=min(h,c),max(h,c)
            valid=valid if h<c else valid.T
            if pair in rules:
                rules[pair] &= valid
            else:
                rules[pair]=valid.copy()
    return sets,list(rules.items())


def fit(rows,headers,first,z,pairsets,key=None):
    sets,rules=relations(headers,first,z,pairsets)
    if key is not None:
        x=[(key.index(c)-key.index(first))%83 for c in range(83)]
        assert all(sets[c,p] for c,p in enumerate(x))
        assert all(mat[x[a],x[b]] for (a,b),mat in rules)
    if not prune(sets,rules):
        return dict(status='domain contradiction')
    cnf,ids=formula(sets,rules)
    with Cadical195(bootstrap_with=cnf) as sat:
        sat.conf_budget(30000)
        given=[] if key is None else [ids[c][v] for c,v in enumerate(x)]
        ok=sat.solve_limited(assumptions=given)
        if ok:
            model=set(sat.get_model())
            positions=[next(p for p,v in xs.items() if v in model) for xs in ids]
            cuts=[(z-positions[h])%83 for h in headers]
            issues=attempts(positions,rows,cuts)
            if key is not None:
                assert not issues
            return dict(status='physical fit' if not issues else 'projection SAT',
                        positions=positions,cuts=cuts,failures=[(p,t+1) for p,t,_ in issues])
        return dict(status='UNKNOWN' if ok is None else 'projection UNSAT')


def plant(template,headers,first,z,seed):
    rng=random.Random(seed)
    key=list(range(83)); rng.shuffle(key)
    origin=key.index(first)
    for h in headers:
        # Form a narrow cluster of cuts to permit the same physical opening tree.
        index=headers.index(h)
        cut=(index+1)%83
        pos=(origin+z-cut)%83
        assert pos!=origin
        j=key.index(h)
        key[pos],key[j]=key[j],key[pos]
    cuts=[(z-key.index(h))%83 for h in headers]
    from naugam_relative_cuts import trie
    rows=[[] for _ in headers]
    def visit(node,state,t):
        used=set()
        for _,(ids,child) in node.items():
            opts=[x for x in range(83) if x not in used and all((x+cuts[i])%83<41 for i in ids)]
            x=origin if t==0 else rng.choice(opts)
            assert x in opts
            used.add(x)
            for i in ids: rows[i].append(state[x])
            nxt=state.copy()
            j=(x+33)%83
            nxt[x],nxt[j]=nxt[j],nxt[x]
            visit(child,nxt[-8:]+nxt[:-8],t+1)
    visit(trie(template),key,0)
    return rows,key


if __name__=='__main__':
    src=root/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    first=rows[0][0]
    assert all(r[0]==first for r in rows) and first not in headers
    controls=[]
    for z in (0,82):
        synth,key=plant(rows,headers,first,z,1974001+z)
        result=fit(synth,headers,first,z,tables(synth,headers,first),key)
        assert result['status']=='physical fit'
        controls.append(sha256(bytes(key)).hexdigest())
    bank=tables(rows,headers,first)
    results={z:fit(rows,headers,first,z,bank) for z in (0,82)}
    print({z:r['status'] for z,r in results.items()})
    paths=(src,Path(__file__),*[Path(__file__).with_name(s+'.py') for s in (
        'naugam_header_pair_cuts','naugam_header_root_join','naugam_relative_cuts')])
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='All raw[1,end), external header is a card label; place that card at physical slot z before each body. D33 S8 K41 common unknown master deck. All target exposed.',
        planted_key_hashes=controls,hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
