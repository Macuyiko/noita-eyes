import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
from language import monogram_table,score_segments
from kernel import anneal,change,value
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def expand(rows):return [[2*v+j for v in row for j in [0,1]] for row in rows]
def layout(rows):
    counts=np.bincount(np.concatenate(rows),minlength=166).astype(np.int64);grams=np.array([row[i:i+4] for row in rows for i in range(len(row)-3)],np.int64).reshape(-1,4);affected=np.zeros((166,len(grams)),np.int64);sizes=np.zeros(166,np.int64)
    for v in range(166):
        indices=np.flatnonzero(np.any(grams==v,axis=1));sizes[v]=len(indices);affected[v,:len(indices)]=indices
    return grams,counts,affected,sizes
def preflight(m):
    rng=random.Random(346000);fixtures=[]
    for trial in range(128):
        rows=expand([[rng.randrange(83) for _ in range(rng.randrange(4,15))] for _ in range(3)]);g,counts,a,sizes=layout(rows);mono=monogram_table(sum(map(len,rows)),m['unigrams']);pairs=rng.sample(range(37**2),83);key=np.array([v for pair in pairs for v in [pair//37,pair%37]],np.int64);old=key.copy();charcounts=np.bincount(key[np.concatenate(rows)],minlength=37).astype(np.int64);scores=np.array([value(key,gram,m['quad_scores'],37) for gram in g]);first=rng.randrange(83);second=rng.randrange(83)
        if trial%2==0:
            indices=np.array([2*first+rng.randrange(2)],np.int64);new=np.array([rng.randrange(37)],np.int64)
        else:
            while second==first:second=rng.randrange(83)
            indices=np.array([2*first,2*first+1,2*second,2*second+1],np.int64);new=key[[2*second,2*second+1,2*first,2*first+1]].copy()
        delta,length=change(key,indices,new,len(indices),counts,charcounts,g,a,sizes,m['quad_scores'],mono,scores,np.zeros(len(g),np.int64),1,np.empty(len(g),np.int64),np.empty(len(g)),np.zeros(37,np.int64));before=score_segments([old[row] for row in rows],m)['total'];after=score_segments([key[row] for row in rows],m)['total'];assert abs(delta-(after-before))<1e-6
        fixtures.append({'rows':rows,'before_key':old.tolist(),'indices':indices.tolist(),'new':new.tolist(),'before_score':before,'after_score':after,'delta':float(delta),'touched':int(length)})
    return fixtures
def plant(shape,m,weights,index):
    rng=random.Random(346001+index);pairs=[]
    while len(pairs)<83:
        v=rng.choices(range(37**2),weights=weights,k=1)[0]
        if v not in pairs:pairs.append(v)
    key=[v for pair in pairs for v in [pair//37,pair%37]];plain={};body={}
    for name,row in shape.items():
        context=[36,36,36];previous=-1;out=[];text=[]
        for _ in row[1:]:
            logweights=[]
            for label,pair in enumerate(pairs):
                a,b=divmod(pair,37);u,v,w=context[-3:];logweights.append(-math.inf if label==previous else float(m['quad_scores'][((u*37+v)*37+w)*37+a]+m['quad_scores'][((v*37+w)*37+a)*37+b]))
            peak=max(logweights);label=rng.choices(range(83),weights=[math.exp(v-peak) for v in logweights],k=1)[0];a,b=divmod(pairs[label],37);out.append(label);text.extend([a,b]);context.extend([a,b]);previous=label
        plain[name]=text;body[name]=out
    raw={name:[rng.randrange(83)]+row for name,row in body.items()};assert all([key[2*v+j] for v in row for j in [0,1]]==plain[name] for name,row in body.items())
    return {'seed':346001+index,'key':key,'pairs':pairs,'plaintext':plain,'raw':raw,'key_sha256':digest(key),'input_sha256':digest(raw),'full_coverage':len({v for row in body.values() for v in row}),'prefix_coverage':len({v for row in raw.values() for v in row[1:2*len(row)//3]})}
def fit(raw,m,weights,seed,label):
    train=expand([row[1:2*len(row)//3] for row in raw.values()]);suffix=expand([row[2*len(row)//3:] for row in raw.values()]);assert sum(map(len,train))==1358 and sum(map(len,suffix))==696;g,counts,a,sizes=layout(train);mono=monogram_table(1358,m['unigrams']);runs=[];best=-math.inf;selected=None;began=time.monotonic()
    for i in range(8):
        if time.monotonic()-began>=600:return {'status':'UNKNOWN_TIMEOUT','runs':runs}
        score,key,accepted,invalid=anneal(g,counts,a,sizes,m['quad_scores'],mono,weights,250000,seed+i);assert len({(key[2*j],key[2*j+1]) for j in range(83)})==83;scalar=score_segments([key[row] for row in train],m)['total'];assert abs(score-scalar)<1e-6;runs.append({'seed':seed+i,'key':key.tolist(),'score':float(score),'scalar_score':scalar,'accepted':int(accepted),'invalid_pair_proposals':int(invalid),'nominal_proposals':250000})
        if score>best:best=float(score);selected=key.copy()
    freeze={'input_sha256':digest(raw),'key':selected.tolist(),'key_sha256':digest(selected.tolist()),'score':best,'runs':runs};(P/f'{label}.freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    decoded={name:[selected[2*v+j].item() for v in row[1:] for j in [0,1]] for name,row in raw.items()};return {'status':'HEURISTIC_CANDIDATE','freeze':freeze,'seconds':time.monotonic()-began,'decoded':decoded,'texts':{name:''.join(m['alphabet'][v] for v in row) for name,row in decoded.items()},'train_score':score_segments([selected[row] for row in train],m),'reserve_score':score_segments([selected[row] for row in suffix],m)}
def main():
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,raw.values()))==1036;m=model('en');values=m['values'][:7*len(m['values'])//10];weights=np.bincount(values[:-1]*37+values[1:],minlength=37**2).astype(float)+.5;weights/=weights.sum();fixtures=preflight(m)
    plants=[plant(raw,m,weights,i) for i in range(2)];ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(raw,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    counter=lambda data:collections.Counter(tuple(row[i:i+3]) for row in data.values() for i in range(1,2*len(row)//3-2));assert counter(raw)!=counter(control)
    deps=[ROOT/'data/corpus.json',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/homophonic_language/resources/en.txt',P/'PLAN.md',P/'kernel.py',Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'pair_weights':weights.tolist(),'pair_weights_sha256':hashlib.sha256(weights.astype('<f8').tobytes()).hexdigest(),'preflight':fixtures,'plants':plants,'profiles':[]}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    save()
    for label,data,seed,index in [('plant0',plants[0]['raw'],346100,0),('plant1',plants[1]['raw'],346110,1),('actual',raw,346500,None),('control',control,346600,None)]:
        result=fit(data,m,weights,seed,label);entry={'label':label,'input_sha256':digest(data),'result':result}
        if index is not None and result['status']=='HEURISTIC_CANDIDATE':
            entry['reserve_characters_correct']=sum(x==y for name,row in data.items() for x,y in zip(result['decoded'][name][2*(2*len(row)//3-1):],plants[index]['plaintext'][name][2*(2*len(row)//3-1):]));entry['reserve_blocks_correct']=sum(result['decoded'][name][2*i:2*i+2]==plants[index]['plaintext'][name][2*i:2*i+2] for name,row in data.items() for i in range(2*len(row)//3-1,len(row)-1))
        r['profiles'].append(entry);save();print(label,result['status'],entry.get('reserve_characters_correct'),'/696',result.get('reserve_score'),flush=True)
        if label in ['actual','control'] and result['status']=='HEURISTIC_CANDIDATE':
            for name,text in result['texts'].items():print(name,text,flush=True)
    r['terminal']=True;save()
if __name__=='__main__':main()
