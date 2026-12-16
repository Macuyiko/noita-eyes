import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import numpy as np
from common import digest
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';MODES=['en_space','en_letters','fi_space','fi_letters']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def seed(label):return int.from_bytes(hashlib.sha256(('N111|'+label).encode()).digest()[:8],'big')
def deck(s,orientation):
    state=s;bag=list(range(83));out=[]
    while bag:state=(16807*state)%2147483647;i=int(float(len(bag))*(float(state)*4.656612875e-10));out.append(bag[i]);bag[i]=bag[-1];bag.pop()
    return out if orientation==0 else out[::-1]
def chunks(values,lengths):
    out=[];at=0
    for n in lengths:out.append(list(map(int,values[at:at+n])));at+=n
    assert at==len(values);return out
def decode(rows,initial):
    out=[]
    for row in rows:
        d=list(initial);codes=[]
        for c in row:p=d.index(c);assert p>0;codes.append(p-1);d.pop(p);d.insert(0,c)
        out.append(codes)
    return out
def main():
    assert not (OUT/'preparation.json').exists();check=read(OUT/'codec_preflight.json');assert check['status']=='PASS_CODEC_ONLY_NOT_RECOVERY' and sha(OUT/'seed_positions.npy')==check['positions_file_sha256'];models=OUT/'models';models.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];raw=[read(corpus)['full'][n] for n in names];lengths=[len(row)-1 for row in raw];cuts=[2*len(row)//3-1 for row in raw];assert sum(lengths)==1027 and sum(cuts)==679
    n98=ROOT/'experiments/factoradic_walk/results/report.json';controls=read(n98)['controls'];cases={'actual':dict(raw_rows=[r[1:] for r in raw],headers=[r[0] for r in raw],raw_kind='actual')}
    for c in controls:cases[f"control{c['index']}"]=dict(raw_rows=[r[1:] for r in c['rows']],headers=[r[0] for r in c['rows']],raw_kind='global_pinned_renaming',control_index=c['index'],raw_sha256=digest(c['rows']))
    spec=importlib.util.spec_from_file_location('n111_normalizer',ROOT/'experiments/homophonic_language/language.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L);old=ROOT/'experiments/factoradic_language/results';mode_info={}
    for mode in MODES:
        for ext in ['json','npz']:shutil.copyfile(old/'models'/f'{mode}.{ext}',models/f'{mode}.{ext}')
        meta=read(models/f'{mode}.json');body,values=L.normalized(mode);assert hashlib.sha256(body.encode()).hexdigest()==meta['normalized_sha256'];folder=OUT/mode;folder.mkdir();mode_info[mode]=dict(sanity=read(old/'preparation.json')['modes'][mode]['sanity'],plants=[])
        for i,offset in enumerate([18000,21000]):
            text=values[8*len(values)//10+offset:8*len(values)//10+offset+1027];assert len(text)==1027;plain=chunks(text,lengths);freq=np.bincount(text,minlength=meta['size']).tolist();groups=[int(v>0) for v in freq]
            while sum(groups)<82:
                possible=[j for j in range(len(freq)) if groups[j] and groups[j]<freq[j]];assert possible;j=max(possible,key=lambda j:(freq[j]/(groups[j]+1),-j));groups[j]+=1
            keyseed=seed(f'{mode}|homophones|plant{i}');rng=random.Random(keyseed);labels=list(range(82));rng.shuffle(labels);mapping=[-1]*82;pools={};at=0
            for char,g in enumerate(groups):
                if not g:continue
                pools[char]=labels[at:at+g];at+=g
                for label in pools[char]:mapping[label]=char
            ds=seed(f'{mode}|deck|plant{i}')%65535+1;orientation=seed(f'{mode}|orientation|plant{i}')%2;initial=deck(ds,orientation);carrierseed=seed(f'{mode}|carrier|plant{i}');rng=random.Random(carrierseed);rows=[];rankrows=[]
            for word in plain:
                d=list(initial);row=[];codes=[]
                for char in word:c=rng.choice(pools[char]);p=c+1;rawcard=d.pop(p);d.insert(0,rawcard);row.append(rawcard);codes.append(c)
                rows.append(row);rankrows.append(codes)
            assert decode(rows,initial)==rankrows and all(mapping[c]==v for a,b in zip(rankrows,plain) for c,v in zip(a,b));source=dict(status='KNOWN_PLANT',plain=plain,raw_rows=rows,headers=[r[0] for r in raw],raw_full_rows=[[h]+r for h,r in zip([r[0] for r in raw],rows)],rank_codes=rankrows,mapping=mapping,deck_seed=ds,orientation=orientation,initial_deck=initial,key_sha256=digest(dict(deck_seed=ds,orientation=orientation,mapping=mapping)),homophone_seed=keyseed,carrier_seed=carrierseed,prose_offset=offset,raw_coverage=len({v for r in rows for v in r}),rank_coverage=len({v for r in rankrows for v in r}),carrier_retries=0,coverage_conditioning=False);case=folder/f'plant{i}';case.mkdir();save(case/'source.json',source);mode_info[mode]['plants'].append('KNOWN_PLANT')
            save(case/'input.json',dict(raw_prefixes=[r[:c] for r,c in zip(rows,cuts)],positions_npy=str(OUT/'seed_positions.npy'),positions_sha256=sha(OUT/'seed_positions.npy'),model_npz=str(models/f'{mode}.npz'),model_json=str(models/f'{mode}.json'),mode=mode,seed=seed(f'{mode}|fit|plant{i}')&0x7fffffff))
        for name,source in cases.items():
            case=folder/name;case.mkdir();save(case/'source.json',source);save(case/'input.json',dict(raw_prefixes=[r[:c] for r,c in zip(source['raw_rows'],cuts)],positions_npy=str(OUT/'seed_positions.npy'),positions_sha256=sha(OUT/'seed_positions.npy'),model_npz=str(models/f'{mode}.npz'),model_json=str(models/f'{mode}.json'),mode=mode,seed=seed(f'{mode}|fit|{name}')&0x7fffffff))
    save(OUT/'preparation.json',dict(experiment='N111',modes=mode_info,lengths=lengths,training_body_cuts=cuts,corpus_sha256=sha(corpus),N98_report_sha256=sha(n98),codec_preflight_sha256=sha(OUT/'codec_preflight.json'),normalizer_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),resources={lang:sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt') for lang in ['en','fi']},hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','codec.py','codec_preflight.py','bootstrap.py','derivation.json','primitives.py','common.py','numerical.py','worker.py','prepare.py']}));print('N111 prepared8fresh plants+actual/controls; no language fit yet.')
if __name__=='__main__':main()
