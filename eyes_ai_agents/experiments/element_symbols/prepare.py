import collections,hashlib,json,random,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=json.loads((P/'table.json').read_text());table={int(k):v.lower()for k,v in source['symbols'].items()}
assert source['source_sha256']==sha(P/'ciaaw.html') and table[82]=='pb'
cipher_alphabet=''.join(sorted(set(''.join(table[i]for i in range(1,83)))))
assert cipher_alphabet=='abcdefghiklmnoprstuvwxyz'and len(cipher_alphabet)==24
plain_alphabet='abcdefghiklmnopqrstuvwxyz';q=plain_alphabet.index('q')
corpus=json.loads((R/'data/corpus.json').read_text());full=corpus['full'];assert sum(map(len,full.values()))==1036
parent=R/'experiments/coordinate_pairs';parent_meta=json.loads((parent/'inputs.json').read_text())
assert sha(P/'quadgrams.bin')==sha(parent/'quadgrams.bin')==parent_meta['model_sha256']
text=(R/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf8')
text=text.split('*** START OF THE PROJECT GUTENBERG EBOOK',1)[1].split('***',1)[1].split('*** END OF THE PROJECT GUTENBERG EBOOK',1)[0]
text=re.sub('[^a-z]','',text.lower()).replace('j','i');letters=[plain_alphabet.index(c)for c in text]
train=letters[:len(letters)*7//10];freq=collections.Counter(train);reference=sorted(range(25),key=lambda i:(-freq[i],i))

def expand(values):
    out=[];part=[]
    for value in values:
        if value==0:
            if part:out.append(part);part=[]
        else:part.extend(cipher_alphabet.index(ch)for ch in table[value])
    if part:out.append(part)
    return out
key=list(range(1,83));random.Random(227101).shuffle(key);permutation=[0]+key
datasets={}
for name,raw in [('actual',full),('control',{n:[permutation[x]for x in a]for n,a in full.items()})]:
    training=[];suffix=[];full_codes={};origins={}
    for n,a in raw.items():
        split=2*len(a)//3;training+=expand(a[:split]);suffix+=expand(a[split:]);code=[];origin=[]
        for i,value in enumerate(a):
            if value==0:code.append(-1);origin.append([i,None])
            else:
                for j,ch in enumerate(table[value]):code.append(cipher_alphabet.index(ch));origin.append([i,j])
        full_codes[n]=code;origins[n]=origin
    datasets[name]=dict(training=training,suffix=suffix,full_codes=full_codes,origins=origins)
(P/'jobs').mkdir(exist_ok=True)
def job(name,segments):
    symbols=[]
    for part in segments:symbols.extend(part+[-1,-1,-1])
    payload=dict(symbols=symbols,reference_order=reference,seed=227201)
    (P/'jobs'/f'{name}.input.json').write_text(json.dumps(payload)+'\n')
for name,ds in datasets.items():job(name,ds['training'])
template=datasets['actual'];lengths=[sum(map(len,template[x]))for x in ['training','suffix']];size=sum(lengths)
plants=[];start=4*len(letters)//5
for i in range(2):
    chosen=None
    for attempt in range(1000):
        offset=start+100*attempt
        if offset+size>len(letters):break
        if q not in letters[offset:offset+size]:chosen=offset;break
    assert chosen is not None,'UNRUN_SOURCE: no declared Q-free stage fixture'
    plain=letters[chosen:chosen+size];start=chosen+size+100
    key=[x for x in range(25)if x!=q];random.Random(227001+i).shuffle(key);key.append(q)
    inv=[key.index(x)for x in range(25)];position=0;ds={};truth={}
    for phase in ['training','suffix']:
        ds[phase]=[];truth[phase]=[]
        for part in template[phase]:
            sourcepart=plain[position:position+len(part)];position+=len(part)
            truth[phase].append(sourcepart);ds[phase].append([inv[x]for x in sourcepart])
    assert position==size
    ds.update(name='plant'+str(i),key=key,truth=truth,source_interval=[chosen,chosen+size],source_attempts=attempt+1,
        scope='Final monoalphabetic stage check only; NOT a full element-symbol encoder')
    plants.append(ds);job(ds['name'],ds['training'])
record=dict(corpus_sha256=sha(R/'data/corpus.json'),table_sha256=sha(P/'table.json'),primary_page_sha256=sha(P/'ciaaw.html'),
    model_sha256=sha(P/'quadgrams.bin'),resource_sha256=sha(R/'experiments/homophonic_language/resources/en.txt'),
    normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),fitter_source_sha256=sha(parent/'Fit.cs'),
    cipher_alphabet=cipher_alphabet,plain_alphabet=plain_alphabet,permutation=permutation,datasets=datasets,plants=plants,
    stage_only_calibration=True,coordinates='Canonical zero-based header-inclusive raw indices; per-letter origin [raw index, element-symbol character index]; -1 is a boundary')
(P/'inputs.json').write_text(json.dumps(record,indent=2)+'\n')
print('Prepared element expansion; actual training/reserved letters',lengths,'total',size,flush=True)
