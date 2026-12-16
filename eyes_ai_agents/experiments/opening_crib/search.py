import collections,hashlib,importlib.util,json,math,random,sys,time
from pathlib import Path
import numpy as np
from numba import njit
P=Path(__file__).resolve().parent;R=P.parents[1];DEP=R/'experiments/homophonic_language'
sys.path.insert(0,str(DEP))
spec=importlib.util.spec_from_file_location('n06_small_engine',DEP/'run.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
from language import build_model,score_segments,monogram_table
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
corpus=json.loads((R/'data/corpus.json').read_text());full=corpus['full'];names=corpus['names'];assert sum(map(len,full.values()))==1036
model=build_model('en_letters');alphabet=model['alphabet']
headers=[full[n][0]for n in names];pins={v:alphabet.index('t')for v in headers};pins.update({66:alphabet.index('h'),5:alphabet.index('e')})
free=np.array([x for x in range(83)if x not in pins],dtype=np.int64)
pin_key=np.full(83,-1,dtype=np.int64)
for v,letter in pins.items():pin_key[v]=letter

@njit
def anneal(grams,glyph_counts,affected,sizes,quad,mono,probabilities,steps,seed,pinned,free):
    np.random.seed(seed);size=len(probabilities);cumulative=np.cumsum(probabilities)
    key=np.zeros(83,dtype=np.int64);letter_counts=np.zeros(size,dtype=np.int64)
    for glyph in range(83):
        key[glyph]=pinned[glyph]if pinned[glyph]>=0 else min(np.searchsorted(cumulative,np.random.random()),size-1)
        letter_counts[key[glyph]]+=glyph_counts[glyph]
    scores=np.empty(len(grams),dtype=np.float64);total=0.0
    for i in range(len(grams)):scores[i]=base.gram_score(key,grams[i],quad,size);total+=scores[i]
    for letter in range(size):total+=mono[letter,letter_counts[letter]]
    best=total;best_key=key.copy();touched=np.empty(len(grams),dtype=np.int64)
    marks=np.zeros(len(grams),dtype=np.int64);trial_scores=np.empty(len(grams),dtype=np.float64);accepted=0
    for step in range(steps):
        first=free[np.random.randint(len(free))];old=key[first];second=-1
        if np.random.random()<0.8:new=np.random.randint(size)
        else:second=free[np.random.randint(len(free))];new=key[second]
        if new==old:continue
        delta,length,mass=base.trial_delta(key,first,second,new,glyph_counts,letter_counts,grams,affected,sizes,quad,mono,size,scores,marks,step+1,touched,trial_scores)
        temperature=15.0*math.exp(math.log(0.5/15.0)*step/max(steps-1,1))
        if delta>=0 or np.random.random()<math.exp(delta/temperature):
            accepted+=1;letter_counts[old]-=mass;letter_counts[new]+=mass
            for item in range(length):scores[touched[item]]=trial_scores[item]
            total+=delta
            if total>best:best=total;best_key=key.copy()
        else:
            key[first]=old
            if second>=0:key[second]=new
    return best_key,accepted

def fit(data,seed):
    training,suffix=base.split(data);grams,counts,affected,sizes=base.layout(training)
    mono=monogram_table(sum(map(len,training)),model['unigrams']);records=[];start=time.monotonic()
    for restart in range(8):
        if time.monotonic()-start>60:return dict(status='UNKNOWN_TIMEOUT',restarts=records)
        key,accepted=anneal(grams,counts,affected,sizes,model['quad_scores'],mono,model['unigrams'],250000,seed+restart,pin_key,free)
        assert all(int(key[v])==letter for v,letter in pins.items())
        score=score_segments([key[x]for x in training],model)
        records.append(dict(key=key.tolist(),score=score,accepted=int(accepted),proposals=250000,seed=seed+restart))
    best=max(range(8),key=lambda i:records[i]['score']['total']);key=np.array(records[best]['key'])
    return dict(status='HEURISTIC_CANDIDATE',restarts=records,selected_restart=best,key=key.tolist(),
        training_score=records[best]['score'],suffix_score=score_segments([key[x]for x in suffix],model),
        text={n:''.join(alphabet[key[x]]for x in data[n])for n in names},seconds=time.monotonic()-start)

def plant(index):
    rng=random.Random(224001+index);mapping=[-1]*83
    for v,letter in pins.items():mapping[v]=letter
    slots=[x for x in range(83)if x not in pins];rng.shuffle(slots)
    needs=[]
    for letter in range(26):
        if letter==alphabet.index('t'):continue
        needs.extend([letter]*(2-sum(x==letter for x in mapping)))
    weights=[float(model['unigrams'][i])if i!=alphabet.index('t')else 0 for i in range(26)]
    needs+=rng.choices(range(26),weights=weights,k=len(slots)-len(needs))
    for v,letter in zip(slots,needs):mapping[v]=letter
    pools={letter:[v for v,x in enumerate(mapping)if x==letter]for letter in range(26)}
    assert min(map(len,pools.values()))>=2 and set(pools[alphabet.index('t')])==set(headers)
    start=4*len(model['values'])//5+index*10000;offset=start;plain={};cipher={}
    for n in names:
        text=model['values'][offset:offset+len(full[n])].tolist();offset+=len(text);assert len(text)==len(full[n])
        text[:3]=[alphabet.index(x)for x in 'the'];plain[n]=text;values=[full[n][0],66,5]
        for letter in text[3:]:values.append(rng.choice([v for v in pools[letter]if v!=values[-1]]))
        cipher[n]=values
    return dict(cipher=cipher,plaintext=plain,mapping=mapping,resource_interval=[start,offset])

locked={n:{i for i,x in enumerate(full[n])if x in pins}for n in names};grams=collections.defaultdict(list)
for n,a in full.items():
    for i in range(len(a)-3):grams[tuple(a[i:i+4])].append((n,i))
for hits in grams.values():
    if len(hits)>1:
        for n,i in hits:locked[n].update(range(i,i+4))
for a,x,b,y,length in json.loads((R/'data/relations.json').read_text())['windows']:
    locked[a].update(range(x,x+length));locked[b].update(range(y,y+length))
control={n:list(v)for n,v in full.items()};rng=random.Random(224101)
for n,a in control.items():
    split=2*len(a)//3
    for lo,hi in [(0,split),(split,len(a))]:
        movable=[i for i in range(lo,hi)if i not in locked[n]]
        if len(movable)<2:continue
        for _ in range(2000):
            i,j=rng.sample(movable,2);a[i],a[j]=a[j],a[i]
            if any(a[k]==a[k+1]for t in [i,j]for k in [t-1,t]if 0<=k<len(a)-1):a[i],a[j]=a[j],a[i]
changed=sum(a!=b for n in names for a,b in zip(full[n],control[n]));assert changed>=40
plants=[plant(i)for i in range(2)]
inputs=dict(corpus_sha256=sha(R/'data/corpus.json'),model_sha256=model['model_sha256'],pins=pins,
    dependencies={str(x.relative_to(R)):sha(x)for x in [DEP/'run.py',DEP/'language.py',DEP/'resources/en.txt',R/'eyes.py']},
    code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),control=control,locked={n:sorted(x)for n,x in locked.items()},changed=changed,plants=plants,
    coordinates='zero-based header-inclusive; per-panel prefix 0:floor(2n/3), suffix floor(2n/3):n')
