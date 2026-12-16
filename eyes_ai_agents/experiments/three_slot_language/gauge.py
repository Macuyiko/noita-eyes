import itertools
import json
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from prefix import optimize
from run import ANCHORS, CORPUS, FIT, HERE, K, groups, physical, sha


def chart_shape(chart):
    children=defaultdict(list)
    for actor,attached in enumerate(chart):
        children[attached].append(actor)

    @lru_cache(None)
    def imprint(u):
        return tuple(tuple(sorted(imprint(v) for v in children.get(2*u+b,()))) for b in (1,2))

    sym=[]
    for slot,actors in children.items():
        signatures=defaultdict(list)
        for u in actors:
            signatures[imprint(u)].append(u)
        for shape,members in signatures.items():
            if len(members)>1:
                assert shape==((),())
                sym.append(dict(slot=slot,actors=members,order=math.factorial(len(members))))
    order=math.prod(g['order'] for g in sym)
    leaves=[x['actors'] for x in sym]
    assert leaves==groups(chart)
    checked=0
    for action in itertools.product(*(itertools.permutations(g) for g in leaves)):
        mapping=list(range(K))
        for a,b in zip(leaves,action):
            for u,v in zip(a,b):
                mapping[u]=v
        slots=[0]+[2*u+off for u in mapping for off in (1,2)]
        assert all(chart[mapping[u]]==slots[z] for u,z in enumerate(chart))
        checked+=1
    assert checked==order
    return sym,order


def complete_domains(words,names,leaves):
    output=[]
    for w,p in zip(words,names):
        maybe=set(w)
        if p not in ANCHORS:
            for family in leaves:
                if maybe.intersection(family):
                    maybe.update(family)
        # Inventory entries are never aligned or physically read.
        output.append(w+sorted(maybe-set(w)))
    return output


def main():
    raw=CORPUS.read_bytes()
    ct=json.loads(raw)
    names=ct['names']
    rows=[ct['full'][p] for p in names]
    assert sum(map(len,rows))==1036
    original=FIT.read_bytes()
    base=json.loads(original)
    chart=base['recipe']
    leaves=groups(chart)
    words=[base['panels'][n]['word'] for n in names]
    decks=[base['panels'][n]['deck'] for n in names]
    previous=(HERE/'prefix.json').read_bytes()
    pref=json.loads(previous)
    assert pref['witness_sha256']==sha(original)
    sym,order=chart_shape(chart)
    expanded=complete_domains(words,names,leaves)
    out=dict(corpus_sha256=sha(raw),witness_sha256=sha(original),prefix_sha256=sha(previous),
             code_sha256=sha(Path(__file__).read_bytes()),symmetries=sym,order=order,cases=[])
    for item in pref['cases']:
        if item['name']=='fixed_openings':
            continue
        name=item['name']
        log=HERE/f'gauge_{name}.log'
        result=optimize(expanded,names,leaves,item['edges'],15,16,log)
        result.update(name=name,log=log.name)
        if 'permutation' in result:
            perms=result['permutation']
            assert [physical(chart,d,w,p) for d,w,p in zip(decks,words,perms)]==rows
            seen={p[u] for w,p in zip(words,perms) for u in w}
            result['actual_used_actors']=len(seen)
            result['actual_meanings']=sum(bool(set(g)&seen) for g in result['components'])
        out['cases'].append(result)
        print(name,result['status'],result['bound'],result.get('actual_meanings'),flush=True)
    (HERE/'gauge.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
