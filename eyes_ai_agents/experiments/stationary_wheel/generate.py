import random
from common import *
def main():
    assert read(HERE/'preflight.json')['status']=='PASS_STATIONARY_AND_ORDERING_MECHANICS';assert not OUT.exists();OUT.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';data=read(corpus);lengths=[len(data['full'][n]) for n in NAMES];cuts=[2*n//3 for n in lengths];r=ring()
    for i in range(4):
        order=random.Random(seed(f'plant{i}|output')).sample(range(83),83);rng=random.Random(seed(f'plant{i}|text'));plain=[[rng.choice(sorted(set(r))) for _ in range(n)] for n in lengths];rows,traces=encode(r,order,plain);permutation=random.Random(seed(f'plant{i}|conjugate')).sample(range(83),83)
        for name,raw,out in [(f'plant{i}',rows,order),(f'conjugate{i}',[[permutation[c] for c in row] for row in rows],[permutation[c] for c in order])]:
            folder=OUT/name;folder.mkdir();q=[out.index(v) for v in range(83)];assert decode(r,q,raw)[0]==plain
            save(folder/'source.json',dict(raw_rows=raw,plain=plain,q=q,key_sha256=digest(q),output_order=out,traces=traces,output_seed=seed(f'plant{i}|output'),text_seed=seed(f'plant{i}|text'),conjugate_permutation=permutation if name.startswith('conjugate') else None))
            save(folder/'input.json',dict(rows=[row[:c] for row,c in zip(raw,cuts)],ring=r,seed=seed(f'plant{i}|fit')))
    save(OUT/'preparation.json',dict(lengths=lengths,cuts=cuts,corpus_sha256=sha(corpus),preflight_sha256=sha(HERE/'preflight.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','common.py','kernel.py','optimizer.py','worker.py','generate.py','run.py']}));print('N129 prepared4fresh sources and4conjugates; no fits.')
if __name__=='__main__':main()
