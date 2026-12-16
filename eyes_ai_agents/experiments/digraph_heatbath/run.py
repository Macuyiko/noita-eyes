import collections,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'experiments/learned_digraphs'));sys.path.insert(0,str(ROOT))
from experiments.learned_digraphs import run as base
from gibbs import conditional,run as native
def block_layout(rows):
    g,counts,_,_=base.layout(rows);a=np.zeros((83,len(g)),np.int64);sizes=np.zeros(83,np.int64)
    for label in range(83):
        indices=np.flatnonzero(np.any(g//2==label,axis=1));sizes[label]=len(indices);a[label,:len(indices)]=indices;assert counts[2*label]==counts[2*label+1]
    return g,counts,a,sizes
def preflight(m):
    rng=random.Random(347000);fixtures=[]
    for index in range(2):
        raw=[[rng.randrange(8) for _ in range(7)] for _ in range(3)];rows=base.expand(raw);g,counts,a,sizes=block_layout(rows);mono=base.monogram_table(sum(map(len,rows)),m['unigrams']);pairs=rng.sample(range(37**2),83);key=np.array([v for pair in pairs for v in divmod(pair,37)],np.int64);owners=np.full(37**2,-1,np.int64)
        for label,pair in enumerate(pairs):owners[pair]=label
        label=3 if index==0 else 82;charcounts=np.bincount(key[np.concatenate(rows)],minlength=37).astype(np.int64);deltas=np.empty(37**2);copy=key.copy();evaluated=conditional(key,label,owners,counts[2*label],charcounts,g,a[label],sizes[label],m['quad_scores'],mono,deltas);assert np.array_equal(key,copy) and evaluated==1287;score=base.score_segments([key[row] for row in rows],m)['total']
        for pair,delta in enumerate(deltas):
            if owners[pair]>=0 and owners[pair]!=label:assert np.isneginf(delta);continue
            trial=key.copy();trial[2*label:2*label+2]=divmod(pair,37);scalar=base.score_segments([trial[row] for row in rows],m)['total'];assert abs(delta-(scalar-score))<1e-6
        fixtures.append({'raw':raw,'key':key.tolist(),'label':label,'deltas':[None if np.isneginf(v) else float(v) for v in deltas],'evaluated':evaluated})
    return fixtures
def fit(raw,m,weights,seed,label):
    prefix=base.expand([row[1:2*len(row)//3] for row in raw.values()]);suffix=base.expand([row[2*len(row)//3:] for row in raw.values()]);assert sum(map(len,prefix))==1358 and sum(map(len,suffix))==696;g,counts,a,sizes=block_layout(prefix);mono=base.monogram_table(1358,m['unigrams']);runs=[];selected=None;best=-math.inf;began=time.monotonic()
    for i in range(8):
        if time.monotonic()-began>=600:return {'status':'UNKNOWN_TIMEOUT','runs':runs}
        score,key,final,finalkey,changed,evaluated,tracekeys,tracescores=native(g,counts,a,sizes,m['quad_scores'],mono,weights,16,seed+i);scalar=base.score_segments([key[row] for row in prefix],m)['total'];assert abs(score-scalar)<1e-6 and evaluated==16*83*1287
        runs.append({'seed':seed+i,'score':float(score),'key':key.tolist(),'final_score':float(final),'final_key':finalkey.tolist(),'changed':int(changed),'evaluated':int(evaluated),'sweep_keys':tracekeys.tolist(),'sweep_scores':tracescores.tolist()})
        if score>best:best=float(score);selected=key.copy()
    freeze={'input_sha256':base.digest(raw),'key':selected.tolist(),'key_sha256':base.digest(selected.tolist()),'score':best,'runs':runs};(P/(label+'.freeze.json')).write_text(json.dumps(freeze,indent=2)+'\n');decoded={name:[selected[2*v+j].item() for v in row[1:] for j in [0,1]] for name,row in raw.items()}
    return {'status':'HEURISTIC_CANDIDATE','freeze':freeze,'seconds':time.monotonic()-began,'decoded':decoded,'texts':{name:''.join(m['alphabet'][v] for v in row) for name,row in decoded.items()},'train_score':base.score_segments([selected[row] for row in prefix],m),'reserve_score':base.score_segments([selected[row] for row in suffix],m)}
def main():
    shape=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,shape.values()))==1036;m=base.model('en');v=m['values'][:7*len(m['values'])//10];weights=np.bincount(v[:-1]*37+v[1:],minlength=37**2).astype(float)+.5;weights/=weights.sum();fixtures=preflight(m);plants=[base.plant(shape,m,weights,1000+i) for i in range(2)];ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(shape,next(c['full'] for c in ci['cases'] if c['name']=='control')));c3=lambda data:collections.Counter(tuple(row[i:i+3]) for row in data.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    deps=[ROOT/'data/corpus.json',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/learned_digraphs/run.py',ROOT/'experiments/learned_digraphs/kernel.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/homophonic_language/resources/en.txt',P/'PLAN.md',P/'gibbs.py',Path(__file__)]
    r={'hashes':{str(p.relative_to(ROOT)):base.sha(p) for p in deps},'model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'pair_weights':weights.tolist(),'preflight':fixtures,'plants':plants,'profiles':[]}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    save()
    for index,(label,data,seed) in enumerate([('plant0',plants[0]['raw'],347100),('plant1',plants[1]['raw'],347110),('actual',shape,347500),('control',control,347600)]):
        f=fit(data,m,weights,seed,label);entry={'label':label,'input_sha256':base.digest(data),'result':f}
        if index<2 and f['status']=='HEURISTIC_CANDIDATE':
            truth=plants[index]['plaintext'];entry['reserve_characters_correct']=sum(a==b for name,row in data.items() for a,b in zip(f['decoded'][name][2*(2*len(row)//3-1):],truth[name][2*(2*len(row)//3-1):]));entry['reserve_blocks_correct']=sum(f['decoded'][name][2*i:2*i+2]==truth[name][2*i:2*i+2] for name,row in data.items() for i in range(2*len(row)//3-1,len(row)-1))
        r['profiles'].append(entry);save();print(label,f['status'],entry.get('reserve_characters_correct'),f.get('seconds'),f.get('reserve_score'),flush=True)
        if label in ['actual','control'] and f['status']=='HEURISTIC_CANDIDATE':
            for name,text in f['texts'].items():print(name,text,flush=True)
    r['terminal']=True;save()
if __name__=='__main__':main()
