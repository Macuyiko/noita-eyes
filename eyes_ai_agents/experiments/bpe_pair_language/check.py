"""Independent Counter/marked-merge/scalar audit; imports no producer or optimizer."""
import collections,hashlib,json,math,random,re
from pathlib import Path
import numpy as np
import mechanics_check as proof
H=Path(__file__).resolve().parent;ROOT=H.parent.parent;ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def merge(row,a,b,new):
    starts=[];last=-1
    for i in range(len(row)-1):
        if i>last and row[i]==a and row[i+1]==b:starts.append(i);last=i+1
    start=set(starts);gone={i+1 for i in starts}
    return [new if i in start else v for i,v in enumerate(row) if i not in gone]
def encode(row,rules):
    for a,b,c in rules:row=merge(row,a,b,c)
    return row
def repeated4(rows):
    counts=collections.Counter(tuple(row[i:i+4]) for row in rows.values() for i in range(len(row)-3));return {k:v for k,v in counts.items() if v>1}
def main():
    r=json.loads((H/'result.json').read_bytes());assert r['terminal']
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h
    source=ROOT/'experiments/homophonic_language/resources/en.txt';text=source.read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M).end();b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M).start()
    normalized=re.sub(' +',' ',re.sub('[^A-Z]',' ',text[a:b].upper())).strip();values=list(map(ABC.index,normalized))
    assert r['source']==dict(source_sha256=sha(source),normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest(),characters=len(values))
    model=r['model'];assert model==json.loads((ROOT/'experiments/natural_bpe/grammar.json').read_bytes())
    tokens=values[:7*len(values)//10];words=list(ABC);forbidden=set()
    assert len(model['rules'])==len(model['trace'])==56
    for index,(rule,trace) in enumerate(zip(model['rules'],model['trace'])):
        counts=collections.Counter(zip(tokens,tokens[1:]));pair=min(counts,key=lambda p:(-counts[p],p));a,b=pair;new=27+index
        assert rule==[a,b,new] and trace==dict(pair=[a,b],new=new,count=counts[pair])
        tokens=merge(tokens,a,b,new);words.append(words[a]+words[b]);forbidden.add(pair)
    assert words==model['words'] and len(tokens)==model['training_tokens'] and hashlib.sha256(np.array(tokens,dtype='<i8').tobytes()).hexdigest()==model['training_tokens_sha256']
    assert not any(pair in forbidden for pair in zip(tokens,tokens[1:]))
    c1=collections.Counter(tokens);c2=collections.Counter(zip(tokens,tokens[1:]));c3=collections.Counter(zip(tokens,tokens[1:],tokens[2:]));d2=collections.Counter(tokens[:-1]);d3=collections.Counter(zip(tokens[:-2],tokens[1:-1]))
    p1=[(c1[c]+.5)/(len(tokens)+41.5) for c in range(83)]
    p2=[[(c2[a,b]+20*p1[b])/(d2[a]+20) for b in range(83)] for a in range(83)]
    lp1=np.array([math.log(x) for x in p1]);lp2=np.array([[math.log(x) for x in row] for row in p2]);lp3=np.empty((83,83,83));mask=np.zeros((83,83),np.uint8)
    for a in range(83):
        for b in range(83):
            for c in range(83):lp3[a,b,c]=math.log((c3[a,b,c]+20*p2[b][c])/(d3[a,b]+20))
    for a,b in forbidden:mask[a,b]=1
    # numpy.log vs math.log can differ in low bits. Bind the producer table
    # by reproducing its vectorized logarithm after independent Counter counts.
    probs3=np.empty_like(lp3)
    for a in range(83):
        for b in range(83):probs3[a,b,:]=[(c3[a,b,c]+20*p2[b][c])/(d3[a,b]+20) for c in range(83)]
    vector=np.log(np.array(p1)).astype('<f8').tobytes()+np.log(np.array(p2)).astype('<f8').tobytes()+np.log(probs3).astype('<f8').tobytes()+mask.tobytes()
    assert hashlib.sha256(vector).hexdigest()==model['table_sha256'] and p1==model['unigrams']
    graph,mechanics_summary=proof.audit(r)
    forbidden={(a,b) for a in range(83) for b in range(83) if not graph[a][b]}
    fullmask=np.array([[int(not x) for x in row] for row in graph],np.uint8)
    assert hashlib.sha256(fullmask.tobytes()).hexdigest()==r['full_mask_sha256']
    assert not any(pair in forbidden for pair in zip(tokens,tokens[1:]))
    def score(rows):
        total=0.;bad=0
        for row in rows:
            for i,c in enumerate(row):
                total+=float(lp1[c] if i==0 else lp2[row[i-1],c] if i==1 else lp3[row[i-2],row[i-1],c])
                if i and (row[i-1],c) in forbidden:bad+=1
        return dict(score=total-20*bad,log_likelihood=total,violations=bad,tokens=sum(map(len,rows)))
    def same(a,b):
        assert a.keys()==b.keys()
        for k in a:assert abs(a[k]-b[k])<1e-6,(k,a[k],b[k])
    def canon(rows):return all(encode([ABC.index(c) for v in row for c in words[v]],model['rules'])==row for row in rows)
    dictionary_ok=all(encode([ABC.index(c) for c in word],model['rules'])==[i] for i,word in enumerate(words));assert dictionary_ok
    assert len(r['preflight']['objectives'])==32 and len(r['preflight']['swaps'])==16
    for f in r['preflight']['objectives']:same(score([[f['key'][v] for v in row] for row in f['rows']]),f['score'])
    for swap in r['preflight']['swaps']:
        f=r['preflight']['objectives'][swap['fixture']];key=f['key'][:];a,b=swap['a'],swap['b'];key[a],key[b]=key[b],key[a];s=score([[key[v] for v in row] for row in f['rows']]);assert abs(s['score']-f['score']['score']-swap['delta'])<1e-6 and s['violations']-f['score']['violations']==swap['bad_delta']
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036
    control_data=json.loads((ROOT/'experiments/orientation_words/control.json').read_bytes());control={n:control_data['raw'][n] for n in names};assert repeated4(shape)==repeated4(control)
    for n in names:
        assert collections.Counter(shape[n])==collections.Counter(control[n]) and collections.Counter(zip(shape[n],shape[n][1:]))==collections.Counter(zip(control[n],control[n][1:])) and shape[n][:4]==control[n][:4] and shape[n][-4:]==control[n][-4:]
    triples=lambda rows:collections.Counter(tuple(row[i:i+3]) for row in rows.values() for i in range(1,2*len(row)//3-2));assert triples(shape)!=triples(control)
    held=encode(values[8*len(values)//10:],model['rules']);assert len(r['plants'])==2
    for index,p in enumerate(r['plants']):
        at=18000+4000*index;plain={}
        for n in names:plain[n]=held[at:at+len(shape[n])-1];at+=len(shape[n])-1
        assert p['seed']==382003+index and p['token_offset']==18000+4000*index and p['plaintext']==plain and canon([plain[n] for n in names])
        rng=random.Random(p['seed']);key=rng.sample(range(83),83);inverse={v:i for i,v in enumerate(key)};raw={n:[rng.randrange(83)]+[inverse[c] for c in plain[n]] for n in names}
        assert p['raw']==raw and p['key']==key and digest(key)==p['key_sha256'] and p['prefix_coverage']==len({v for row in raw.values() for v in row[1:2*len(row)//3]})
    maps=0;canon_checks=0;gate=True
    for profile in r['profiles']:
        name=profile['name'];f=profile['fit']
        if name.startswith('plant'):index=int(name[-1]);raw={n:r['plants'][index]['raw'][n] for n in names};seed=383100+10*index
        else:raw=shape if name=='actual' else control;seed=383500 if name=='actual' else 383600
        rows=[row[1:2*len(row)//3] for row in raw.values()];suffix=[row[2*len(row)//3:] for row in raw.values()];assert sum(map(len,rows))==679 and sum(map(len,suffix))==348
        runs=f['frozen']['runs'] if f['status']=='HEURISTIC_CANDIDATE' else f['runs'];candidates=f['frozen']['candidates'] if f['status']=='HEURISTIC_CANDIDATE' else f['candidates'];reconstructed=[]
        counts=collections.Counter(v for row in rows for v in row);raworder=sorted(range(83),key=lambda v:(-counts[v],v));tokorder=sorted(range(83),key=lambda v:(-p1[v],v));frequency=[None]*83
        for a,b in zip(raworder,tokorder):frequency[a]=b
        assert len(runs)==8
        for j,run in enumerate(runs):
            assert run['seed']==seed+j and run['initial']==(frequency if j==0 else random.Random(seed+j).sample(range(83),83))
            assert len(run['checkpoint_keys'])==len(run['checkpoint_scores'])==len(run['checkpoint_bad'])==25 and 0<=run['accepted']<=run['evaluated']<=250000
            retained=[('initial',run['initial'],run['initial_score'],run['initial_bad'])]
            if run['best'] is not None:retained.append(('best',run['best'],run['best_score'],0))
            retained+=[('final',run['final'],run['final_score'],run['final_bad'])]+[(f'checkpoint{k}',key,run['checkpoint_scores'][k],run['checkpoint_bad'][k]) for k,key in enumerate(run['checkpoint_keys'])]
            for kind,key,expected,bad in retained:
                assert sorted(key)==list(range(83));decoded=[[key[v] for v in row] for row in rows];s=score(decoded);assert abs(s['score']-expected)<1e-6 and s['violations']==bad;maps+=1
                ok=canon(decoded);canon_checks+=1;reconstructed.append(dict(run=j,kind=kind,key=key,score=expected,canonical=ok))
            assert run['checkpoint_keys'][-1]==run['final'] and run['checkpoint_scores'][-1]==run['final_score']
            if run['best'] is not None:assert run['best_score']>=max(s for _,_,s,b in retained if b==0)-1e-6
        assert candidates==reconstructed
        valid=[c for c in reconstructed if c['canonical']]
        if f['status']=='UNKNOWN_NO_CANONICAL':assert not valid;gate=False;continue
        assert f['status']=='HEURISTIC_CANDIDATE' and valid
        selected=max(valid,key=lambda c:c['score']);freeze=f['frozen'];assert freeze['key']==selected['key'] and freeze['selected_run']==selected['run'] and freeze['selected_kind']==selected['kind'] and freeze['score']==selected['score'] and freeze['key_sha256']==digest(freeze['key']) and freeze['input_sha256']==digest(raw)
        assert freeze==json.loads((H/(name+'.frozen.json')).read_bytes())
        key=freeze['key'];decoded={n:[key[v] for v in raw[n][1:]] for n in names};assert decoded==f['decoded'] and {n:''.join(words[v] for v in row) for n,row in decoded.items()}==f['texts'] and f['full_canonical']==canon(list(decoded.values()))
        same(score([[key[v] for v in row] for row in rows]),f['train']);same(score([[key[v] for v in row] for row in suffix]),f['reserve'])
        if name.startswith('plant'):
            p=r['plants'][index];correct=sum(a==b for n in names for a,b in zip(decoded[n][2*len(raw[n])//3-1:],p['plaintext'][n][2*len(raw[n])//3-1:]));assert profile['reserved_correct']==correct and profile['passed']==(correct>=314 and f['full_canonical']);gate&=profile['passed'];same(score([p['plaintext'][n][:2*len(raw[n])//3-1] for n in names]),profile['true_train'])
    assert gate==r['gate'] and len(r['profiles'])==(4 if gate else 2)
    out=dict(status='PASS',mechanics=mechanics_summary,mechanics_checker_sha256=sha(H/'mechanics_check.py'),merges=56,tokenizer_symbols=83,retained_maps=maps,canonical_checks=canon_checks,preflight_scores=32,swap_deltas=16,source_raw_cells=2072,gate=gate,result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_bytes(canonical(out)+b'\n');print(json.dumps(out))

if __name__=='__main__':main()
