import hashlib,importlib.util,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
helper=R/'experiments/multiplicative_reset/check.py';previous=json.loads((helper.parent/'check.json').read_bytes());assert previous['checker_sha256']==sha(helper.read_bytes())
spec=importlib.util.spec_from_file_location('independent_counter_model',helper);language_audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(language_audit)

def positional(word,C):
    pos=[C.index(c) for c in range(len(C))];out=[]
    for rank in word:
        out.append(pos.index(rank));pos=[rank if p==0 else 0 if p==rank else p for p in pos]
    return out

def inverse(cards,n):
    pos=list(range(n));ranks=[]
    for card in cards:
        rank=pos[card];ranks.append(rank);pos=[rank if p==0 else 0 if p==rank else p for p in pos]
    return ranks

def derived(rows,h):return {n:positional(row[h:],list(range(83))) for n,row in rows.items()}

def score_equal(a,b):
    assert set(a)==set(b)
    for k in a:assert abs(a[k]-b[k])<1e-6,(k,a[k],b[k])

def checkfit(answer,raw,h,alphabet,score):
    assert answer['status']=='HEURISTIC_CANDIDATE' and answer['h']==h and len(answer['restarts'])==8
    tokens=derived(raw,h);train=[];suffix=[];traincodes=set()
    for n,row in raw.items():
        cut=2*len(row)//3-h;train.append(tokens[n][:cut]);suffix.append(tokens[n][cut:]);traincodes.update(tokens[n][:cut])
    for restart in answer['restarts']:
        key=restart['key'];assert len(key)==83 and all(0<=v<len(alphabet) for v in key)
        assert abs(score([[key[c] for c in row] for row in train])['total']-restart['score'])<1e-6
    frozen=answer['frozen'];key=frozen['mapping'];file=P/(answer['name']+'.frozen.json')
    assert sha(file.read_bytes())==answer['frozen_sha256'] and json.loads(file.read_bytes())==frozen and key in [r['key'] for r in answer['restarts']]
    independent=score([[key[c] for c in row] for row in train]);score_equal(independent,answer['training_score'])
    assert abs(frozen['training_score']-independent['total'])<1e-6 and independent['total']>=max(r['score'] for r in answer['restarts'])-1e-6
    score_equal(score([[key[c] for c in row] for row in suffix]),answer['suffix_score'])
    zeros=0
    for n,row in raw.items():
        decoded=[key[c] for c in tokens[n]];assert decoded==answer['decoded'][n] and answer['text'][n]==''.join(alphabet[v] for v in decoded)
        for rawindex in range(h+1,len(row)):
            i=rawindex-h;assert (row[rawindex]==0)==(tokens[n][i]==tokens[n][i-1])
            if row[rawindex]==0:assert decoded[i]==decoded[i-1];zeros+=1
    return dict(restart_maps=8,training_characters=sum(map(len,train)),suffix_characters=sum(map(len,suffix)),untrained_ids=sorted(set(range(83))-traincodes),suffix_untrained_cells=sum(c not in traincodes for row in suffix for c in row),zero_repeat_checks=zeros)

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());shape=corpus['full'];assert sum(map(len,shape.values()))==1036 and result['corpus_sha256']==sha(path.read_bytes())
    for path,digest in result['hashes'].items():assert sha((R/path).read_bytes())==digest
    mechanics=0
    for n in range(2,6):
        for C in itertools.permutations(range(n)):
            for length in range(4):
                for word in itertools.product(range(n),repeat=length):
                    num=positional(word,range(n));assert positional(word,C)==[C[v] for v in num] and inverse(num,n)==list(word)
                    assert all((word[i]==0)==(num[i]==num[i-1]) for i in range(1,length));mechanics+=1
    assert mechanics==result['mechanics_cases']==21030 and positional([1,2,1],range(3))==[1,2,0] and inverse([1,2,1],3)==[1,2,2]
    models={lang:language_audit.language(lang,m) for lang,m in result['models'].items()};pi=result['control_permutation'];assert sorted(pi)==list(range(83)) and pi[0]==82
    control={n:[pi[c] for c in row] for n,row in shape.items()};maps=0;gates={(lang,h):True for lang in models for h in (0,1)};accuracies=[];actual=[];fixture_cells=0
    assert len(result['calibration'])==8
    for item in result['calibration']:
        lang=item['language'];h=item['h'];index=item['index'];source=item['source'];alphabet,values,score=models[lang];key=source['key'];C=key['C'];G=key['G'];H=key['H']
        assert sorted(C)==list(range(83)) and len(G)==len(H)==83 and H==[G[c] for c in C] and source['key_sha256']==sha(canonical(key))
        offset=source['offset_in_final20percent'];assert offset==21000+3000*index;at=8*len(values)//10+offset
        for n in corpus['names']:
            row=source['raw'][n];plain=source['plaintext'][n];assert len(row)==len(shape[n]);expected=values[at:at+len(row)-h];at+=len(row)-h
            assert plain==expected
            physical=positional(row[h:],C);num=positional(row[h:],range(83));assert [G[c] for c in physical]==[H[c] for c in num]==plain;fixture_cells+=len(row)
        facts=checkfit(item['fit'],source['raw'],h,alphabet,score);maps+=facts['restart_maps'];correct=0
        for n,row in source['raw'].items():
            cut=2*len(row)//3-h;correct+=sum(a==b for a,b in zip(item['fit']['decoded'][n][cut:],source['plaintext'][n][cut:]))
        acc=dict(correct=correct,total=348,passed=correct>=math.ceil(.9*348));assert acc==item['accuracy'];gates[lang,h]&=acc['passed'];accuracies.append(dict(language=lang,h=h,index=index,**acc))
    expected={(lang,h,label) for (lang,h),passed in gates.items() if passed for label in ('actual','control')}
    assert {(x['language'],x['h'],x['input']) for x in result['actual']}==expected and len(result['actual'])==len(expected)
    for item in result['actual']:
        lang=item['language'];h=item['h'];alphabet,_,score=models[lang];raw=shape if item['input']=='actual' else control;facts=checkfit(item['fit'],raw,h,alphabet,score);maps+=facts['restart_maps']
        actual.append(dict(language=lang,h=h,input=item['input'],suffix_per_character=item['fit']['suffix_score']['per_character'],**facts))
    receipt=dict(status='PASS',mechanics_cases=mechanics,physical_fixture_cells=fixture_cells,checked_restart_maps=maps,accuracies=accuracies,gates={f'{lang}_h{h}':v for (lang,h),v in gates.items()},actual=actual,
      result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),independent_counter_helper_sha256=sha(helper.read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ('accuracies','actual')},indent=2));print(json.dumps(actual,indent=2))

if __name__=='__main__':main()
