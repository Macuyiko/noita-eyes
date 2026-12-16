import hashlib
import importlib.util
import json
from pathlib import Path
import random
import numpy as np
import numerical as N

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
L=module('n99_frozen_language',ROOT/'experiments/homophonic_language/language.py')
K=module('n99_frozen_group',ROOT/'experiments/factoradic_walk/kernel.py')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return N.digest(x)
def seed(s):return int.from_bytes(hashlib.sha256(('N99|'+s).encode()).digest()[:8],'big')
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def chunks(values,lengths):
    result=[];at=0
    for n in lengths:result.append(list(map(int,values[at:at+n])));at+=n
    assert at==len(values);return result

def plant(model,lengths,headers,i):
    size=model['size'];reserved=model['values'][8*len(model['values'])//10:];values=reserved[i*3000:i*3000+sum(lengths)];assert len(values)==sum(lengths)
    plain=chunks(values,lengths);freq=np.bincount(values,minlength=size).tolist();groups=[int(n>0) for n in freq]
    while sum(groups)<60:
        possible=[j for j in range(size) if groups[j] and groups[j]<freq[j]]
        if not possible:return dict(status='UNKNOWN_CARRIER',reason='NO_ALLOCATION')
        j=max(possible,key=lambda j:(freq[j]/(groups[j]+1),-j));groups[j]+=1
    rng=random.Random(seed(f"{model['mode']}|plant|{i}"));labels=list(range(60));rng.shuffle(labels);mapping=[-1]*60;pools={};at=0
    for letter,g in enumerate(groups):
        if not g:continue
        pools[letter]=labels[at:at+g];at+=g
        for c in pools[letter]:mapping[c]=letter
    assert at==60
    for attempt in range(1,101):
        classes=[];rows=[];ops=[]
        for text,h in zip(plain,headers):
            row=[h];codes=[];opword=[]
            for letter in text:
                c=rng.choice(pools[letter]);op=rng.choice([v for v in K.COSETS[c] if v!=0]);row.append(K.MUL[row[-1]][op]);codes.append(c);opword.append(op)
            classes.append(codes);rows.append(row);ops.append(opword)
        if len({c for row in classes for c in row})==60:
            assert all(mapping[c]==letter for a,b in zip(classes,plain) for c,letter in zip(a,b))
            assert [[K.CLASS[K.MUL[K.INV[a]][b]] for a,b in zip(row,row[1:])] for row in rows]==classes
            return dict(status='KNOWN_PLANT',plain=plain,classes=classes,raw_rows=rows,operators=ops,mapping=mapping,key_sha256=digest(mapping),
                carrier_attempt=attempt,generation_seed=seed(f"{model['mode']}|plant|{i}"),potential_state_count=120)
    return dict(status='UNKNOWN_CARRIER',reason='100CARRIER_ATTEMPTS')

def main():
    OUT.mkdir();models=OUT/'models';models.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];raw=[full[n] for n in names];assert sum(map(len,raw))==1036
    lengths=[len(row)-1 for row in raw];cuts=[2*len(row)//3-1 for row in raw];assert sum(lengths)==1027 and sum(cuts)==679
    n98=ROOT/'experiments/factoradic_walk/results/report.json';source=read(n98);receipt_path=ROOT/'experiments/homophonic_language/resources/receipt.json';receipt=read(receipt_path)
    for lang,r in receipt['resources'].items():assert sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt')==r['sha256']
    cases={'actual':dict(classes=source['actual']['H2_right_coset_streams'],raw_kind='actual',raw_sha256=sha(corpus))}
    for c in source['controls']:cases[f"control{c['index']}"]=dict(classes=c['result']['H2_right_coset_streams'],raw_kind='global_pinned_renaming',raw_sha256=digest(c['rows']),control_index=c['index'])
    preparation={}
    for mode in L.MODES:
        model=L.build_model(mode);assert model['normalized_sha256']==receipt['modes'][mode]['normalized_sha256'];npz=models/(mode+'.npz');np.savez_compressed(npz,quad_scores=model['quad_scores'],unigrams=model['unigrams'])
        meta=dict(mode=mode,alphabet=model['alphabet'],size=model['size'],normalized_sha256=model['normalized_sha256'],model_sha256=model['model_sha256'],previous_model_sha256=receipt['modes'][mode]['model_sha256'],npz_sha256=sha(npz),train_chars=model['train_chars'])
        save(models/(mode+'.json'),meta)
        sanity=chunks(model['values'][7*len(model['values'])//10:7*len(model['values'])//10+sum(lengths)],lengths);sanity_parts=[[r[:c] for r,c in zip(sanity,cuts)],[r[c:] for r,c in zip(sanity,cuts)]]
        sanity_records=[]
        for part in sanity_parts:
            score=N.score(part,model['quad_scores'],model['unigrams']);constant=max(N.score([[a]*len(row) for row in part],model['quad_scores'],model['unigrams'])['total'] for a in range(model['size']))
            rng=np.random.default_rng(seed(f'{mode}|sanity'));iid=[rng.choice(model['size'],size=len(row),p=model['unigrams']).tolist() for row in part];independent=N.score(iid,model['quad_scores'],model['unigrams'])
            sanity_records.append(dict(prose=score,best_constant=constant,iid=independent,pass_gate=score['total']>max(constant,independent['total'])))
        folder=OUT/mode;folder.mkdir();info=dict(model_meta_sha256=sha(models/(mode+'.json')),sanity=sanity_records,plants=[])
        for i in range(2):
            s=plant(model,lengths,[row[0] for row in raw],i);info['plants'].append(s['status']);case=folder/f'plant{i}';case.mkdir();save(case/'source.json',s)
            if s['status']=='KNOWN_PLANT':
                save(case/'input.json',dict(prefixes=[row[:c] for row,c in zip(s['classes'],cuts)],model_npz=str(npz),model_json=str(models/(mode+'.json')),mode=mode,seed=seed(f'{mode}|fit|plant{i}')&0x7fffffff))
        for name,case in cases.items():
            casefolder=folder/name;casefolder.mkdir();save(casefolder/'source.json',case)
            save(casefolder/'input.json',dict(prefixes=[row[:c] for row,c in zip(case['classes'],cuts)],model_npz=str(npz),model_json=str(models/(mode+'.json')),mode=mode,seed=seed(f'{mode}|fit|{name}')&0x7fffffff))
        preparation[mode]=info
    report=dict(experiment='N99',modes=preparation,lengths=lengths,training_body_cuts=cuts,full_boundaries=[c+1 for c in cuts],corpus_sha256=sha(corpus),N98_report_sha256=sha(n98),resource_receipt_sha256=sha(receipt_path),
        language_builder_sha256=sha(ROOT/'experiments/homophonic_language/language.py'),group_kernel_sha256=sha(ROOT/'experiments/factoradic_walk/kernel.py'),
        hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','extract.py','extraction.json','primitives.py','numerical.py','worker.py','prepare.py']})
    save(OUT/'preparation.json',report);print('N99prepared',[(m,[v['pass_gate'] for v in i['sanity']],i['plants']) for m,i in preparation.items()],flush=True)
if __name__=='__main__':main()
