import importlib.util,random
from collections import Counter
from common import *
def main():
    assert read(HERE/'preflight.json')['status']=='PASS'
    assert not OUT.exists();OUT.mkdir()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=[read(corpus)['full'][n] for n in NAMES];lengths=list(map(len,raw));cuts=[2*n//3 for n in lengths]
    assert sum(lengths)==1036 and sum(cuts)==688
    n98=ROOT/'experiments/factoradic_walk/results/report.json';controls=read(n98)['controls'];cases={'actual':dict(raw_rows=raw,kind='actual')}
    for c in controls:cases[f"control{c['index']}"]=dict(raw_rows=c['rows'],kind='global_pinned_renaming',index=c['index'])
    spec=importlib.util.spec_from_file_location('normalizer',ROOT/'experiments/homophonic_language/language.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
    modes={}
    # Inspect every fixed source length before creating any worker input.
    sources={}
    for mode in MODES:
        modeldir=ROOT/'experiments/seeded_rank_language/results/models';npz=modeldir/f'{mode}.npz';mp=modeldir/f'{mode}.json';meta=read(mp)
        body,values=L.normalized(mode);assert hashlib.sha256(body.encode()).hexdigest()==meta['normalized_sha256'];assert sha(npz)==meta['npz_sha256']
        tail=values[8*len(values)//10:];assert len(tail)>=1036
        sources[mode]=[(len(tail)-1036)*i//3 for i in (1,2)]
        modes[mode]=dict(model_npz=str(npz),model_json=str(mp),npz_sha256=sha(npz),model_json_sha256=sha(mp),normalized_sha256=meta['normalized_sha256'])
    for mode in MODES:
        folder=OUT/mode;folder.mkdir();_,values=L.normalized(mode);tail=values[8*len(values)//10:];allcases=dict(cases)
        for index,offset in enumerate(sources[mode]):
            plain=chunks(tail[offset:offset+1036],lengths);freq=Counter(x for r in plain for x in r);a=2+seed(f'{mode}|coefficient|{index}')%80
            groups={c:2 for c in freq};assert sum(groups.values())<=83
            while sum(groups.values())<83:
                c=max([c for c in freq if groups[c]<freq[c]],key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
            rng=random.Random(seed(f'{mode}|map|{index}'));labels=list(range(83));rng.shuffle(labels);mapping=[-1]*83;pools={};at=0
            for c in sorted(groups):
                pools[c]=labels[at:at+groups[c]];at+=groups[c]
                for v in pools[c]:mapping[v]=c
            rng=random.Random(seed(f'{mode}|carrier|{index}'));rows=[];codes=[]
            for text in plain:
                r=[];z=[];previous=0
                for c in text:
                    choices=[v for v in pools[c] if not r or v!=(1-a)*previous%83];assert choices
                    v=rng.choice(choices);previous=(v+a*previous)%83;r.append(previous);z.append(v)
                rows.append(r);codes.append(z)
            assert codec(rows,a)==codes and all(mapping[v]==c for rr,pp in zip(codes,plain) for v,c in zip(rr,pp))
            assert all(x!=y for r in rows for x,y in zip(r,r[1:]))
            allcases[f'plant{index}']=dict(kind='synthetic',raw_rows=rows,plain=plain,codes=codes,coefficient=a,mapping=mapping,key_sha256=digest(dict(coefficient=a,mapping=mapping)),source_offset=offset,source_sha256=digest(plain),map_seed=seed(f'{mode}|map|{index}'),carrier_seed=seed(f'{mode}|carrier|{index}'),raw_coverage=len(set(sum(rows,[]))),retries=0)
        for name,source in allcases.items():
            case=folder/name;case.mkdir();save(case/'source.json',source)
            save(case/'input.json',dict(raw_prefixes=[r[:c] for r,c in zip(source['raw_rows'],cuts)],mode=mode,seed=seed(f'{mode}|fit|{name}'),**{k:v for k,v in modes[mode].items() if k in ['model_npz','model_json','npz_sha256','model_json_sha256']}))
    save(OUT/'preparation.json',dict(modes=modes,lengths=lengths,cuts=cuts,source_offsets=sources,corpus_sha256=sha(corpus),controls_sha256=sha(n98),preflight_sha256=sha(HERE/'preflight.json'),normalizer_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),resources={lang:sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt') for lang in ['en','fi']},code={p.name:sha(p) for p in HERE.glob('*.py')},protocol_sha256=sha(HERE/'PROTOCOL.md')))
    print('Prepared8 new plants plus actual/16controls for4modes; no fits.')
if __name__=='__main__':main()
