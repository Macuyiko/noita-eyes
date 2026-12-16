import collections,functools,hashlib,json,math,random,re,string,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
ALPHA=string.ascii_lowercase+'äöüß'+string.digits+' '
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
    r=json.loads((P/'result.json').read_text(encoding='utf-8'));e=json.loads((P/'exploratory.json').read_text(encoding='utf-8'))
    for name,value in r['hashes'].items():assert sha(ROOT/name)==value
    assert e['original_sha256']==sha(P/'result.json') and e['plan_sha256']==sha(P/'EXPLORATORY.md') and e['code_sha256']==sha(P/'explore.py')
    receipt=json.loads((P/'receipt.json').read_text());assert receipt['status']==200 and receipt['sha256']==sha(P/'de.txt') and receipt['bytes']==(P/'de.txt').stat().st_size
    text=(P/'de.txt').read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    body=unicodedata.normalize('NFC',text[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(c if c in ALPHA[:-1] else ' ' for c in body)).strip()
    values=[ALPHA.index(c) for c in body];training=values[:7*len(values)//10];size=len(ALPHA)
    assert len(values)==r['source_length'] and r['model']['alphabet']==ALPHA and r['model']['normalized_sha256']==hashlib.sha256(body.encode()).hexdigest()
    c1=collections.Counter(training);c2=collections.Counter(zip(training,training[1:]));c3=collections.Counter(zip(training,training[1:],training[2:]));c4=collections.Counter(zip(training,training[1:],training[2:],training[3:]))
    s2=collections.Counter(training[:-1]);s3=collections.Counter(zip(training[:-2],training[1:-1]));s4=collections.Counter(zip(training[:-3],training[1:-2],training[2:-1]))
    probs=[(c1[c]+.5)/(len(training)+.5*size) for c in range(size)]
    @functools.lru_cache(None)
    def probability(word):
        if len(word)==1:return probs[word[0]]
        count,den={2:(c2,s2),3:(c3,s3),4:(c4,s4)}[len(word)]
        context=word[0] if len(word)==2 else word[:-1]
        return (count[word]+20*probability(word[1:]))/(den[context]+20)
    # Independent Counter counts rebuild the dense hash in the documented order.
    arrays=[]
    for order,counter in [(1,c1),(2,c2),(3,c3),(4,c4)]:
        arr=np.zeros((size,)*order,dtype=float)
        for word,count in counter.items():arr[word]=count
        arrays.append(arr)
    a1,a2,a3,a4=arrays;p1=(a1+.5)/(len(training)+.5*size)
    p2=(a2+20*p1[None,:])/(a2.sum(-1)[:,None]+20);p3=(a3+20*p2[None,:,:])/(a3.sum(-1)[:,:,None]+20)
    p4=(a4+20*p3[None,:,:,:])/(a4.sum(-1)[:,:,:,None]+20);quad=np.log(p4).ravel()
    assert r['model']['model_sha256']==hashlib.sha256(quad.astype('<f8').tobytes()+p1.astype('<f8').tobytes()).hexdigest()
    def score(segments):
        chars=[v for segment in segments for v in segment];counts=collections.Counter(chars)
        markov=sum(math.log(probability(tuple(segment[i:i+4]))) for segment in segments for i in range(len(segment)-3))
        prior=-sum(count*math.log(count/(len(chars)*probs[v])) for v,count in counts.items())
        return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':len(chars),'windows':sum(max(0,len(s)-3) for s in segments),'per_character':(markov+prior)/len(chars)}
    def same_score(left,right):
        assert left.keys()==right.keys()
        for name,v in left.items():assert abs(v-right[name])<1e-6
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    assert next(c['full'] for c in ci['cases'] if c['name']=='actual')==list(rows.values())
    for name,row in rows.items():
        other=control[name];cut=2*len(row)//3
        for x,y in [(row,other),(row[1:cut],other[1:cut]),(row[cut:],other[cut:])]:
            assert collections.Counter(x)==collections.Counter(y) and collections.Counter(zip(x,x[1:]))==collections.Counter(zip(y,y[1:]))
    allgrams=collections.Counter(tuple(row[t:t+4]) for row in rows.values() for t in range(len(row)-3))
    controlgrams=collections.Counter(tuple(row[t:t+4]) for row in control.values() for t in range(len(row)-3))
    assert {w:n for w,n in allgrams.items() if n>1}=={w:n for w,n in controlgrams.items() if n>1}
    fits=[];reserve=values[8*len(values)//10:]
    for index,plant in enumerate(r['plants']):
        offset=(index+1)*len(reserve)//3;assert offset==plant['offset'];at=offset;plain={}
        for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
        assert plain==plant['plaintext'];counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
        for row in plain.values():
            for x,y in zip(row,row[1:]):
                if x==y:groups[x]=2
        while sum(groups.values())<83:
            v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
        rng=random.Random(334001+index);labels=list(range(83));rng.shuffle(labels);mapping=[0]*83;pools={};at=0
        for v in sorted(groups):
            pools[v]=labels[at:at+groups[v]];at+=groups[v]
            for c in pools[v]:mapping[c]=v
        raw={}
        for name,vs in plain.items():
            out=[]
            for v in vs:out.append(rng.choice([c for c in pools[v] if not out or c!=out[-1]]))
            raw[name]=[rng.randrange(83)]+out
        assert raw==plant['raw'] and mapping==plant['mapping'] and digest(raw)==plant['input_sha256'] and digest(mapping)==plant['key_sha256']
        assert all([mapping[c] for c in raw[name][1:]]==vs for name,vs in plain.items())
        fits.append((f'plant{index}',raw,plant['fit'],334100+10*index))
        correct=sum(sum(x==y for x,y in zip(plant['fit']['decoded'][name][2*len(raw[name])//3-1:],vs[2*len(raw[name])//3-1:])) for name,vs in plain.items())
        assert correct==plant['reserve_correct'] and plant['gate']==(correct>=.9*348)
    assert r['terminal'] and not r['gate'] and r['actual'] is None and r['control'] is None and not all(p['gate'] for p in r['plants'])
    fits += [('actual',rows,e['actual'],334500),('control',control,e['control'],334600)]
    for label,raw,fitted,seed in fits:
        assert fitted['status']=='HEURISTIC_CANDIDATE';freeze=fitted['freeze']
        assert freeze==json.loads((P/f'{label}.freeze.json').read_text()) and freeze['input_sha256']==digest(raw)
        train=[row[1:2*len(row)//3] for row in raw.values()];suffix=[row[2*len(row)//3:] for row in raw.values()]
        assert sum(map(len,train))==679 and sum(map(len,suffix))==348
        records=freeze['restarts'];assert len(records)==8
        for i,record in enumerate(records):
            key=record['mapping'];assert record['seed']==seed+i and len(key)==83 and all(0<=v<41 for v in key)
            actual=score([[key[c] for c in row] for row in train]);assert abs(actual['total']-record['score'])<1e-6
        best=max(records,key=lambda record:record['score']);assert freeze['mapping']==best['mapping'] and abs(freeze['selected_score']-best['score'])<1e-6
        key=freeze['mapping'];assert digest(key)==freeze['key_sha256']
        decoded={name:[key[c] for c in row[1:]] for name,row in raw.items()};assert decoded==fitted['decoded']
        assert fitted['texts']=={name:''.join(ALPHA[v] for v in vs) for name,vs in decoded.items()}
        same_score(score([[key[c] for c in row] for row in train]),fitted['train_score'])
        same_score(score([[key[c] for c in row] for row in suffix]),fitted['suffix_score'])
    audit={'status':'PASS','result_sha256':sha(P/'result.json'),'exploratory_sha256':sha(P/'exploratory.json'),'checker_sha256':sha(Path(__file__)),'fits':4,'restart_maps':32,'scope':'Independent source/carrier/count-model/scalar scores/all retained maps/freezes/texts/control invariants; not annealing trajectory/global optimum/language exclusion.'}
    (P/'check.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
