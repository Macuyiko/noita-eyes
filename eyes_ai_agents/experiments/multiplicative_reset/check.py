"""Forward-enumeration codec and independent Counter language-model audit."""
import collections,functools,hashlib,itertools,json,math,string,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()

def language(lang,expected):
    path=R/f'experiments/homophonic_language/resources/{lang}.txt';raw=path.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True)
    a=next(i for i,line in enumerate(lines) if line.startswith('*** START OF '));b=next(i for i,line in enumerate(lines) if line.startswith('*** END OF '))
    alphabet=string.ascii_lowercase+('äöå' if lang=='fi' else '')+string.digits+' '
    body=unicodedata.normalize('NFC',''.join(lines[a+1:b])).lower();body=' '.join(''.join(c if c in alphabet[:-1] else ' ' for c in body).split())
    values=[alphabet.index(c) for c in body];train=values[:7*len(values)//10];size=len(alphabet)
    counts={k:collections.Counter(tuple(train[i:i+k]) for i in range(len(train)-k+1)) for k in range(1,5)}
    prefixes={}
    for k in range(2,5):
        prefixes[k]=collections.Counter()
        for gram,count in counts[k].items():prefixes[k][gram[:-1]]+=count
    p1=[(counts[1][(c,)]+.5)/(len(train)+.5*size) for c in range(size)]
    @functools.lru_cache(None)
    def prob(gram):
        if len(gram)==1:return p1[gram[0]]
        k=len(gram);return (counts[k][gram]+20*prob(gram[1:]))/(prefixes[k][gram[:-1]]+20)
    # Independently reconstruct every dense4gram probability from Counter rows.
    table=np.log(np.fromiter(((counts[4][g]+20*prob(g[1:]))/(prefixes[4][g[:-1]]+20) for g in itertools.product(range(size),repeat=4)),np.float64,count=size**4))
    assert expected['alphabet']==alphabet and expected['source_sha256']==sha(raw) and expected['normalized_sha256']==sha(body.encode())
    assert expected['model_sha256']==sha(table.astype('<f8').tobytes()+np.array(p1,dtype='<f8').tobytes())
    def score(segments):
        flat=[c for part in segments for c in part];n=len(flat);freq=collections.Counter(flat);markov=0.;windows=0
        for part in segments:
            for i in range(len(part)-3):
                x,y,z,w=part[i:i+4];markov+=float(table[((x*size+y)*size+z)*size+w]);windows+=1
        prior=-sum(count*math.log(count/(n*p1[c])) for c,count in freq.items())
        return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=n,windows=windows,per_character=(markov+prior)/n)
    return alphabet,values,score

def decode(row):
    state=row[0];assert 1<=state<=82;codes=[None];bad=[]
    for raw,c in enumerate(row[1:],1):
        if c==0:codes.append(None);state=1
        else:
            matches=[r for r in range(2,83) if state*r%83==c]
            if len(matches)!=1:bad.append(raw);codes.append(-1)
            else:codes.append(matches[0]-2)
            state=c
    return codes,bad

def split_codes(rows,codes,part):
    segments=[]
    for n,row in rows.items():
        cut=2*len(row)//3;positions=range(1,cut) if part=='train' else range(cut,len(row));current=[]
        for raw in positions:
            code=codes[n][raw]
            if code is None:
                if current:segments.append(current);current=[]
            else:current.append(code)
        if current:segments.append(current)
    return segments

def compare(a,b):
    assert set(a)==set(b)
    for k in a:
        if isinstance(a[k],(int,float)):assert abs(a[k]-b[k])<1e-6,(k,a[k],b[k])
        else:assert a[k]==b[k]

