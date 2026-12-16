import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import numpy as np
from common import digest
import structure as S
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';OLD=ROOT/'experiments/factoradic_language/results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def seed(label):return int.from_bytes(hashlib.sha256(('N102|'+label).encode()).digest()[:8],'big')
def chunks(values,lengths):
    out=[];at=0
    for n in lengths:out.append(list(map(int,values[at:at+n])));at+=n
    assert at==len(values);return out
def classes(rows):return [[S.CLASS[S.MUL[S.INV[a]][b]] for a,b in zip(row,row[1:])] for row in rows]
def main():
    OUT.mkdir();models=OUT/'models';models.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];data=read(corpus)['full'];raw=[data[n] for n in names];assert sum(map(len,raw))==1036
    lengths=[len(row)-1 for row in raw];cuts=[2*len(row)//3-1 for row in raw];assert sum(cuts)==679
    original=read(OLD/'preparation.json');n98=ROOT/'experiments/factoradic_walk/results/report.json';controlsource=read(n98);cases={'actual':dict(classes=classes(raw),raw_kind='actual',raw_sha256=sha(corpus))}
    assert cases['actual']['classes']==controlsource['actual']['H2_right_coset_streams']
    for c in controlsource['controls']:
        cl=classes(c['rows']);assert cl==c['result']['H2_right_coset_streams'];cases[f"control{c['index']}"]=dict(classes=cl,raw_kind='global_pinned_renaming',raw_sha256=digest(c['rows']),control_index=c['index'])
    spec=importlib.util.spec_from_file_location('n102_normalizer',ROOT/'experiments/homophonic_language/language.py');L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
    modes={}
    for mode in L.MODES:
        for ext in ['json','npz']:shutil.copyfile(OLD/'models'/f'{mode}.{ext}',models/f'{mode}.{ext}')
        meta=read(models/f'{mode}.json');values=np.load(models/f'{mode}.npz',allow_pickle=False);p=values['unigrams'];size=len(p);body,normal=L.normalized(mode);assert hashlib.sha256(body.encode()).hexdigest()==meta['normalized_sha256'];folder=OUT/mode;folder.mkdir()
        modes[mode]=dict(sanity=original['modes'][mode]['sanity'],plants=[])
        for i,offset in enumerate([6000,9000]):
            text=normal[8*len(normal)//10+offset:8*len(normal)//10+offset+1027];assert len(text)==1027;plain=chunks(text,lengths);keyseed=seed(f'{mode}|key|plant{i}');key=S.initial(size,p,keyseed).tolist();carrierseed=seed(f'{mode}|carrier|plant{i}');rng=random.Random(carrierseed);rows=[];codes=[];operators=[]
            for h,word in zip([r[0] for r in raw],plain):
                row=[h];opword=[];cl=[]
                for color in word:
                    choices=[x for c,v in enumerate(key) if v==color for x in S.COS[c] if x and S.MUL[row[-1]][x]<83];assert choices;x=rng.choice(choices);row.append(S.MUL[row[-1]][x]);opword.append(x);cl.append(S.CLASS[x])
                rows.append(row);codes.append(cl);operators.append(opword)
            assert classes(rows)==codes and all(key[c]==v for a,b in zip(codes,plain) for c,v in zip(a,b))
            source=dict(status='KNOWN_PLANT',plain=plain,classes=codes,raw_rows=rows,operators=operators,mapping=key,key_sha256=digest(key),key_seed=keyseed,carrier_seed=carrierseed,prose_offset=offset,potential_state_count=83,observed_states=len({v for r in rows for v in r}),observed_classes=len({v for r in codes for v in r}),coverage_conditioning=False)
            case=folder/f'plant{i}';case.mkdir();save(case/'source.json',source);save(case/'input.json',dict(prefixes=[r[:c] for r,c in zip(codes,cuts)],model_npz=str(models/f'{mode}.npz'),model_json=str(models/f'{mode}.json'),mode=mode,seed=seed(f'{mode}|fit|plant{i}')&0x7fffffff));modes[mode]['plants'].append('KNOWN_PLANT')
        for name,source in cases.items():
            case=folder/name;case.mkdir();save(case/'source.json',source);save(case/'input.json',dict(prefixes=[r[:c] for r,c in zip(source['classes'],cuts)],model_npz=str(models/f'{mode}.npz'),model_json=str(models/f'{mode}.json'),mode=mode,seed=seed(f'{mode}|fit|{name}')&0x7fffffff))
    hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','bootstrap.py','derivation.json','common.py','core.py','structure.py','numerical.py','worker.py','prepare.py']}
    save(OUT/'preparation.json',dict(experiment='N102',modes=modes,lengths=lengths,training_body_cuts=cuts,full_boundaries=[c+1 for c in cuts],corpus_sha256=sha(corpus),N98_report_sha256=sha(n98),N99_preparation_sha256=sha(OLD/'preparation.json'),normalizer_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),matching_sha256=sha(ROOT/'experiments/factoradic_matching/matching.py'),resource_sha256={lang:sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt') for lang in ['en','fi']},hashes=hashes))
    print('N102 prepared fresh total83-state plants; no coverage conditioning.')
if __name__=='__main__':main()
