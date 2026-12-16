import collections,hashlib,json,math,random,re,sys,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.run import anneal,layout
from language import monogram_table,score_segments
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def codec(rows,initial,encode=False):
    result={}
    for name,row in rows.items():
        deck=initial[:];out=[]
        for v in row:
            rank=v if encode else deck.index(v);card=deck.pop(rank);deck.insert(0,card);out.append(card if encode else rank)
        result[name]=out
    return result
def fit(ranks,m,seed,label):
    train=[np.array(row[:2*(len(row)+1)//3-1],np.int64) for row in ranks.values()];suffix=[np.array(row[2*(len(row)+1)//3-1:],np.int64) for row in ranks.values()]
    grams,counts,affected,sizes=layout(train);mono=monogram_table(679,m['unigrams']);best=-math.inf;key=None;records=[];started=time.monotonic()
    for i in range(8):
        if time.monotonic()-started>=600:return {'status':'UNKNOWN_TIMEOUT','restarts':records}
        native,candidate,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,m['unigrams'],250000,seed+i)
        scalar=score_segments([candidate[row] for row in train],m)['total'];assert abs(native-scalar)<1e-6
        records.append({'seed':seed+i,'mapping':candidate.tolist(),'score':scalar,'accepted':int(accepted)})
        if native>best:best=native;key=candidate.copy()
    freeze={'mapping':key.tolist(),'key_sha256':digest(key.tolist()),'input_sha256':digest(ranks),'restarts':records,'score':best}
    (P/f'{label}.freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
    decoded={name:key[np.array(row)].tolist() for name,row in ranks.items()}
    return {'status':'HEURISTIC_CANDIDATE','freeze':freeze,'decoded':decoded,'texts':{name:''.join(m['alphabet'][v] for v in vs) for name,vs in decoded.items()},'train_score':score_segments([key[row] for row in train],m),'suffix_score':score_segments([key[row] for row in suffix],m),'seconds':time.monotonic()-started}
def plant(rows,m,index,initial):
    reserve=m['values'][8*len(m['values'])//10:];offset=(index+1)*len(reserve)//3;at=offset;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1;assert len(plain[name])==len(row)-1
    counts=collections.Counter(v for row in plain.values() for v in row);groups={v:1 for v in counts}
    while sum(groups.values())<82:
        v=max(groups,key=lambda v:(counts[v]/(groups[v]+1),-v));groups[v]+=1
    rng=random.Random(337001+index);labels=list(range(1,83));rng.shuffle(labels);mapping=[0]*83;pools={};at=0
    for v in sorted(groups):
        pools[v]=labels[at:at+groups[v]];at+=groups[v]
        for rank in pools[v]:mapping[rank]=v
    ranks={name:[rng.choice(pools[v]) for v in text] for name,text in plain.items()};body=codec(ranks,initial,True)
    raw={name:[rng.randrange(83)]+vs for name,vs in body.items()};assert codec(body,initial)==ranks
    return {'offset':offset,'plaintext':plain,'mapping':mapping,'key_sha256':digest(mapping),'ranks':ranks,'raw':raw,'input_sha256':digest(raw)}
def main():
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    prior=json.loads((ROOT/'experiments/wand_name_table/report.json').read_text());names=prior['members'][0]['tables'][0]['strings'];assert len(names)==len(set(names))==83
    initial=sorted(range(83),key=lambda i:(names[i].casefold(),i));m=model('en')
    rng=random.Random(337000)
    for _ in range(16):
        ranks={name:[rng.randrange(83) for _ in row[1:]] for name,row in rows.items()};assert codec(codec(ranks,initial,True),initial)==ranks
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',Path(__file__),ROOT/'experiments/wand_name_table/report.json',ROOT/'experiments/wand_name_table/audit.json',ROOT/'experiments/wand_name_table/member0.lua.source.txt',ROOT/'experiments/homophonic_language/resources/en.txt',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/omission_actual/inputs.json']
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'initial_deck':initial,'initial_key_sha256':digest(initial),'names':names,'model':{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']},'plants':[],'actual':None,'control':None}
    def save():(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    for i in range(2):
        p=plant(rows,m,i,initial);r['plants'].append(p);save();p['fit']=fit(p['ranks'],m,337100+10*i,f'plant{i}')
        p['reserve_correct']=sum(sum(a==b for a,b in zip(p['fit']['decoded'][name][2*len(p['raw'][name])//3-1:],true[2*len(p['raw'][name])//3-1:])) for name,true in p['plaintext'].items());save();print('plant',i,p['reserve_correct'],'/348',flush=True)
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    for label,raw,seed in [('actual',rows,337500),('control',control,337600)]:
        ranks=codec({name:row[1:] for name,row in raw.items()},initial);f=fit(ranks,m,seed,label);f['ranks']=ranks;r[label]=f;save();print(label,f['suffix_score'],flush=True)
        for name,text in f['texts'].items():print(name,text,flush=True)
    r['terminal']=True;save()
if __name__=='__main__':main()
