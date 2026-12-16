from pathlib import Path
from functools import cmp_to_key
import collections,hashlib,itertools,json,math,sys

P=Path(__file__).resolve().parent;R=P.parent.parent;sys.path.insert(0,str(R))
from experiments.case_sensitive_homophony.model import build
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text(encoding='utf-8'));assert r['terminal']
for name,digest in r['hashes'].items():assert sha((R/name).read_bytes())==digest
rows=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
ci=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
control=dict(zip(rows,next(x['full'] for x in ci['cases'] if x['name']=='control')))

def lyndon(w):return all(w<w[i:]+w[:i] for i in range(1,len(w)))
def brute_factors(text,upper=None):
    if not text:return []
    for end in range(1,len(text)+1):
        w=text[:end]
        if (upper is None or w<=upper) and lyndon(w):
            tail=brute_factors(text[end:],w)
            if tail is not None:return [w]+tail
    return None
def forward_factors(factors):
    rotations=[w[i:]+w[:i] for w in factors for i in range(len(w))]
    def compare(a,b):
        for i in range(len(a)*len(b)):
            x,y=a[i%len(a)],b[i%len(b)]
            if x!=y:return -1 if x<y else 1
        return 0
    rotations.sort(key=cmp_to_key(compare));return [w[-1] for w in rotations]
def invert(column):
    ranked=sorted(range(len(column)),key=lambda i:(column[i],i))
    lf=[0]*len(column)
    for rank,old in enumerate(ranked):lf[old]=rank
    psi=[0]*len(column)
    for old,rank in enumerate(lf):psi[rank]=old
    unused=set(range(len(column)));factors=[]
    while unused:
        start=min(unused);at=start;values=[]
        while at in unused:unused.remove(at);values.append(column[at]);at=psi[at]
        assert at==start;w=tuple(values)
        least=min(w[i:]+w[:i] for i in range(len(w)));assert lyndon(least)
        factors.append(least)
    factors.sort(reverse=True);text=[v for w in factors for v in w]
    assert forward_factors(factors)==column
    return text,factors

tiny=0
for n in range(1,7):
    for t in itertools.product(range(3),repeat=n):
        factors=brute_factors(t);assert factors is not None
        assert invert(forward_factors(factors))[0]==list(t)
        restored,factors2=invert(list(t));assert brute_factors(tuple(restored))==factors2
        tiny+=1
assert tiny==r['tiny_bidirectional_cases']==1092

def grams(a,k):return collections.Counter(tuple(a[i:i+k]) for i in range(len(a)-k+1))
def score(a,m):
    s=m['size'];N=len(a);counts=collections.Counter(a)
    markov=math.fsum(n*float(m['quad_scores'][((x*s+y)*s+z)*s+w]) for (x,y,z,w),n in grams(a,4).items())
    prior=-math.fsum(n*math.log(n/(N*float(m['unigrams'][v]))) for v,n in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,windows=max(0,N-3),per_character=(markov+prior)/N)
def audit_fit(f,tokens,m):
    assert f['status']=='HEURISTIC_CANDIDATE' and len(f['restarts'])==8
    key=f['mapping'];assert len(key)==83 and sha(dump(key))==f['key_sha256']
    plain=[key[v] for v in tokens];assert f['decoded']=={'joined':plain}
    assert f['text']=={'joined':''.join(m['alphabet'][v] for v in plain)}
    for field,a in [('train_score',plain[:684]),('suffix_score',plain[684:])]:
        for name,value in score(a,m).items():assert abs(value-f[field][name])<1e-6
    assert max(x['score'] for x in f['restarts'])==f['train_score']['total']

fit_count=0;accuracies=[]
for entry in r['combinations']:
    m=build(entry['language'])
    for name,value in entry['model'].items():assert m[name]==value
    for plant,f in zip(entry['plants'],entry['fits']):
        key=plant['key'];assert sha(dump(key))==plant['key_sha256']
        assert sha(bytes(plant['column']))==plant['input_sha256']
        assert sha(bytes(plant['tokens']))==plant['token_sha256']
        tokens,factors=invert(plant['column']);assert tokens==plant['tokens']
        assert sorted(map(len,factors))==sorted(plant['factor_lengths'])
        assert [key[v] for v in tokens]==plant['plaintext']
        reserve=m['values'][8*len(m['values'])//10:]
        assert reserve[plant['offset']:plant['offset']+1027].tolist()==plant['plaintext']
        audit_fit(f,tokens,m);fit_count+=1
        accuracy=sum(x==y for x,y in zip(f['decoded']['joined'][684:],plant['plaintext'][684:]))/343
        assert accuracy==f['suffix_accuracy'];accuracies.append(accuracy)
    assert entry['admitted']==all(f['suffix_accuracy']>=.9 for f in entry['fits'])
    if not entry['admitted']:
        assert 'actual' not in entry and 'control' not in entry;continue
    for name,data in [('actual',rows),('control',control)]:
        record=entry[name];column=[v for row in data.values() for v in row[1:]]
        assert sha(bytes(column))==record['column_sha256']
        tokens,factors=invert(column);assert tokens==record['tokens'] and len(tokens)==1027
        assert collections.Counter(tokens)==collections.Counter(column)
        assert sha(bytes(tokens))==record['token_sha256']
        assert sorted(map(len,factors))==sorted(record['factor_lengths'])
        if name=='actual':assert factors[0]==(66,) and sorted(map(len,factors))==[1,1026]
        audit_fit(record['fit'],tokens,m);fit_count+=1
receipt=dict(status='PASS',result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),
             fits=fit_count,tiny_bidirectional_cases=tiny,min_plant_accuracy=min(accuracies),max_plant_accuracy=max(accuracies),
             limits='Shared language builder; nonselected restart keys/proposals not independently audited. Every BBWT input has an inverse, not cipher evidence.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
