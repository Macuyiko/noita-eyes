import importlib.util,random,shutil
import numpy as np
from common import *

def main():
    assert read(HERE/'preflight.json')['status']=='PASS'
    assert read(HERE/'benchmark.json')['chosen_screen_steps_per_restart']==50000
    assert not (OUT/'preparation.json').exists();OUT.mkdir(exist_ok=True);models=OUT/'models';models.mkdir()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=[read(corpus)['full'][n] for n in NAMES];lengths=[len(r)-1 for r in raw];cuts=[2*len(r)//3-1 for r in raw];assert sum(cuts)==679
    old=ROOT/'experiments/seeded_rank_language/results';position=old/'seed_positions.npy';assert sha(position)=='558199e533aff20bad5e2c05b67ca8c339a05fc4b922567ee507e377f7c381dc'
    sourceprep=read(old/'preparation.json');controlsfile=ROOT/'experiments/factoradic_walk/results/report.json';controls=read(controlsfile)['controls']
    cases={'actual':dict(raw_rows=[r[1:] for r in raw],raw_full_rows=raw,headers=[r[0] for r in raw],raw_kind='actual')}
    for c in controls:cases[f"control{c['index']}"]=dict(raw_rows=[r[1:] for r in c['rows']],raw_full_rows=c['rows'],headers=[r[0] for r in c['rows']],raw_kind='global_pinned_renaming',control_index=c['index'])
    spec=importlib.util.spec_from_file_location('n113_normalizer',ROOT/'experiments/homophonic_language/language.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
    normalized={};info={}
    # Source-length preflight for every mode before generating any private key.
    for mode in MODES:
        body,values=L.normalized(mode);tail=values[8*len(values)//10:];assert len(tail)>=1027
        offsets=[(len(tail)-1027)*v//4 for v in (1,3)]
        assert all(len(tail[o:o+1027])==1027 for o in offsets);normalized[mode]=(tail,offsets)
        for ext in ['json','npz']:shutil.copyfile(old/'models'/f'{mode}.{ext}',models/f'{mode}.{ext}')
        meta=read(models/f'{mode}.json');assert sha(models/f'{mode}.npz')==meta['npz_sha256']
        assert hashlib.sha256(body.encode()).hexdigest()==meta['normalized_sha256']
        info[mode]=dict(tail_length=len(tail),offsets=offsets,sanity=sourceprep['modes'][mode]['sanity'])
    for mode in MODES:
        folder=OUT/mode;folder.mkdir();tail,offsets=normalized[mode];meta=read(models/f'{mode}.json')
        generated={}
        for i,offset in enumerate(offsets):
            text=tail[offset:offset+1027];plain=chunks(text,lengths);freq=np.bincount(text,minlength=meta['size']).tolist();groups=[int(v>0) for v in freq]
            while sum(groups)<82:
                possible=[j for j in range(len(freq)) if 0<groups[j]<freq[j]]
                j=max(possible,key=lambda j:(freq[j]/(groups[j]+1),-j));groups[j]+=1
            keyseed=seed(f'{mode}|homophones|plant{i}');rng=random.Random(keyseed);labels=list(range(82));rng.shuffle(labels);mapping=[-1]*82;pools={};at=0
            for char,g in enumerate(groups):
                if not g:continue
                pools[char]=labels[at:at+g];at+=g
                for label in pools[char]:mapping[label]=char
            ds=seed(f'{mode}|deck|plant{i}')%65535+1;orientation=seed(f'{mode}|orientation|plant{i}')%2;initial=deck(ds,orientation)
            carrierseed=seed(f'{mode}|carrier|plant{i}');rng=random.Random(carrierseed);rows=[];rankrows=[]
            for word in plain:
                d=list(initial);row=[];ranks=[]
                for char in word:
                    c=rng.choice(pools[char]);card=d.pop(c+1);d.insert(0,card);row.append(card);ranks.append(c)
                rows.append(row);rankrows.append(ranks)
            assert decode(rows,initial)==rankrows and all(mapping[c]==v for codes,word in zip(rankrows,plain) for c,v in zip(codes,word))
            generated[f'plant{i}']=dict(status='KNOWN_PLANT',plain=plain,raw_rows=rows,headers=[r[0] for r in raw],raw_full_rows=[[r[0]]+v for r,v in zip(raw,rows)],rank_codes=rankrows,mapping=mapping,deck_seed=ds,orientation=orientation,initial_deck=initial,key_sha256=digest(dict(deck_seed=ds,orientation=orientation,mapping=mapping)),homophone_seed=keyseed,carrier_seed=carrierseed,prose_offset=offset,raw_coverage=len(set(v for row in rows for v in row)),rank_coverage=len(set(v for row in rankrows for v in row)),carrier_retries=0,coverage_conditioning=False)
        for name,source in {**generated,**cases}.items():
            case=folder/name;case.mkdir();save(case/'source.json',source)
            save(case/'input.json',dict(raw_prefixes=[r[:c] for r,c in zip(source['raw_rows'],cuts)],positions_npy=str(position),positions_sha256=sha(position),model_npz=str(models/f'{mode}.npz'),model_json=str(models/f'{mode}.json'),mode=mode,seed=seed(f'{mode}|fit|{name}')))
    save(OUT/'preparation.json',dict(experiment='N113',modes=info,lengths=lengths,training_body_cuts=cuts,corpus_sha256=sha(corpus),N98_report_sha256=sha(controlsfile),N111_preparation_sha256=sha(old/'preparation.json'),positions_sha256=sha(position),normalizer_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),resources={lang:sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt') for lang in ['en','fi']},code={f:sha(HERE/f) for f in ['PROTOCOL.md','PERF_PROTOCOL.md','common.py','prepare.py','gpu.py','profile.cu','cuda_environment.py','preflight.py','benchmark.py']}))
    print('N113 prepared8plants+68target/controlinputs; no language fit yet.')
if __name__=='__main__':main()
