import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PRIOR=ROOT/'experiments/xor_feedback'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def label(p):
    return (p&1)^((p>>6)&1)


def graph(previous_states):
    edges={}
    for previous in previous_states:
        seen={}
        for p in range(128):
            c=(p^previous)%83
            if c in seen:
                q=seen[c]
                edges.setdefault((q,p),[previous,c])
            seen[c]=p
    return edges


def components(vertices,edges):
    remaining=set(vertices)
    adjacency={p:set() for p in remaining}
    for p,q in edges:
        if p in remaining and q in remaining:
            adjacency[p].add(q); adjacency[q].add(p)
    out=[]
    while remaining:
        root=min(remaining); remaining.remove(root)
        todo=[root]; nodes=[root]; tree=[]
        while todo:
            p=todo.pop()
            for q in sorted(adjacency[p]):
                if q in remaining:
                    remaining.remove(q); todo.append(q); nodes.append(q)
                    tree.append([p,q])
        out.append({'nodes':sorted(nodes),'tree':tree})
    return out


def main():
    edges=graph(range(83))
    comps=components(range(128),edges)
    assert sorted(len(c['nodes']) for c in comps)==[64,64]
    assert all(len({label(p) for p in c['nodes']})==1 for c in comps)
    assert len(components(range(0,128,2),edges))==64
    for previous in range(83):
        for K in range(83):
            assert len({((p^previous)+K)%83 for p in range(0,128,2)})==64
        buckets={}
        for p in range(128):
            c=(p^previous)%83
            buckets.setdefault(c,set()).add(label(p))
        assert all(len(v)==1 for v in buckets.values())
    # Existing data exposed; this begins new target consequence evaluation.
    corpus_path=ROOT/'data/corpus.json'
    corpus=json.loads(corpus_path.read_text(encoding='utf-8'))
    raw=corpus['full']; assert sum(map(len,raw.values()))==1036
    pairs=[(name,i,row[i-1],row[i]) for name,row in raw.items() for i in range(2,2*len(row)//3)]
    assert len(pairs)==670
    states=sorted({previous for name,i,previous,current in pairs})
    assert states==list(range(83))
    prior=json.loads((PRIOR/'result.json').read_text(encoding='utf-8'))
    actual=[]
    for K in range(83):
        forced={}
        for name,i,previous,current in pairs:
            pre=[p for p in range(128) if ((p^previous)+K)%83==current]
            if len(pre)==1:
                forced.setdefault(pre[0],[name,i,previous,current])
        old=prior['actual'][K]
        assert sorted(forced)==[p for p,w in old['witnesses']]
        B=sorted(forced)
        assert len(B)>83
        cc=components(B,edges)
        attachments=[]
        for p in sorted(set(range(128))-set(B)):
            neighbors=[q for q in B if tuple(sorted((p,q))) in edges]
            attachments.append([p,neighbors[0] if neighbors else None])
        two_classes=(len(cc)==2 and all(len({label(p) for p in c['nodes']})==1 for c in cc)
                     and all(q is not None for p,q in attachments))
        # One explicit noninjectivity certificate at reached state66.
        previous=66; seen={}; collision=None
        for p in B:
            c=((p^previous)+K)%83
            if c in seen:
                collision={'previous':previous,'codes':[seen[c],p],'current':c}
                break
            seen[c]=p
        assert collision is not None
        actual.append({'K':K,'mandatory_codes':B,'forcing_witnesses':forced,
                       'collision':collision,'induced_components':cc,
                       'optional_attachments':attachments,'at_most_two_alias_symbols':two_classes})
    report={'corpus_sha256':sha(corpus_path),'prior_result_sha256':sha(PRIOR/'result.json'),
            'plan_sha256':sha(HERE/'PLAN.md'),'producer_sha256':sha(Path(__file__)),
            'prefix_pairs':len(pairs),'reached_previous_states':states,
            'edges':[[p,q,previous,c] for (p,q),(previous,c) in sorted(edges.items())],
            'full_components':comps,'actual':actual}
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('Full graph edges',len(edges),'components',list(map(lambda c:len(c['nodes']),comps)))
    print('Mandatory counts',min(len(c['mandatory_codes']) for c in actual),max(len(c['mandatory_codes']) for c in actual))
    print('Injective-coded reversible offsets: NONE')
    print('At most two alias symbols:',sum(c['at_most_two_alias_symbols'] for c in actual),'of83offsets')


if __name__=='__main__':
    main()
