import hashlib,json,math,random,re,struct,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'inputs.json').read_text());f=json.loads((P/'freeze.json').read_text());r=json.loads((P/'summary.json').read_text())
assert r['freeze_sha256']==sha(P/'freeze.json') and f['inputs_sha256']==sha(P/'inputs.json')
for n,h in f['code'].items():assert sha(P/n)==h
for n,h in f['jobs'].items():assert sha(P/'jobs'/n)==h
assert f['runtime_sha256']==sha(Path('C:/Program Files/PowerShell/7/pwsh.exe'))
assert d['corpus_sha256']==sha(ROOT/'data/corpus.json') and d['prepare_sha256']==sha(P/'prepare.py')
assert d['adapted_source_sha256']==sha(ROOT/'experiments/coordinate_pairs/Fit.cs')
resource=ROOT/'experiments/homophonic_language/resources/en.txt';assert d['resource_sha256']==sha(resource)
body=re.search(r'\*\*\* START OF THE PROJECT GUTENBERG EBOOK.*?\*\*\*(.*?)\*\*\* END OF THE PROJECT GUTENBERG EBOOK',resource.read_text(encoding='utf-8'),re.S)[1]
norm=''.join(x for x in unicodedata.normalize('NFC',body).lower() if 'a'<=x<='z')
assert hashlib.sha256(norm.encode()).hexdigest()==d['normalized_sha256']
train=norm[:len(norm)*7//10];cnt=Counter(a+b for a,b in zip(train,train[1:]));pairs=sorted(cnt,key=lambda x:(-cnt[x],x))[:57]
inventory=list('abcdefghijklmnopqrstuvwxyz')+pairs;assert inventory==d['inventory'] and len(set(inventory))==83
def tokenize(text):
    ids=[];cursor=0;lookup={x:i for i,x in enumerate(inventory)}
    while cursor<len(text):
        if cursor+1<len(text) and text[cursor:cursor+2] in lookup:
            ids.append(lookup[text[cursor:cursor+2]]);cursor+=2
        else:ids.append(lookup[text[cursor]]);cursor+=1
    return ids
t=tokenize(train);hold=tokenize(norm[len(norm)*8//10:]);assert len(t)==d['source_train_tokens'] and len(train)==d['source_train_letters']
one=Counter(t);two=Counter();three=Counter();context1=Counter();context2=Counter()
for i in range(len(t)-1):two[t[i],t[i+1]]+=1;context1[t[i]]+=1
for i in range(len(t)-2):three[t[i],t[i+1],t[i+2]]+=1;context2[t[i],t[i+1]]+=1
def weight(a,b,c):
    p1=(one[c]+.1)/(len(t)+8.3)
    p2=(two[b,c]+5*p1)/(context1[b]+5)
    return math.log10((three[a,b,c]+5*p2)/(context2[a,b]+5))
table=struct.unpack('<'+'d'*(83**3),(P/'trigrams.bin').read_bytes())
assert d['table_sha256']==f['table_sha256']==sha(P/'trigrams.bin')
assert max(abs(table[(a*83+b)*83+c]-weight(a,b,c)) for a in range(83) for b in range(83) for c in range(83))<1e-12
c=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036
controlpath=ROOT/'experiments/isomorph_redundancy/controls.json';assert d['control_sha256']==sha(controlpath)
control=json.loads(controlpath.read_text())[0];assert control['seed']==234000 and control['status']=='ADMITTED'
assert d['cases'][0]['full']==c and d['cases'][1]['full']==control['full']
def motifs(rows):
    v=Counter(tuple(a[i:i+4]) for a in rows.values() for i in range(len(a)-3));return {k:n for k,n in v.items() if n>1}
assert motifs(c)==motifs(control['full'])
for n,a in c.items():
    b=control['full'][n];assert Counter(a)==Counter(b) and Counter(zip(a,a[1:]))==Counter(zip(b,b[1:])) and a[:4]==b[:4] and a[-1]==b[-1]
for j in range(2):
    case=d['cases'][2+j];key=list(range(83));random.Random(238001+j).shuffle(key);assert case['true_key']==key
    at=j*1036
    for n,a in c.items():
        truth=hold[at:at+len(a)];assert case['truth'][n]==truth
        assert [key[x] for x in case['full'][n]]==truth;at+=len(a)
def score(rows,key,reserve=False):
    total=0.;count=0
    for a in rows.values():
        cut=2*len(a)//3;s=a[cut:] if reserve else a[:cut]
        for x,y,z in zip(s,s[1:],s[2:]):total+=weight(key[x],key[y],key[z]);count+=1
    return [total,count]
assert len(r['records'])==4
for case,result in zip(d['cases'],r['records']):
    assert case['name']==result['name'] and result['execution']['returncode']==0
    answer=result['answer'];assert answer['Status']=='COMPLETE' and answer['Proposals']==4000000 and len(answer['Restarts'])==8
    job=json.loads((P/'jobs'/(case['name']+'.input.json')).read_text());expected=[]
    for a in case['full'].values():expected.extend(a[:2*len(a)//3]);expected.append(-1)
    assert job['symbols']==expected and job['seed']==case['seed']
    assert job['reference_order']==sorted(range(83),key=lambda x:(-one[x],x))
    for restart in answer['Restarts']:
        key=restart['Key'];assert sorted(key)==list(range(83)) and 0<=restart['Cleanup']<=50
        assert abs(score(case['full'],key)[0]-restart['Score'])<1e-6
    selected=max(range(8),key=lambda i:answer['Restarts'][i]['Score']);key=answer['Restarts'][selected]['Key']
    assert result['selected']==selected and result['key']==key
    for tag,reserve in [('train_score',False),('reserve_score',True)]:
        value=score(case['full'],key,reserve);assert value[1]==result[tag][1] and abs(value[0]-result[tag][0])<1e-6
    assert result['plaintext']=={n:''.join(inventory[key[x]] for x in a) for n,a in case['full'].items()}
    if 'truth' in case:
        correct=sum(key[x]==y for n,a in case['full'].items() for x,y in zip(a[2*len(a)//3:],case['truth'][n][2*len(a)//3:]))
        assert result['reserve_token_accuracy']==[correct,348]
out=dict(status='PASS',summary_sha256=sha(P/'summary.json'),audit_code_sha256=sha(Path(__file__)),
         keys_verified=32,source_tokens=len(t),table_cells_verified=len(table),all_jobs_terminal=True,
         plant_reserved=[x['reserve_token_accuracy'] for x in r['records'] if 'reserve_token_accuracy' in x],
         scope='Saved states/table/source/selection/output verification, not every rejected proposal or global optimality')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
