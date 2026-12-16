import random
from common import *
def main():
    assert read(HERE/'preflight.json')['status']=='PASS_MECHANICS_AND_TINY_CP_NOT_FULL_RECOVERY';assert not OUT.exists();OUT.mkdir()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=read(corpus);lengths=[len(data['full'][n]) for n in NAMES];cuts=[2*n//3 for n in lengths];assert sum(cuts)==688
    ring=source_ring();alphabet=sorted(set(ring))
    for i in range(4):
        keyseed=seed(f'plant{i}|output');textseed=seed(f'plant{i}|text');order=random.Random(keyseed).sample(range(83),83);rng=random.Random(textseed);texts=[[rng.choice(alphabet) for _ in range(n)] for n in lengths];rows,traces=encode(ring,order,texts)
        assert all(t[1]<=66 for trace in traces for t in trace);q=[order.index(c) for c in range(83)];decoded,_=decode(ring,q,rows);assert decoded==texts
        permutation=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,raw,qkey in [(f'plant{i}',rows,q),(f'conjugate{i}',[[permutation[c] for c in row] for row in rows],[q[permutation.index(c)] for c in range(83)])]:
            folder=OUT/name;folder.mkdir();prefix=[row[:c] for row,c in zip(raw,cuts)];canon,labelorder=canonical(prefix);coverage=len(set(sum(prefix,[])))
            save(folder/'source.json',dict(index=i,kind='original' if name.startswith('plant') else 'conjugate',raw_rows=raw,plain=texts,output_order=order if name.startswith('plant') else [permutation[c] for c in order],q=qkey,source_traces=traces,output_seed=keyseed,text_seed=textseed,conjugate_permutation=permutation if name.startswith('conjugate') else None,prefix_coverage=coverage,key_sha256=digest(qkey)))
            save(folder/'input.json',dict(rows=prefix,ring=ring,n=83,seed=128,wall=300))
            save(folder/'canonical.json',dict(rows=canon,label_order=labelorder))
    save(OUT/'preparation.json',dict(lengths=lengths,cuts=cuts,corpus_sha256=sha(corpus),source_ring_sha256=digest(ring),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','model.py','generate.py','worker.py','run.py']}))
    print('Prepared4 fresh original keys and4 conjugates; no actual fits.')
if __name__=='__main__':main()
