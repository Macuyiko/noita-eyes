import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'experiments/learned_digraphs'));sys.path.insert(0,str(ROOT))
from experiments.learned_digraphs import run as base
from experiments.digraph_global.kernel import global_delta,run as native

def block_layout(rows):
    g,counts,_,_=base.layout(rows);affected=np.zeros((83,len(g)),np.int64);sizes=np.zeros(83,np.int64)
    for label in range(83):
        indices=np.flatnonzero(np.any(g//2==label,axis=1));sizes[label]=len(indices);affected[label,:len(indices)]=indices;assert counts[2*label]==counts[2*label+1]
    return g,counts,affected,sizes

def preflight(m):
    rng=random.Random(367000);fixtures=[]
    for index in range(2):
        raw=[[rng.randrange(8) for _ in range(7)] for _ in range(3)];rows=base.expand(raw);g,counts,_,_=base.layout(rows);mono=base.monogram_table(sum(map(len,rows)),m['unigrams']);pairs=rng.sample(range(37**2),83);key=np.array([c for pair in pairs for c in divmod(pair,37)],np.int64)
        charcounts=np.bincount(key[np.concatenate(rows)],minlength=37).astype(np.int64);before=base.score_segments([key[row] for row in rows],m)['total'];deltas=[]
        for a,b in itertools.combinations(range(37),2):
            delta=global_delta(key,a,b,charcounts,g,m['quad_scores'],mono);trial=np.array([b if c==a else a if c==b else c for c in key],np.int64)
            assert len({tuple(trial[2*j:2*j+2]) for j in range(83)})==83
            scalar=base.score_segments([trial[row] for row in rows],m)['total'];assert abs(delta-(scalar-before))<1e-6;deltas.append(float(delta))
        fixtures.append(dict(raw=raw,key=key.tolist(),deltas=deltas))
    return fixtures

def fit(raw,m,weights,seed,label):
    prefix=base.expand([row[1:2*len(row)//3] for row in raw.values()]);suffix=base.expand([row[2*len(row)//3:] for row in raw.values()]);assert sum(map(len,prefix))==1358 and sum(map(len,suffix))==696
    g,counts,a,sizes=block_layout(prefix);mono=base.monogram_table(1358,m['unigrams']);runs=[];best=-math.inf;selected=None;began=time.monotonic()
    for i in range(8):
        if time.monotonic()-began>=600:return dict(status='UNKNOWN_SAFETY',runs=runs)
        score,key,final,finalkey,changed,evaluated,global_changed,tracekeys,tracescores=native(g,counts,a,sizes,m['quad_scores'],mono,weights,seed+i)
        assert abs(score-base.score_segments([key[row] for row in prefix],m)['total'])<1e-6 and evaluated==16*83*1287
        runs.append(dict(seed=seed+i,score=float(score),key=key.tolist(),final_score=float(final),final_key=finalkey.tolist(),changed=int(changed),evaluated=int(evaluated),global_proposals=16*666,global_accepted=int(global_changed),stage_keys=tracekeys.tolist(),stage_scores=tracescores.tolist()))
        if score>best:best=float(score);selected=key.copy()
    freeze=dict(input_sha256=base.digest(raw),key=selected.tolist(),key_sha256=base.digest(selected.tolist()),score=best,runs=runs);(P/(label+'.freeze.json')).write_text(json.dumps(freeze,indent=2)+'\n')
    decoded={n:[int(selected[2*v+j]) for v in row[1:] for j in (0,1)] for n,row in raw.items()}
    return dict(status='HEURISTIC_CANDIDATE',freeze=freeze,seconds=time.monotonic()-began,decoded=decoded,texts={n:''.join(m['alphabet'][v] for v in row) for n,row in decoded.items()},train_score=base.score_segments([selected[row] for row in prefix],m),reserve_score=base.score_segments([selected[row] for row in suffix],m))

def main():
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());shape={n:corpus['full'][n] for n in corpus['names']};assert sum(map(len,shape.values()))==1036
    m=base.model('en');v=m['values'][:7*len(m['values'])//10];weights=np.bincount(v[:-1]*37+v[1:],minlength=37**2).astype(float)+.5;weights/=weights.sum();fixtures=preflight(m);plants=[base.plant(shape,m,weights,21000+i) for i in range(2)]
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_bytes());control=dict(zip(corpus['names'],next(c['full'] for c in ci['cases'] if c['name']=='control')))
    c3=lambda data:collections.Counter(tuple(row[i:i+3]) for row in data.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    deps=[ROOT/'data/corpus.json',ROOT/'experiments/omission_actual/inputs.json',ROOT/'experiments/learned_digraphs/run.py',ROOT/'experiments/learned_digraphs/kernel.py',ROOT/'experiments/digraph_heatbath/gibbs.py',ROOT/'experiments/digraph_heatbath/run.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/homophonic_language/resources/en.txt',P/'PLAN.md',P/'kernel.py',P/'run.py']
    result=dict(hashes={str(p.relative_to(ROOT)).replace('\\','/'):base.sha(p) for p in deps},model={k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')},pair_weights=weights.tolist(),preflight=fixtures,plants=plants,profiles=[])
    def save():(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    save();gate=True
    for i in range(2):
        label=f'plant{i}';raw=plants[i]['raw'];f=fit(raw,m,weights,367100+10*i,label);entry=dict(label=label,input_sha256=base.digest(raw),result=f,passed=False)
        if f['status']=='HEURISTIC_CANDIDATE':
            truth=plants[i]['plaintext'];correct=sum(a==b for n,row in raw.items() for a,b in zip(f['decoded'][n][2*(2*len(row)//3-1):],truth[n][2*(2*len(row)//3-1):]));blocks=sum(f['decoded'][n][2*j:2*j+2]==truth[n][2*j:2*j+2] for n,row in raw.items() for j in range(2*len(row)//3-1,len(row)-1));entry.update(reserve_characters_correct=correct,reserve_blocks_correct=blocks,passed=correct>=627)
        result['profiles'].append(entry);gate&=entry['passed'];save();print(label,entry['passed'],entry.get('reserve_characters_correct'),entry.get('reserve_blocks_correct'),f.get('seconds'),flush=True)
    result['gate']=gate
    if gate:
        for label,raw,seed in [('actual',shape,367500),('control',control,367600)]:
            f=fit(raw,m,weights,seed,label);result['profiles'].append(dict(label=label,input_sha256=base.digest(raw),result=f));save();print(label,f['status'],flush=True)
            if f['status']=='HEURISTIC_CANDIDATE':
                for n,text in f['texts'].items():print(n,text,flush=True)
    else:print('ACTUAL_CONTROL_UNRUN_GATE',flush=True)
    result['terminal']=True;save()

if __name__=='__main__':main()
