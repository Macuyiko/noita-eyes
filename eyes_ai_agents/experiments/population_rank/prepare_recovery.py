import hashlib,importlib.util,json,random
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'recovery'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N118|'+s).encode()).digest()[:8],'big')
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2);f.write('\n')
def chunks(v,lengths):
    result=[];at=0
    for n in lengths:result.append(list(map(int,v[at:at+n])));at+=n
    assert at==len(v);return result
def main():
    assert not (OUT/'preparation.json').exists();OUT.mkdir(exist_ok=True)
    pre=json.loads((HERE/'preflight.json').read_text());bench=json.loads((HERE/'benchmark.json').read_text());assert pre['status']=='PASS_MECHANICS_ONLY' and bench['chosen']==dict(particles=8192,epochs=128)
    for record in [pre,bench]:
        for name,h in record['hashes'].items():assert sha(HERE/name)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';d=json.loads(corpus.read_text());raw=[d['full'][n] for n in d['names']];lengths=[len(row)-1 for row in raw];cuts=[2*len(row)//3-1 for row in raw]
    model=ROOT/'experiments/seeded_rank_language/results/models/en_space.npz';meta=ROOT/'experiments/seeded_rank_language/results/models/en_space.json';m=json.loads(meta.read_text());assert sha(model)==m['npz_sha256']
    spec=importlib.util.spec_from_file_location('n118_normalizer',ROOT/'experiments/homophonic_language/language.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L);body,values=L.normalized('en_space');assert hashlib.sha256(body.encode()).hexdigest()==m['normalized_sha256'];tail=values[8*len(values)//10:];offsets=[(len(tail)-1027)*v//5 for v in [1,4]];assert all(len(tail[o:o+1027])==1027 for o in offsets)
    for i,offset in enumerate(offsets):
        folder=OUT/f'plant{i}';folder.mkdir();text=tail[offset:offset+1027];plain=chunks(text,lengths);freq=np.bincount(text,minlength=27).tolist();sizes=[int(k>0) for k in freq]
        while sum(sizes)<82:
            j=max((j for j in range(27) if 0<sizes[j]<freq[j]),key=lambda j:(freq[j]/(sizes[j]+1),-j));sizes[j]+=1
        rng=random.Random(seed(f'plant{i}|F'));labels=list(range(82));rng.shuffle(labels);mapping=[-1]*82;pools={};at=0
        for char,n in enumerate(sizes):
            if n:pools[char]=labels[at:at+n];at+=n
            for rank in pools.get(char,[]):mapping[rank]=char
        q=list(range(83));random.Random(seed(f'plant{i}|Q')).shuffle(q);carrier=random.Random(seed(f'plant{i}|carrier'));rows=[];ranks=[]
        for word in plain:
            deck=q.copy();row=[];codes=[]
            for c in word:
                rank=carrier.choice(pools[c]);card=deck.pop(rank+1);deck.insert(0,card);row.append(card);codes.append(rank)
            rows.append(row);ranks.append(codes)
        source=dict(plain=plain,raw_rows=rows,raw_full_rows=[[row[0]]+new for row,new in zip(raw,rows)],headers=[r[0] for r in raw],initial_order=q,mapping=mapping,rank_codes=ranks,source_offset=offset,Q_seed=seed(f'plant{i}|Q'),F_seed=seed(f'plant{i}|F'),carrier_seed=seed(f'plant{i}|carrier'),coverage_retries=0,raw_coverage=len(set(sum(rows,[]))),rank_coverage=len(set(sum(ranks,[]))),key_sha256=hashlib.sha256(json.dumps([q,mapping],separators=(',',':')).encode()).hexdigest())
        save(folder/'source.json',source);save(folder/'input.json',dict(raw_prefixes=[r[:c] for r,c in zip(rows,cuts)],model_npz=str(model),model_json=str(meta),model_sha256=sha(model),fit_seed=seed(f'plant{i}|fit')))
    save(OUT/'preparation.json',dict(corpus_sha256=sha(corpus),names=d['names'],lengths=lengths,cuts=cuts,offsets=offsets,source_resource_sha256=sha(ROOT/'experiments/homophonic_language/resources/en.txt'),normalizer_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),model_npz_sha256=sha(model),model_json_sha256=sha(meta),preflight_sha256=sha(HERE/'preflight.json'),benchmark_sha256=sha(HERE/'benchmark.json'),code={name:sha(HERE/name) for name in ['RECOVERY_PROTOCOL.md','population.cu','engine.py','cuda_environment.py','prepare_recovery.py','fit_recovery.py','worker_recovery.py','run_recovery.py']},sources={f'plant{i}':sha(OUT/f'plant{i}/source.json') for i in [0,1]},inputs={f'plant{i}':sha(OUT/f'plant{i}/input.json') for i in [0,1]}))
    print('Prepared2fresh random-Q sources; no language fit yet.')
if __name__=='__main__':main()
