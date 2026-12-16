import random
from common import *
def main():
    assert read(HERE/'preflight.json')['status']=='PASS_PHASE_EQUIVALENCE_AND_SOFT_HINT_TINY_ORACLES';assert not OUT.exists();OUT.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=read(corpus);lengths=[len(data['full'][n]) for n in NAMES];cuts=[2*n//3 for n in lengths];r=source_ring()
    for i in range(4):
        order=random.Random(seed(f'plant{i}|output')).sample(range(83),83);rng=random.Random(seed(f'plant{i}|text'));text=[[rng.choice(sorted(set(r))) for _ in range(n)] for n in lengths];rows,traces=encode(r,order,text);perm=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,raw,out in [(f'plant{i}',rows,order),(f'conjugate{i}',[[perm[c] for c in row] for row in rows],[perm[c] for c in order])]:
            folder=OUT/name;folder.mkdir();q=[out.index(v) for v in range(83)];assert decode(r,q,raw)[0]==text
            save(folder/'source.json',dict(raw_rows=raw,plain=text,q=q,key_sha256=digest(q),output_order=out,traces=traces,output_seed=seed(f'plant{i}|output'),text_seed=seed(f'plant{i}|text'),conjugate_permutation=perm if name.startswith('conjugate') else None))
            save(folder/'input.json',dict(rows=[row[:c] for row,c in zip(raw,cuts)],ring=r,seed=seed(f'plant{i}|estimator')))
    save(OUT/'preparation.json',dict(lengths=lengths,cuts=cuts,corpus_sha256=sha(corpus),preflight_sha256=sha(HERE/'preflight.json'),derivation_sha256=sha(HERE/'derivation.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','model.py','generate.py','worker.py','run.py']}));print('N130 prepared4neworiginals+4conjugates/no actualfits.')
if __name__=='__main__':main()
