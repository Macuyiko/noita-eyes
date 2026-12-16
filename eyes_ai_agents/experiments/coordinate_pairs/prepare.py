import hashlib,json,math,random,re,struct,unicodedata
from collections import Counter
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
alphabet='abcdefghiklmnopqrstuvwxyz'
resource=R/'experiments/homophonic_language/resources/en.txt'
receipt=json.loads((resource.parent/'receipt.json').read_text())
assert sha(resource)==receipt['resources']['en']['sha256']
text=resource.read_text(encoding='utf8');text=text.split('*** START OF THE PROJECT GUTENBERG EBOOK',1)[1].split('***',1)[1].split('*** END OF THE PROJECT GUTENBERG EBOOK',1)[0]
normalized=re.sub('[^a-z]','',unicodedata.normalize('NFC',text).lower()).replace('j','i')
letters=[alphabet.index(c)for c in normalized];train=letters[:len(letters)*7//10]
counts=Counter()
for a,b,c,d in zip(train,train[1:],train[2:],train[3:]):counts[((a*25+b)*25+c)*25+d]+=1
denominator=len(train)-3+0.1*25**4
weights=[math.log10((counts[i]+0.1)/denominator)for i in range(25**4)]
(P/'quadgrams.bin').write_bytes(struct.pack('<'+'d'*len(weights),*weights))
freq=Counter(train);reference=sorted(range(25),key=lambda x:(-freq[x],x))

def unpack(values):
    assert len(values)%2==0
    out=[]
    for a,b in zip(values[::2],values[1::2]):
        out.extend([5*(a//25)+(b//25),5*((a//5)%5)+(b//5)%5,5*(a%5)+b%5])
    return out
def pack(labels):
    assert len(labels)%3==0
    out=[]
    for i in range(0,len(labels),3):
        x=labels[i:i+3];out.extend([sum((v//5)*5**(2-j)for j,v in enumerate(x)),sum((v%5)*5**(2-j)for j,v in enumerate(x))])
    return out
for seed in range(16):
    rng=random.Random(seed);labels=[rng.randrange(25)for _ in range(300)];assert unpack(pack(labels))==labels
corpus=json.loads((R/'data/corpus.json').read_text());full=corpus['full'];assert sum(map(len,full.values()))==1036
order=json.loads((R/'experiments/circular_pairs/result.json').read_text())['first_zero_removed_witness']['order']
assert order==['E1','W1','E2','W2','W3','E3','E4','W4','E5']
key=list(range(1,83));random.Random(223101).shuffle(key);permutation=[0]+key

def layout(name,control):
    chosen=corpus['names']if name=='raw'else order
    flat=[(n,i,permutation[v]if control else v)for n in chosen for i,v in enumerate(full[n])]
    excluded=[];segments=[]
    if name=='raw':segments=[flat]
    else:
        z=[i for i,x in enumerate(flat)if x[2]==0]
        excluded=[flat[i][:2]for i in z]
        for i,start in enumerate(z):
            end=z[(i+1)%len(z)]
            segment=flat[start+1:end]if end>start else flat[start+1:]+flat[:end]
            assert len(segment)%2==0;segments.append(segment)
    tokens=[x for segment in segments for x in segment]
    pairs=[[a[:2],b[:2]]for a,b in zip(tokens[::2],tokens[1::2])]
    labels=unpack([x[2]for x in tokens])
    assert len({(x[0],x[1])for x in tokens})==len(tokens)
    assert len(tokens)+len(excluded)==1036
    return dict(labels=labels,source_pairs=pairs,excluded=excluded,segment_trigram_lengths=[len(x)for x in segments])

(P/'jobs').mkdir(exist_ok=True)
datasets={};plants=[]
def job(name,labels):
    n=2*len(labels)//3
    j=dict(symbols=labels[:n],reference_order=reference,seed=223201)
    (P/'jobs'/f'{name}.input.json').write_text(json.dumps(j)+'\n')
    return n
for i,name in enumerate(['raw','zero_delimited']):
    for control in [False,True]:
        ds=name+('_control'if control else '_actual');datasets[ds]=layout(name,control);datasets[ds]['train_letters']=job(ds,datasets[ds]['labels'])
    size=len(datasets[name+'_actual']['labels']);start=len(letters)*8//10+i*5000
    plain=letters[start:start+size];assert len(plain)==size
    key=list(range(25));random.Random(223001+i).shuffle(key)
    inv=[key.index(x)for x in range(25)];labels=[inv[x]for x in plain]
    packed=pack(labels);assert unpack(packed)==labels
    plant=dict(name='plant'+str(i),key=key,plaintext=plain,labels=labels,synthetic_trigrams=packed,
               source_interval=[start,start+size],train_letters=job('plant'+str(i),labels))
    plants.append(plant)
data=dict(alphabet=alphabet,datasets=datasets,plants=plants,control_permutation=permutation,
    corpus_sha256=sha(R/'data/corpus.json'),resource_sha256=sha(resource),model_sha256=sha(P/'quadgrams.bin'),
    normalized_sha256=hashlib.sha256(normalized.encode()).hexdigest(),model_train_letters=len(train),
    coordinates='source pairs are canonical zero-based header-inclusive; output letters have separate sequential indices',
    selected_order=order,preexposed=True)
(P/'inputs.json').write_text(json.dumps(data,indent=2)+'\n')
print('Prepared two exact layouts, two keyed plants and matched raw-renaming controls; no fits yet.')
