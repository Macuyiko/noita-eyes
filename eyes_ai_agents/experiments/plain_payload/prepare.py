import hashlib,json,random,re,shutil,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    old=P.parent/'coordinate_pairs';base=json.loads((old/'inputs.json').read_text());alphabet=base['alphabet']
    resource=P.parent/'homophonic_language/resources/en.txt';assert sha(resource)==base['resource_sha256']
    body=resource.read_text(encoding='utf-8').split('*** START OF THE PROJECT GUTENBERG EBOOK',1)[1].split('***',1)[1].split('*** END OF THE PROJECT GUTENBERG EBOOK',1)[0]
    norm=re.sub('[^a-z]','',unicodedata.normalize('NFC',body).lower()).replace('j','i')
    assert hashlib.sha256(norm.encode()).hexdigest()==base['normalized_sha256']
    train=norm[:len(norm)*7//10];freq=Counter(train);reference=sorted(range(25),key=lambda i:(-freq[alphabet[i]],i))
    assert sha(old/'quadgrams.bin')==base['model_sha256']
    dependencies=[P.parent/'element_symbols/Fit.cs',P.parent/'element_symbols/worker.ps1',old/'quadgrams.bin']
    for source in dependencies:shutil.copyfile(source,P/source.name)
    controlpath=P.parent/'omission_actual/inputs.json';prior=json.loads(controlpath.read_text());names=list(c)
    control=dict(zip(names,prior['control']['rows']))
    cases=[dict(name='actual',full=c,seed=244101),dict(name='control',full=control,seed=244201)]
    for j,offset in enumerate([5000,8000]):
        rng=random.Random(244001+j);key=list(range(25));rng.shuffle(key);inverse={v:i for i,v in enumerate(key)}
        reserved=norm[len(norm)*8//10:];letters=reserved[offset:offset+1027];assert len(letters)==1027
        at=0;full={};truth={}
        for name,a in c.items():
            plain=[alphabet.index(x) for x in letters[at:at+len(a)-1]];at+=len(a)-1;raw=[rng.randrange(83)]
            for v in plain:
                p=inverse[v];choices=[x for x in range(p,83,25) if x!=raw[-1]];raw.append(rng.choice(choices))
            full[name]=raw;truth[name]=plain
        cases.append(dict(name='plant'+str(j),full=full,truth=truth,true_key=key,seed=244301+j*100,source_offset=offset))
    (P/'jobs').mkdir(exist_ok=True)
    for case in cases:
        symbols=[]
        for a in case['full'].values():symbols.extend(x%25 for x in a[1:2*len(a)//3]);symbols.append(-1)
        (P/'jobs'/(case['name']+'.input.json')).write_text(json.dumps(dict(symbols=symbols,reference_order=reference,seed=case['seed'])))
    d=dict(corpus_sha256=sha(cp),resource_sha256=sha(resource),normalized_sha256=base['normalized_sha256'],control_input_sha256=sha(controlpath),
           dependencies={str(x.relative_to(ROOT)).replace('\\','/'):sha(x) for x in dependencies},alphabet=alphabet,cases=cases,
           table_sha256=sha(P/'quadgrams.bin'),code_sha256=sha(Path(__file__)))
    (P/'inputs.json').write_text(json.dumps(d,indent=2)+'\n');print('prepared4 cases;679 prefix348reserve')
if __name__=='__main__':main()
