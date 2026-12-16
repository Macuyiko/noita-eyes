import collections,functools,hashlib,json,math,platform,struct,sys,unicodedata
from pathlib import Path
import numpy,numba
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
keyhash=lambda k:hashlib.sha256(json.dumps(k,separators=(',',':')).encode()).hexdigest()
d=json.loads((P/'inputs.json').read_text());out=json.loads((P/'result.json').read_text())
assert out['input_sha256']==sha(P/'inputs.json') and out['gate']
assert sha(R/'data/corpus.json')==d['corpus_sha256'] and sha(P/'search.py')==d['code_sha256'] and sha(P/'PLAN.md')==d['plan_sha256']
for name,h in d['dependencies'].items():assert sha(R/name)==h
c=json.loads((R/'data/corpus.json').read_text())['full'];names=list(c);assert sum(map(len,c.values()))==1036
pins={int(k):v for k,v in d['pins'].items()};heads={x[0]for x in c.values()}
assert len(pins)==11 and {k for k,v in pins.items()if v==19}==heads and pins[66]==7 and pins[5]==4
assert sum(v in heads for a in c.values()for v in a)==93
body=[];inside=False
for line in (R/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig').splitlines():
    if line.startswith('*** END OF '):break
    if inside:body.append(line)
    if line.startswith('*** START OF '):inside=True
text=unicodedata.normalize('NFC','\n'.join(body)).lower();text=''.join(ch for ch in text if 'a'<=ch<='z')
values=[ord(ch)-97 for ch in text];train=values[:len(values)*7//10]
counts={n:collections.Counter(tuple(train[i:i+n])for i in range(len(train)-n+1))for n in range(1,5)}
den={n:collections.Counter()for n in range(2,5)}
for n in range(2,5):
    for gram,count in counts[n].items():den[n][gram[:-1]]+=count
p1=[(counts[1][(x,)]+0.5)/(len(train)+13)for x in range(26)]
@functools.lru_cache(None)
def probability(g):
    if len(g)==1:return p1[g[0]]
    return (counts[len(g)][g]+20*probability(g[1:]))/(den[len(g)][g[:-1]]+20)
def measure(data,key,part):
    sequences=[]
    for n,a in data.items():
        k=2*len(a)//3;seq=a[:k]if part=='train'else a[k:]
        sequences.append([key[v]for v in seq])
    markov=sum(math.log(probability(tuple(a[i:i+4])))for a in sequences for i in range(len(a)-3))
    hist=collections.Counter(x for a in sequences for x in a);size=sum(map(len,sequences))
    prior=-sum(count*math.log(count/(size*p1[x]))for x,count in hist.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=size,per_character=(markov+prior)/size)
control=d['control'];changed=0
for n,a in c.items():
    b=control[n];assert len(a)==len(b) and all(x!=y for x,y in zip(b,b[1:]))
    assert all(a[i]==b[i]for i in d['locked'][n])
    k=2*len(a)//3
    assert collections.Counter(a[:k])==collections.Counter(b[:k]) and collections.Counter(a[k:])==collections.Counter(b[k:])
    changed+=sum(x!=y for x,y in zip(a,b))
assert changed==d['changed'] and changed>=40
groups=collections.defaultdict(list)
for n,a in c.items():
    for i in range(len(a)-3):groups[tuple(a[i:i+4])].append((n,i))
for hits in groups.values():
    if len(hits)>1:
        for n,i in hits:assert c[n][i:i+4]==control[n][i:i+4]
for a,x,b,y,length in json.loads((R/'data/relations.json').read_text())['windows']:
    assert c[a][x:x+length]==control[a][x:x+length]and c[b][y:y+length]==control[b][y:y+length]
hashes=[]
for record in out['records']:
    assert record['status']=='HEURISTIC_CANDIDATE' and len(record['restarts'])==8
    if record['name'].startswith('plant'):
        plant=d['plants'][int(record['name'][-1])];data=plant['cipher'];offset=plant['resource_interval'][0]
        assert offset>=4*len(values)//5
        for n,a in data.items():
            expected=values[offset:offset+len(a)];offset+=len(a);expected[:3]=[19,7,4]
            assert expected==plant['plaintext'][n] and [plant['mapping'][v]for v in a]==expected
            assert a[:3]==[c[n][0],66,5]and all(x!=y for x,y in zip(a,a[1:]))
        assert offset==plant['resource_interval'][1]
    else:data=c if record['name']=='actual'else control
    scores=[]
    for restart in record['restarts']:
        key=restart['key'];assert len(key)==83 and all(0<=x<26 for x in key)
        assert all(key[v]==x for v,x in pins.items())and restart['proposals']==250000
        score=measure(data,key,'train');assert abs(score['total']-restart['score']['total'])<1e-7
        scores.append(score['total']);hashes.append(keyhash(key))
    best=max(range(8),key=lambda i:scores[i]);assert best==record['selected_restart']
    key=record['key'];assert key==record['restarts'][best]['key']
    for n,a in data.items():assert record['text'][n]==''.join(chr(97+key[x])for x in a)
    score=measure(data,key,'suffix');assert abs(score['total']-record['suffix_score']['total'])<1e-7
    if record['name'].startswith('plant'):
        correct=sum(key[v]==letter for n,a in data.items()for v,letter in zip(a[2*len(a)//3:],plant['plaintext'][n][2*len(a)//3:]))
        assert correct==record['suffix_correct'] and record['suffix_total']==348 and correct/348>=0.98
report=dict(status='PASS',scope='All32restart-map constraints/scores, four full frozen outputs, two planted suffix accuracies, source/control known-context invariants and hashes; no global optimum or every-proposal proof',changed_control_cells=changed,
    key_hashes=hashes,result_sha256=sha(P/'result.json'),audit_code_sha256=sha(Path(__file__)),
    runtime_observed_after_fit=dict(python=sys.version,numpy=numpy.__version__,numba=numba.__version__,executable_sha256=sha(Path(sys.executable))))
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items()if k not in ['key_hashes','runtime_observed_after_fit']},indent=2))
