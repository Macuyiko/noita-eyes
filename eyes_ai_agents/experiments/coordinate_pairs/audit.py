import hashlib,json,math,random,re
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'inputs.json').read_text());s=json.loads((P/'summary.json').read_text());f=json.loads((P/'freeze.json').read_text())
assert s['gate'] and s['freeze_sha256']==sha(P/'freeze.json')
for name,h in f['code'].items():assert sha(P/name)==h
for name,h in f['inputs'].items():assert sha(P/'jobs'/name)==h
assert f['private_sha256']==sha(P/'inputs.json') and f['model_sha256']==sha(P/'quadgrams.bin')
assert f['runtime_sha256']==sha(Path('C:/Program Files/PowerShell/7/pwsh.exe'))
corpus=json.loads((R/'data/corpus.json').read_text());full=corpus['full']
assert sum(map(len,full.values()))==1036 and sha(R/'data/corpus.json')==d['corpus_sha256']
source=R/'experiments/homophonic_language/resources/en.txt';assert sha(source)==d['resource_sha256']
inside=False;body=[]
for line in source.read_text(encoding='utf8').splitlines():
    if line.startswith('*** END OF THE PROJECT GUTENBERG EBOOK'):break
    if inside:body.append(line)
    if line.startswith('*** START OF THE PROJECT GUTENBERG EBOOK'):inside=True
text=''.join(re.findall('[a-z]','\n'.join(body).lower())).replace('j','i')
assert hashlib.sha256(text.encode()).hexdigest()==d['normalized_sha256']
alphabet=d['alphabet'];letters=[alphabet.index(x)for x in text];train=letters[:len(letters)*7//10]
counts=Counter(tuple(train[i:i+4])for i in range(len(train)-3));denominator=len(train)-3+0.1*25**4
def score(labels,key):
    values=[key[x]for x in labels]
    return sum(math.log10((counts.get(tuple(values[i:i+4]),0)+0.1)/denominator)for i in range(len(values)-3))
permutation=d['control_permutation'];assert permutation[0]==0 and sorted(permutation)==list(range(83))
def base5(v):
    out=''
    while v:out=str(v%5)+out;v//=5
    return out.rjust(3,'0')
for name,ds in d['datasets'].items():
    order=corpus['names']if name.startswith('raw_')else d['selected_order']
    tokens=[(n,i)for n in order for i in range(len(full[n]))]
    if name.startswith('zero_'):
        start=next(i for i,(n,j)in enumerate(tokens)if full[n][j]==0)+1
        tokens=tokens[start:]+tokens[:start]
        tokens=[(n,j)for n,j in tokens if full[n][j]!=0]
    assert ds['source_pairs']==[[list(tokens[i]),list(tokens[i+1])]for i in range(0,len(tokens),2)]
    assert len(set(tokens))==len(tokens) and len(tokens)+len(ds['excluded'])==1036
    values=[]
    for pair in ds['source_pairs']:
        x,y=[full[n][i]for n,i in pair]
        if name.endswith('control'):x,y=permutation[x],permutation[y]
        a,b=base5(x),base5(y);values.extend(5*int(u)+int(v)for u,v in zip(a,b))
    assert values==ds['labels']
selected=[];total_proposals=0
for record in s['records']:
    assert record['execution']['returncode']==0 and record['answer']['Status']=='COMPLETE'
    assert record['answer']['Proposals']==1600000;total_proposals+=record['answer']['Proposals']
    plant=next((x for x in d['plants']if x['name']==record['name']),None)
    dataset=plant if plant is not None else d['datasets'][record['name']]
    values=dataset['labels'];n=dataset['train_letters']
    job=json.loads((P/'jobs'/f"{record['name']}.input.json").read_text())
    assert job['symbols']==values[:n] and len(job['symbols'])==2*len(values)//3
    restart_scores=[]
    for restart in record['answer']['Restarts']:
        assert sorted(restart['Key'])==list(range(25)) and 0<=restart['Cleanup']<=50
        measured=score(values[:n],restart['Key']);assert abs(measured-restart['Score'])<1e-6;restart_scores.append(measured)
    best=max(range(8),key=lambda i:restart_scores[i])
    assert record['selected_restart']==best and record['key']==record['answer']['Restarts'][best]['Key']
    key=record['key'];plain=''.join(alphabet[key[x]]for x in values);assert plain==record['plaintext']
    assert abs(score(values[n:],key)/(len(values)-n-3)-record['reserved_score'])<1e-10
    if plant is not None:
        a,b=plant['source_interval'];assert a>=len(letters)*8//10 and letters[a:b]==plant['plaintext']
        assert sorted(plant['key'])==list(range(25))
        assert [plant['key'][x]for x in plant['labels']]==plant['plaintext']
        assert [key[x]for x in values[n:]]==plant['plaintext'][n:] and record['reserved_accuracy']==1.0
    selected.append(dict(name=record['name'],reserved_score=record['reserved_score']))
report=dict(status='PASS',scope='All six completed fits/48 final restart keys, independent tuple-quadgram scores, derived source-pair origins, source/target/code/input/model/runtime hashes, frozen suffixes and both perfect planted reserved recoveries; no global optimization proof',
    proposals=total_proposals,planted_reserved_correct=1033,selected=selected,
    summary_sha256=sha(P/'summary.json'),audit_code_sha256=sha(Path(__file__)))
(P/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
