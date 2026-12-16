import hashlib,json,math,random,re,struct,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'inputs.json').read_text());f=json.loads((P/'freeze.json').read_text());s=json.loads((P/'summary.json').read_text())
assert s['freeze_sha256']==sha(P/'freeze.json') and f['inputs_sha256']==sha(P/'inputs.json')
for n,h in f['code'].items():assert sha(P/n)==h
for n,h in f['jobs'].items():assert sha(P/'jobs'/n)==h
for n,h in d['dependencies'].items():assert sha(ROOT/n)==h
assert d['code_sha256']==sha(P/'prepare.py') and d['corpus_sha256']==sha(ROOT/'data/corpus.json')
assert f['runtime_sha256']==sha(Path('C:/Program Files/PowerShell/7/pwsh.exe'))
resource=P.parent/'homophonic_language/resources/en.txt';assert d['resource_sha256']==sha(resource)
body=re.search(r'\*\*\* START OF THE PROJECT GUTENBERG EBOOK.*?\*\*\*(.*?)\*\*\* END OF THE PROJECT GUTENBERG EBOOK',resource.read_text(encoding='utf-8'),re.S)[1]
norm=''.join(x for x in unicodedata.normalize('NFC',body).lower() if 'a'<=x<='z').replace('j','i')
assert hashlib.sha256(norm.encode()).hexdigest()==d['normalized_sha256'] and d['alphabet']=='abcdefghiklmnopqrstuvwxyz'
alphabet=d['alphabet'];train=norm[:len(norm)*7//10];counts=Counter(train[i:i+4] for i in range(len(train)-3))
denom=len(train)-3+.1*25**4;table=struct.unpack('<'+'d'*(25**4),(P/'quadgrams.bin').read_bytes());assert sha(P/'quadgrams.bin')==d['table_sha256']
def weight(chars):return math.log10((counts[chars]+.1)/denom)
for i in range(25**4):
    n=i;digits=[]
    for _ in range(4):digits.append(n%25);n//=25
    chars=''.join(alphabet[x] for x in reversed(digits));assert abs(table[i]-weight(chars))<1e-12
c=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036
assert d['cases'][0]['full']==c
oldcontrol=P.parent/'omission_actual/inputs.json';assert d['control_input_sha256']==sha(oldcontrol)
control=dict(zip(c,json.loads(oldcontrol.read_text())['control']['rows']));assert d['cases'][1]['full']==control
for name,a in c.items():
    b=control[name];cut=2*len(a)//3
    for x,y in [(a[1:cut],b[1:cut]),(a[cut:],b[cut:])]:assert Counter(x)==Counter(y) and Counter(zip(x,x[1:]))==Counter(zip(y,y[1:]))
for j in range(2):
    case=d['cases'][j+2];rng=random.Random(244001+j);key=list(range(25));rng.shuffle(key);assert key==case['true_key']
    inverse={v:i for i,v in enumerate(key)};text=norm[len(norm)*8//10:][case['source_offset']:case['source_offset']+1027];at=0
    for name,a in c.items():
        truth=[alphabet.index(x) for x in text[at:at+len(a)-1]];at+=len(a)-1;raw=[rng.randrange(83)]
        for letter in truth:raw.append(rng.choice([x for x in range(inverse[letter],83,25) if x!=raw[-1]]))
        assert raw==case['full'][name] and truth==case['truth'][name]
def score(full,key,reserve=False):
    total=0.;windows=0
    for a in full.values():
        cut=2*len(a)//3;raw=a[cut:] if reserve else a[1:cut];plain=''.join(alphabet[key[v%25]] for v in raw)
        total+=sum(weight(plain[i:i+4]) for i in range(len(plain)-3));windows+=len(plain)-3
    return [total,windows]
assert len(s['records'])==4
for case,record in zip(d['cases'],s['records']):
    assert case['name']==record['name'] and record['execution']['returncode']==0
    answer=record['answer'];assert answer['Status']=='COMPLETE' and answer['Proposals']==1600000 and len(answer['Restarts'])==8
    expected=[]
    for a in case['full'].values():expected.extend(v%25 for v in a[1:2*len(a)//3]);expected.append(-1)
    job=json.loads((P/'jobs'/(case['name']+'.input.json')).read_text());assert job['symbols']==expected and job['seed']==case['seed']
    for restart in answer['Restarts']:
        assert sorted(restart['Key'])==list(range(25)) and abs(score(case['full'],restart['Key'])[0]-restart['Score'])<1e-6
    selected=max(range(8),key=lambda i:answer['Restarts'][i]['Score']);key=answer['Restarts'][selected]['Key']
    assert selected==record['selected'] and key==record['key']
    for field,reserve in [('training',False),('reserve',True)]:
        value=score(case['full'],key,reserve);assert value[1]==record[field][1] and abs(value[0]-record[field][0])<1e-6
    assert record['plaintext']=={name:''.join(alphabet[key[x%25]] for x in a[1:]) for name,a in case['full'].items()}
    if 'truth' in case:
        accuracy=sum(key[x%25]==y for n,a in case['full'].items() for x,y in zip(a[2*len(a)//3:],case['truth'][n][2*len(a)//3-1:]))
        assert accuracy==record['reserve_correct']==348
assert sum(len(a)-1 for a in c.values())==1027 and sum(2*len(a)//3-1 for a in c.values())==679
out=dict(status='PASS',summary_sha256=sha(P/'summary.json'),audit_code_sha256=sha(Path(__file__)),saved_keys=32,
         source_quadgram_cells=25**4,positive_reserve=[348,348],actual_body_cells=1027,
         scope='Fixed header-external static payload square; saved states/scalar scores, not global optimality or general quinary model exclusion')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
