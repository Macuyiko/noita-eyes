"""Rebuild the target byte stream, replay the planted control, and verify the read-set transfer."""
import hashlib
import json
import math
from pathlib import Path
import sys
from run import HERE,OLD,ROOT,sha

sys.path.insert(0,str(OLD))
import encode
import oracle

def main(external=False):
    experiment=ROOT/'experiments/naugam_eyes_sat' if external else OLD
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][n] for n in data['names']]
    assert [len(r) for r in rows]==[99,103,118,102,137,124,119,120,114]
    if external:
        rows=[r[1:] for r in rows]
    schema=json.loads((experiment/'actual_schema.json').read_text())
    circuit,rebuilt=encode.build(rows,(83,33,8,41))
    assert all(schema[k]==json.loads(json.dumps(v)) for k,v in rebuilt.items())
    digest=hashlib.sha256()
    digest.update(f'p cnf {circuit.n} {len(circuit.clauses)}\n'.encode())
    for cl in circuit.clauses:
        digest.update((' '.join(map(str,cl))+' 0\n').encode())
    assert digest.hexdigest()==sha(experiment/'inputs/actual.cnf')
    del circuit,rebuilt,schema
    src=json.loads((experiment/'controls.json').read_text())[1]
    ctl=json.loads((experiment/'control_schema.json').read_text())
    truth=(experiment/'control_known.bin').read_bytes()
    control=oracle.scan_cnf(experiment/'control.cnf',truth)
    w=oracle.physical_model(ctl,truth)
    assert w['key']==src['key'] and w['inputs']==src['inputs']
    assert oracle.encrypt(w['inputs'],w['key'],ctl['parameter'])==src['rows']
    # Conjugate all operations by x -> a*x+b on a literal deck.
    # Every nonzero multiplier is checked on all 1036 source inputs.
    for a in range(1,83):
        b=(31*a)%83
        key=[None]*83
        for h,c in enumerate(src['key']):
            key[(a*h+b)%83]=c
        for row,word in zip(src['rows'],src['inputs'],strict=True):
            deck=key.copy()
            for c,h in zip(row,word,strict=True):
                i=(a*h+b)%83
                assert deck[i]==c
                j=(i+a*33)%83
                deck[i],deck[j]=deck[j],deck[i]
                shift=a*8%83
                deck=deck[-shift:]+deck[:-shift]
    from itertools import combinations
    for n in [5,7,9,11,13]:
        m=n//2
        windows=[{(i+j)%n for i in range(m)} for j in range(n)]
        for k in range(1,m+1):
            assert sum(any(set(s)<=w for w in windows) for s in combinations(range(n),k))==n*math.comb(m-1,k-1)
    out=dict(cnf_sha256=digest.hexdigest(),control=control,states=w['states_checked'],
             control_key_sha256=hashlib.sha256(bytes(w['key'])).hexdigest(),
             affine_source_cells=82*sum(map(len,rows)),parameter_pairs=[[a*33%83,a*8%83] for a in range(1,83)],
             per_pair_readsets={str(k):83*math.comb(40,k-1) for k in range(1,42)},
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',experiment/'encode.py',experiment/'oracle.py',experiment/'actual_schema.json',experiment/'control_schema.json',experiment/'controls.json',experiment/'control_known.bin',experiment/'control.cnf',HERE/'prove.sh',HERE/'run.py',Path(__file__)]})
    ((HERE/'external' if external else HERE)/'audit.json').write_text(json.dumps(out,indent=2))
    print('CNF, full planted assignment and all 82 conjugacies checked',flush=True)
if __name__=='__main__':
    main('--external' in sys.argv)


