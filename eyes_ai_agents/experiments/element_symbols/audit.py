import collections,hashlib,html,json,math,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'inputs.json').read_text());f=json.loads((P/'freeze.json').read_text());s=json.loads((P/'summary.json').read_text())
assert s['stage_gate'] and s['freeze_sha256']==sha(P/'freeze.json')
for name,h in f['code'].items():assert sha(P/name)==h
for name,h in f['inputs'].items():assert sha(P/'jobs'/name)==h
assert f['data_sha256']==sha(P/'inputs.json') and f['runtime_sha256']==sha(Path('C:/Program Files/PowerShell/7/pwsh.exe'))
assert d['table_sha256']==sha(P/'table.json') and d['primary_page_sha256']==sha(P/'ciaaw.html') and d['model_sha256']==sha(P/'quadgrams.bin')
# Independent regex/table-cell extraction, rather than the acquisition HTMLParser.
table={}
for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',(P/'ciaaw.html').read_text(encoding='utf8'),re.S|re.I):
    cells=[html.unescape(re.sub('<[^>]*>','',x)).strip()for x in re.findall(r'<t[dh]\b[^>]*>(.*?)</t[dh]>',row,re.S|re.I)]
    if len(cells)>2 and cells[0].isdigit()and re.fullmatch('[A-Z][a-z]?',cells[1]):table[int(cells[0])]=cells[1]
stored=json.loads((P/'table.json').read_text());assert table=={int(k):v for k,v in stored['symbols'].items()}and sorted(table)==list(range(1,119))
assert table[82]=='Pb'and table[66]=='Dy'and table[5]=='B'
c=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,c.values()))==1036 and d['corpus_sha256']==sha(R/'data/corpus.json')
permutation=d['permutation'];assert permutation[0]==0 and sorted(permutation)==list(range(83))
cipher=d['cipher_alphabet'];alphabet=d['plain_alphabet'];assert len(cipher)==24 and len(alphabet)==25
def expand(values):
    text=''.join('|'if x==0 else table[x].lower()for x in values)
    return [[cipher.index(ch)for ch in part]for part in text.split('|')if part]
for name,ds in d['datasets'].items():
    raw=c if name=='actual'else{n:[permutation[x]for x in a]for n,a in c.items()}
    train=[];suffix=[]
    for n,a in raw.items():
        cut=2*len(a)//3;train+=expand(a[:cut]);suffix+=expand(a[cut:]);code=[];origin=[]
        for i,value in enumerate(a):
            if value==0:code.append(-1);origin.append([i,None])
            else:
                for j,ch in enumerate(table[value].lower()):code.append(cipher.index(ch));origin.append([i,j])
        assert code==ds['full_codes'][n]and origin==ds['origins'][n]
        assert {i for i,j in origin}==set(range(len(a)))
    assert train==ds['training']and suffix==ds['suffix']
source=R/'experiments/homophonic_language/resources/en.txt';assert sha(source)==d['resource_sha256']
inside=False;body=[]
for line in source.read_text(encoding='utf-8-sig').splitlines():
    if line.startswith('*** END OF '):break
    if inside:body.append(line)
    if line.startswith('*** START OF '):inside=True
text=''.join(x for x in unicodedata.normalize('NFC','\n'.join(body)).lower()if 'a'<=x<='z').replace('j','i')
assert hashlib.sha256(text.encode()).hexdigest()==d['normalized_sha256']
model_train=text[:len(text)*7//10];counts=collections.Counter(model_train[i:i+4]for i in range(len(model_train)-3));den=len(model_train)-3+0.1*25**4
def measure(parts,key):
    score=0;windows=0
    for a in parts:
        value=''.join(alphabet[key[x]]for x in a)
        for i in range(len(value)-3):score+=math.log10((counts.get(value[i:i+4],0)+0.1)/den);windows+=1
    return score,windows
records=[];restart_count=0
for record in s['records']:
    assert record['execution']['returncode']==0 and record['answer']['Status']=='COMPLETE' and record['answer']['Proposals']==1600000
    plant=next((p for p in d['plants']if p['name']==record['name']),None)
    dataset=plant if plant else d['datasets'][record['name']]
    expected=[x for part in dataset['training']for x in part+[-1,-1,-1]]
    assert json.loads((P/'jobs'/f"{record['name']}.input.json").read_text())['symbols']==expected
    scores=[]
    for restart in record['answer']['Restarts']:
        assert sorted(restart['Key'])==list(range(25))
        value,n=measure(dataset['training'],restart['Key']);assert abs(value-restart['Score'])<1e-6
        scores.append(value);restart_count+=1
    best=max(range(8),key=lambda i:scores[i]);assert best==record['selected_restart']
    key=record['key'];assert key==record['answer']['Restarts'][best]['Key']
    reserved,n=measure(dataset['suffix'],key);assert abs(reserved/n-record['reserved_mean'])<1e-10
    if plant:
        a,b=plant['source_interval'];truth=''.join(alphabet[x]for part in plant['truth']['training']+plant['truth']['suffix']for x in part)
        assert text[a:b]==truth and a>=4*len(text)//5 and 'q'not in truth
        assert plant['key'][24]==alphabet.index('q')
        for phase in ['training','suffix']:
            assert [[plant['key'][x]for x in part]for part in plant[phase]]==plant['truth'][phase]
        correct=sum(key[x]==v for part,truthpart in zip(plant['suffix'],plant['truth']['suffix'])for x,v in zip(part,truthpart))
        assert correct==record['reserved_correct']==record['reserved_total'] and record['stage_accuracy']==1.0
    else:
        assert record['texts']=={n:''.join('|'if x<0 else alphabet[key[x]]for x in a)for n,a in dataset['full_codes'].items()}
    records.append(dict(name=record['name'],key_sha256=hashlib.sha256(json.dumps(key,separators=(',',':')).encode()).hexdigest(),reserved_mean=record['reserved_mean']))
assert restart_count==32
report=dict(status='PASS',scope='Independent primary-table parsing, all1036raw-cell expansions/origins, all32restart score/key checks, frozen selection/outputs and two mono-stage reserved recoveries; NOT full chemical-encoder recovery or global optimum proof',
    records=records,summary_sha256=sha(P/'summary.json'),audit_code_sha256=sha(Path(__file__)))
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
