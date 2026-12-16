import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    report=json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    prior_path=ROOT/'experiments/xor_feedback/result.json'
    corpus_path=ROOT/'data/corpus.json'
    corpus=json.loads(corpus_path.read_text(encoding='utf-8'))
    prior=json.loads(prior_path.read_text(encoding='utf-8'))
    for p,field in [(corpus_path,'corpus_sha256'),(prior_path,'prior_result_sha256'),(HERE/'PLAN.md','plan_sha256'),(HERE/'run.py','producer_sha256')]:
        assert report[field]==sha(p)
    assert report['prior_result_sha256']=='453c3aebe91dd670315e53b55a6ba1d85708971b8c609ff1cb50e6f3a320d829'
    raw=corpus['full']; assert sum(map(len,raw.values()))==1036
    pairs=[]
    for name in corpus['names']:
        row=raw[name]
        stop=(2*len(row))//3
        for previous_index,current_index in zip(range(1,stop-1),range(2,stop)):
            pairs.append((name,current_index,row[previous_index],row[current_index]))
    states=sorted({pair[2] for pair in pairs})
    assert len(pairs)==report['prefix_pairs']==670
    assert states==report['reached_previous_states']==list(range(83))
    # Direct candidate-code pairs, rather than grouping codes by output.
    edges=set()
    for a in range(128):
        for b in range(a+1,128):
            if any(((a^previous)-(b^previous))%83==0 for previous in states):
                edges.add((a,b))
    assert edges=={(a,b) for a,b,previous,current in report['edges']}
    for a,b,previous,current in report['edges']:
        assert previous in states
        assert (a^previous)%83==(b^previous)%83==current
    bitclass=lambda p:(p%2)^int(p>=64)

    def audit_components(vertices,certificates):
        assert sorted(x for c in certificates for x in c['nodes'])==sorted(vertices)
        owner={}
        for i,c in enumerate(certificates):
            nodes=set(c['nodes'])
            assert len(nodes)==len(c['nodes']) and nodes
            assert len(c['tree'])==len(nodes)-1
            reached={min(nodes)}
            pending=c['tree'][:]
            while pending:
                previous_count=len(pending)
                for a,b in pending[:]:
                    assert a in nodes and b in nodes and tuple(sorted((a,b))) in edges
                    if a in reached or b in reached:
                        reached.update((a,b));pending.remove([a,b])
                assert len(pending)<previous_count
            assert reached==nodes
            assert len({bitclass(p) for p in nodes})==1
            owner.update({p:i for p in nodes})
        assert all(owner[a]==owner[b] for a,b in edges if a in owner and b in owner)
    audit_components(range(128),report['full_components'])
    assert sorted(len(c['nodes']) for c in report['full_components'])==[64,64]
    even=set(range(0,128,2))
    assert not any(a in even and b in even for a,b in edges)
    # Offset K acts as a bijection of the83outputs, so K0suffices here.
    for previous in range(83):
        assert len({(p^previous)%83 for p in even})==64
        for current in range(83):
            z=current
            candidates=[z^previous]+([(z+83)^previous] if z+83<128 else [])
            assert len({bitclass(p) for p in candidates})==1
    assert [c['K'] for c in report['actual']]==list(range(83))
    for case in report['actual']:
        K=case['K'];forced={}
        for name,i,previous,current in pairs:
            z=(current-K)%83
            pre=[z^previous]+([(z+83)^previous] if z+83<128 else [])
            if len(pre)==1:
                forced.setdefault(pre[0],[name,i,previous,current])
        B=set(case['mandatory_codes'])
        assert sorted(B)==sorted(forced)==[p for p,w in prior['actual'][K]['witnesses']]
        assert len(B)>83
        assert {int(p):w for p,w in case['forcing_witnesses'].items()}==forced
        for p,(name,i,previous,current) in forced.items():
            assert 2<=i<(2*len(raw[name]))//3
            assert raw[name][i-1:i+1]==[previous,current]
            assert ((p^previous)+K)%83==current
        collision=case['collision'];a,b=collision['codes'];previous=collision['previous']
        assert a!=b and a in B and b in B and previous in states
        assert ((a^previous)+K)%83==((b^previous)+K)%83==collision['current']
        assert len(case['induced_components'])==2
        audit_components(B,case['induced_components'])
        attached=case['optional_attachments']
        assert sorted(p for p,q in attached)==sorted(set(range(128))-B)
        for p,q in attached:
            assert q in B and tuple(sorted((p,q))) in edges
        assert case['at_most_two_alias_symbols'] is True
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'offsets_injective_code_excluded':83,'offsets_alias_alphabet_at_most_two':83,
             'edges':len(edges),'full_component_sizes':[64,64],'prefix_pairs':670,
             'reserve_used_for_exclusion':False}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
