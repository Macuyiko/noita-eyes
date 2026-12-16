"""Independent alternating-sum decoder, forward plants, Counter language audit."""
import collections,hashlib,importlib.util,itertools,json,math,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
helper=R/'experiments/multiplicative_reset/check.py';previous=json.loads((helper.parent/'check.json').read_bytes());assert previous['checker_sha256']==sha(helper.read_bytes())
spec=importlib.util.spec_from_file_location('independent_counter_model',helper);audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

def codes(raw,h,n=83):
    prior=raw[0] if h else 0;body=raw[h:]
    return [(sum((1 if (i-j)%2==0 else -1)*body[j] for j in range(i+1))+(1 if (i+1)%2==0 else -1)*prior)%n for i in range(len(body))]

def fitcheck(answer,raw,h,alphabet,score,seed):
    assert answer['status']=='HEURISTIC_CANDIDATE' and answer['h']==h and len(answer['restarts'])==8
    tokens={n:codes(row,h) for n,row in raw.items()};train=[];suffix=[];seen=set()
    for n,row in raw.items():
        cut=2*len(row)//3-h;train.append(tokens[n][:cut]);suffix.append(tokens[n][cut:]);seen.update(tokens[n][:cut])
    for index,restart in enumerate(answer['restarts']):
        assert restart['seed']==seed+index
        key=restart['key'];assert len(key)==83 and all(0<=v<len(alphabet) for v in key)
        assert abs(score([[key[c] for c in row] for row in train])['total']-restart['score'])<1e-6
    frozen=answer['frozen'];key=frozen['mapping'];file=P/(answer['name']+'.frozen.json')
    assert sha(file.read_bytes())==answer['frozen_sha256'] and json.loads(file.read_bytes())==frozen and key in [r['key'] for r in answer['restarts']]
    for label,parts in [('training',train),('suffix',suffix)]:
        independent=score([[key[c] for c in row] for row in parts]);stored=answer[label+'_score'];assert set(independent)==set(stored)
        for k in independent:assert abs(independent[k]-stored[k])<1e-6
    assert abs(frozen['training_score']-answer['training_score']['total'])<1e-6 and answer['training_score']['total']>=max(r['score'] for r in answer['restarts'])-1e-6
    for n in raw:
        decoded=[key[c] for c in tokens[n]];assert decoded==answer['decoded'][n] and answer['text'][n]==''.join(alphabet[v] for v in decoded)
    return dict(restart_maps=8,training_characters=sum(map(len,train)),suffix_characters=sum(map(len,suffix)),untrained_ids=sorted(set(range(83))-seen),suffix_untrained_cells=sum(c not in seen for row in suffix for c in row))