assert not(P/'inputs.json').exists();(P/'inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
# Compile using a one-step planted call; no scored recovery or actual fitting.
training,_=base.split(plants[0]['cipher']);gg,cc,aa,ss=base.layout(training)
anneal(gg,cc,aa,ss,model['quad_scores'],monogram_table(688,model['unigrams']),model['unigrams'],1,224200,pin_key,free)
records=[];gate=True
for i,p in enumerate(plants):
    result=fit(p['cipher'],224301);correct=total=0
    if result['status']=='HEURISTIC_CANDIDATE':
        for n in names:
            lo=2*len(full[n])//3
            for v,letter in zip(p['cipher'][n][lo:],p['plaintext'][n][lo:]):correct+=result['key'][v]==letter;total+=1
    result.update(name='plant'+str(i),suffix_correct=correct,suffix_total=total);records.append(result);gate &= total==348 and correct/total>=0.98
    print('plant',i,result['status'],correct,'/',total,flush=True)
if gate:
    for name,values in [('actual',full),('control',control)]:
        result=fit(values,224301);result['name']=name;records.append(result);print(name,result['status'],flush=True)
else:records.extend(dict(name=name,status='UNRUN_GATE')for name in ['actual','control'])
(P/'result.json').write_text(json.dumps(dict(gate=gate,records=records,input_sha256=sha(P/'inputs.json')),indent=2)+'\n')
print('FINISHED gate='+str(gate),flush=True)
