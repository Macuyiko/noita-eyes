from collections import Counter
import hashlib,itertools,json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
r=json.loads((HERE/'result.json').read_bytes())
for p,h in r['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p

def invert(p):
    assert sorted(p)==list(range(83))
    q=[0]*83
    for x,y in enumerate(p):q[y]=x
    return q

def anchors(ct):
    out={}
    for name,(a,b) in dict(H3=(ct['E4'][68:102],ct['W4'][71:105]),H5=(ct['W1'][29:57],ct['E2'][34:62])).items():
        conflict=next((i for i in range(len(a)) if any((a[j]==a[i])!=(b[j]==b[i]) for j in range(i))),None)
        out[name]=dict(valid=conflict is None,first_conflict=conflict,R=len(a)-len(set(a)),distinct=len(set(a)),
                       fixed=len({a[i] for i in range(len(a)) if a[i]==b[i]}) if conflict is None else None)
    out['both_strong']=all(out[k]['valid'] and out[k]['fixed']==0 and out[k]['R']>=7 for k in ['H3','H5'])
    out['resync13']=ct['E1'][37:50]==ct['W1'][37:50]
    out['joint']=out['both_strong'] and out['resync13']
    return out

old=json.loads((ROOT/'experiments/high_period_ic_and_structured_poly/result.json').read_bytes())['models']
names=dict(chars37='TwoRotor_37_k2_slow',tokens83='TwoRotor_83tok_k2_slow',affine37='AffineInner_37_k2_slow')
decoded_cells=0;collision_cases=0
for case in r['cases']:
    key=case['key'];kind=case['kind'];assert key['kind']==kind
    gi=invert(key['g']);li=invert(key['step'])
    if kind!='tokens83':
        flat=[x for slots in key['pools'].values() for x in slots]
        assert sorted(flat)==list(range(83)) and Counter(map(len,key['pools'].values()))=={2:28,3:9}
        owner={x:p for p,slots in key['pools'].items() for x in slots}
    checked=ambiguous=0;collision_ok=False
    for panel,seq in case['ciphertext'].items():
        assert len(seq)==len(case['plaintext'][panel])
        inverse_outer=list(range(83));inverse_inner=list(range(83));counter=0
        for t in range(1,len(seq)):
            inverse_inner=[gi[x] for x in inverse_inner]
            # f^-1 = g^-t o L^-epoch. Build forward f by inversion.
            fi=[inverse_inner[inverse_outer[x]] for x in range(83)];f=invert(fi)
            emitted={}
            for p,pool in key['pools'].items():
                candidates=[f[x] for x in pool]
                allowed=[x for x in candidates if x not in seq[max(0,t-2):t]]
                if allowed:c=allowed[0]
                else:
                    allowed=[x for x in candidates if x!=seq[t-1]]
                    c=allowed[0] if allowed else ((seq[t-1]+1)%83 if kind=='tokens83' else candidates[0])
                emitted[p]=c
            assert seq[t-1] not in emitted.values()
            is_ambiguous=len(set(emitted.values()))<len(emitted)
            ambiguous+=is_ambiguous;checked+=1
            p=str(case['plaintext'][panel][t]) if kind=='tokens83' else case['plaintext'][panel][t]
            assert emitted[p]==seq[t]
            if kind!='tokens83':
                assert not is_ambiguous and owner[fi[seq[t]]]==p
                decoded_cells+=1
            else:assert is_ambiguous and len(set(emitted.values()))<=82
            collision=case['decode']['first_collision']
            if collision and panel==collision['panel'] and t==collision['position']:
                x,y=collision['inputs'];assert x!=y and emitted[x]==emitted[y]==collision['output']
                collision_ok=True
            counter+=1
            if p==('35' if kind=='tokens83' else '5') or counter>=65:
                counter=0;inverse_outer=[inverse_outer[li[x]] for x in range(83)]
    assert checked==case['decode']['states_checked']==1027
    assert ambiguous==case['decode']['ambiguous_states']
    if kind=='tokens83':assert collision_ok;collision_cases+=1
    assert anchors(case['ciphertext'])==case['anchors']
    prev=next(x for x in old[names[kind]]['samples'] if x['seed']==case['seed'])
    assert case['old_anywhere_R']==prev['max_R']

for kind,summary in r['summary'].items():
    cases=[c for c in r['cases'] if c['kind']==kind];assert len(cases)==summary['cases']==16
    assert {c['seed'] for c in cases}==set(range(780000,780016))
    assert summary['states_checked']==sum(c['decode']['states_checked'] for c in cases)
    assert summary['ambiguous_states']==sum(c['decode']['ambiguous_states'] for c in cases)
    for field,calc in [('anywhere_R7',lambda c:c['old_anywhere_R']>=7),
                       ('both_strong',lambda c:c['anchors']['both_strong']),('joint',lambda c:c['anchors']['joint'])]:
        assert summary[field]==sum(map(calc,cases))
    for h in ['H3','H5']:
        assert summary[h+'_strong']==sum(c['anchors'][h]['valid'] and c['anchors'][h]['fixed']==0 and c['anchors'][h]['R']>=7 for c in cases)

corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
assert sum(map(len,corpus.values()))==1036 and anchors(corpus)==r['observed']
tiny=0
for n in [3,4,5]:
    for mapping in itertools.product(range(1,n),repeat=n):
        assert len(set(mapping))<n;tiny+=1
out=dict(status='PASS',decoded_body_cells=decoded_cells,reachable_collision_cases=collision_cases,
         tiny_no_repeat_maps=tiny,result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
         checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