def fixture(item,shape,names,values):
    h=item['h'];index=item['index'];source=item['source'];key=source['key'];assert len(key)==83 and sha(canonical(key))==source['key_sha256']
    assert source['offset_in_final20percent']==21000+3000*index
    at=8*len(values)//10+21000+3000*index;plain={}
    for name in names:
        size=len(shape[name])-h;plain[name]=values[at:at+size];at+=size;assert plain[name]==source['plaintext'][name] and len(plain[name])==size
    freq=collections.Counter(c for row in plain.values() for c in row);allocation={c:2 for c in freq}
    while sum(allocation.values())<83:
        char=max(allocation,key=lambda c:(freq[c]/(allocation[c]+1),-c));allocation[char]+=1
    rng=random.Random(source['seed']);labels=rng.sample(range(83),83);expected=[None]*83;at=0
    for char in sorted(allocation):
        for code in labels[at:at+allocation[char]]:expected[code]=char
        at+=allocation[char]
    assert expected==key
    pools={char:[z for z in labels if key[z]==char] for char in allocation}
    cells=0
    for name in names:
        primer=rng.randrange(83) if h else None;latent_prior=0 if primer is None else primer;raw=[] if primer is None else [primer];latent=[]
        for char in plain[name]:
            options=[z for z in pools[char] if not raw or (z+latent_prior)%83!=raw[-1]];assert len(options)>=1
            z=rng.choice(options);raw.append((z+latent_prior)%83);latent.append(z);latent_prior=z
        assert raw==source['raw'][name] and len(raw)==len(shape[name]) and all(a!=b for a,b in zip(raw,raw[1:]))
        assert codes(raw,h)==latent and [key[z] for z in latent]==plain[name]
        for i in range(2,len(latent)):
            assert (raw[h+i]==raw[h+i-1])==(latent[i]==latent[i-2])
        cells+=len(raw)
    return cells

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names}
    assert sum(map(len,shape.values()))==1036 and sha(path.read_bytes())==result['corpus_sha256']
    for path,digest in result['hashes'].items():assert sha((R/path).read_bytes())==digest
    mechanics=0
    for n in (2,3,5,7):
        for length in range(5):
            for word in itertools.product(range(n),repeat=length):
                for primer in [None,*range(n)]:
                    seq=[0 if primer is None else primer,*word];raw=[(a+b)%n for a,b in zip(seq,seq[1:])];h=int(primer is not None)
                    if h:raw.insert(0,primer)
                    assert codes(raw,h,n)==list(word);mechanics+=1
    assert mechanics==result['mechanics_cases'] and codes([1,2,1],0)==[1,1,0]
    tail=list(range(1,83));random.Random(364201).shuffle(tail);pi=[0,*tail]
    assert result['control_permutation']==pi and sorted(pi)==list(range(83)) and not any(all(pi[x]==a*x%83 for x in range(83)) for a in range(1,83))
    control={n:[pi[c] for c in row] for n,row in shape.items()};control_facts=[]
    for h in (0,1):
        pairs=collections.defaultdict(set)
        for n,row in shape.items():
            x=codes(row,h);y=codes(control[n],h)
            for a,b in zip(x,y):pairs[a].add(b)
            for scale in (1,2,41,82):assert codes([scale*c%83 for c in row],h)==[scale*z%83 for z in x]
        assert any(len(v)>1 for v in pairs.values());control_facts.append(dict(h=h,nonfunctional_source_ids=sum(len(v)>1 for v in pairs.values())))
    models={lang:audit.language(lang,m) for lang,m in result['models'].items()};gates={(lang,h):True for lang in models for h in (0,1)};maps=0;cells=0;accuracies=[];actual=[]
    assert len(result['calibration'])==8 and {(x['language'],x['h'],x['index']) for x in result['calibration']}=={(l,h,i) for l in models for h in (0,1) for i in (0,1)}
    for item in result['calibration']:
        lang=item['language'];mi=('en','fi').index(lang);h=item['h'];index=item['index'];source=item['source'];alphabet,values,score=models[lang]
        assert source['seed']==364001+mi*10000+h*100+index;cells+=fixture(item,shape,names,values)
        facts=fitcheck(item['fit'],source['raw'],h,alphabet,score,364100+mi*10000+h*100+index*10);maps+=facts['restart_maps'];correct=0
        for name,row in source['raw'].items():
            cut=2*len(row)//3-h;correct+=sum(a==b for a,b in zip(item['fit']['decoded'][name][cut:],source['plaintext'][name][cut:]))
        acc=dict(correct=correct,total=348,passed=correct>=math.ceil(.9*348));assert acc==item['accuracy'];gates[lang,h]&=acc['passed'];accuracies.append(dict(language=lang,h=h,index=index,**acc))
    expected={(lang,h,label) for (lang,h),passed in gates.items() if passed for label in ('actual','control')}
    assert {(x['language'],x['h'],x['input']) for x in result['actual']}==expected and len(result['actual'])==len(expected)
    for item in result['actual']:
        lang=item['language'];mi=('en','fi').index(lang);h=item['h'];label=item['input'];alphabet,_,score=models[lang]
        facts=fitcheck(item['fit'],shape if label=='actual' else control,h,alphabet,score,364500+mi*10000+h*100+(label=='control')*10);maps+=facts['restart_maps']
        actual.append(dict(language=lang,h=h,input=label,suffix_per_character=item['fit']['suffix_score']['per_character'],**facts))
    receipt=dict(status='PASS',mechanics_cases=mechanics,fixture_raw_cells=cells,checked_restart_maps=maps,accuracies=accuracies,gates={f'{l}_h{h}':v for (l,h),v in gates.items()},control_checks=control_facts,actual=actual,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),independent_counter_helper_sha256=sha(helper.read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