def checkfit(answer,rows,alphabet,score):
    derived={};bad={}
    for n,row in rows.items():
        codes,wrong=decode(row);derived[n]=codes
        if wrong:bad[n]=wrong
    if bad:assert answer['status']=='UNENCODABLE' and answer['bad_raw_positions']==bad;return 0
    assert answer['status']=='HEURISTIC_CANDIDATE' and len(answer['restarts'])==8
    train=split_codes(rows,derived,'train');suffix=split_codes(rows,derived,'suffix')
    for restart in answer['restarts']:
        key=restart['key'];assert len(key)==83 and all(0<=v<len(alphabet) for v in key)
        recomputed=score([[key[c] for c in part] for part in train])
        assert abs(recomputed['total']-restart['score'])<1e-6
    frozen=answer['frozen'];key=frozen['mapping'];file=P/(answer['name']+'.frozen.json')
    assert sha(file.read_bytes())==answer['frozen_sha256'] and json.loads(file.read_bytes())==frozen
    assert key in [r['key'] for r in answer['restarts']]
    assert frozen['selected_restart']==max(range(8),key=lambda i:answer['restarts'][i]['score'])
    independent=score([[key[c] for c in part] for part in train]);compare(independent,answer['training_score'])
    assert abs(frozen['training_score']-independent['total'])<1e-6
    assert independent['total']>=max(r['score'] for r in answer['restarts'])-1e-6
    compare(score([[key[c] for c in part] for part in suffix]),answer['suffix_score'])
    assert answer['train_characters']==sum(map(len,train)) and answer['suffix_characters']==sum(map(len,suffix))
    for n,codes in derived.items():
        decoded=[None if c is None else key[c] for c in codes]
        assert answer['decoded'][n]==decoded
        assert answer['text'][n]==''.join('\n' if v is None else alphabet[v] for v in decoded[1:])
    return 8

def main():
    result=json.loads((P/'result.json').read_bytes());path=R/'data/corpus.json';corpus=json.loads(path.read_bytes());rows=corpus['full'];assert sha(path.read_bytes())==result['corpus_sha256'] and sum(map(len,rows.values()))==1036
    for p,digest in result['code_hashes'].items():assert sha((P/p).read_bytes())==digest
    for p,digest in result['helper_hashes'].items():assert sha((R/p).read_bytes())==digest
    assert result['preflight_roundtrips']==6642
    pi=result['control_permutation'];assert sorted(pi)==list(range(83)) and pi[:2]==[0,1]
    control={n:[pi[c] for c in row] for n,row in rows.items()}
    models={lang:language(lang,m) for lang,m in result['models'].items()}
    checked_maps=0;accuracies=[];gates={lang:True for lang in models};fixture_cells=0
    assert len(result['calibration'])==4
    for item in result['calibration']:
        lang=item['language'];alphabet,values,score=models[lang];source=item['source'];key=source['key'];raws=source['rows'];plain=source['plaintext']
        assert len(key)==81 and source['key_sha256']==sha(canonical(key));assert {n:len(r) for n,r in raws.items()}=={n:len(r) for n,r in rows.items()}
        offset=source['source_offset_in_final20percent'];at=8*len(values)//10+offset;space=alphabet.index(' ')
        assert offset==10000+3000*item['index']
        assert set(source['marker_raw_positions'])=={n for n,row in rows.items() if 0 in row}
        for n in corpus['names']:
            row=raws[n]
            original=values[at:at+len(row)-1];at+=len(row)-1;expected=original[:]
            if n in source['marker_raw_positions']:
                marker=source['marker_raw_positions'][n];assert original[marker-1]==space;expected[marker-1]=None
                assert [i for i,c in enumerate(row) if c==0]==[marker]
            else:assert 0 not in row
            assert plain[n]==expected
            codes,bad=decode(row);assert not bad
            assert [None if c is None else key[c] for c in codes[1:]]==expected;fixture_cells+=len(row)
            assert all(a!=b for a,b in zip(row,row[1:]))
        checked_maps+=checkfit(item['fit'],raws,alphabet,score)
        total=correct=0
        for n,row in raws.items():
            for raw in range(2*len(row)//3,len(row)):
                expected=plain[n][raw-1]
                if expected is not None:total+=1;correct+=item['fit']['decoded'][n][raw]==expected
        accuracy=dict(total=total,correct=correct,passed=correct>=math.ceil(.9*total));assert item['accuracy']==accuracy
        accuracies.append(dict(language=lang,index=item['index'],**accuracy));gates[lang]&=accuracy['passed']
    expected={(lang,label) for lang,passed in gates.items() if passed for label in ('actual','control')}
    assert {(x['language'],x['input']) for x in result['actual']}==expected
    actual=[]
    for item in result['actual']:
        lang=item['language'];alphabet,_,score=models[lang];data=rows if item['input']=='actual' else control
        checked_maps+=checkfit(item['fit'],data,alphabet,score)
        actual.append(dict(language=lang,input=item['input'],status=item['fit']['status'],suffix_per_character=item['fit']['suffix_score']['per_character'],train_characters=item['fit']['train_characters'],suffix_characters=item['fit']['suffix_characters']))
    receipt=dict(status='PASS',checked_restart_maps=checked_maps,physical_fixture_cells=fixture_cells,accuracies=accuracies,gates=gates,actual=actual,result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
