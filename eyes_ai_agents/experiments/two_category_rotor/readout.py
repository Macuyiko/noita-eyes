import hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from numba import njit
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.run import layout,trial_delta,gram_score
from language import score_segments,monogram_table
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def decode(row,positions):
    deck=[positions.index(i) for i in range(83)];heads=list(range(1,72,2));out=[]
    for t,c in enumerate(row):
        rank=deck.index(c)
        if rank not in heads+[82]:return {'status':'INVALID_HEAD','body_position':t,'raw_position':t+1,'head':rank}
        if rank==82:out.append(36);deck[81],deck[82]=deck[82],deck[81]
        else:out.append(heads.index(rank));deck=deck[1:]+deck[:1]
    return {'status':'COMPLETE','heads':out}
@njit
def anneal(grams,glyph_counts,affected,sizes,quad,mono,steps,seed):
    np.random.seed(seed);key=np.zeros(83,np.int64);key[:36]=np.random.permutation(36);key[36]=36
    letter_counts=np.zeros(37,np.int64)
    for g in range(83):letter_counts[key[g]]+=glyph_counts[g]
    scores=np.empty(len(grams));total=0.
    for i in range(len(grams)):scores[i]=gram_score(key,grams[i],quad,37);total+=scores[i]
    for c in range(37):total+=mono[c,letter_counts[c]]
    best=total;bestkey=key.copy();marks=np.zeros(len(grams),np.int64);touched=np.empty(len(grams),np.int64);trial=np.empty(len(grams));accepted=0
    for step in range(steps):
        a=np.random.randint(36);b=np.random.randint(36);old=key[a];new=key[b]
        if a==b:continue
        delta,length,mass=trial_delta(key,a,b,new,glyph_counts,letter_counts,grams,affected,sizes,quad,mono,37,scores,marks,step+1,touched,trial)
        temperature=15.*math.exp(math.log(.5/15.)*step/max(1,steps-1))
        if delta>=0 or np.random.random()<math.exp(delta/temperature):
            accepted+=1;letter_counts[old]-=mass;letter_counts[new]+=mass
            for i in range(length):scores[touched[i]]=trial[i]
            total+=delta
            if total>best:best=total;bestkey=key.copy()
        else:key[a]=old;key[b]=new
    return best,bestkey,accepted
def fit(prefix,m,label,seed):
    segments=[np.array(x,np.int64) for x in prefix.values()];grams,counts,affected,sizes=layout(segments);mono=monogram_table(679,m['unigrams'])
    best=-math.inf;selected=None;records=[];start=time.monotonic()
    for i in range(8):
        if time.monotonic()-start>=600:return {'status':'UNKNOWN_TIMEOUT','restarts':records}
        score,key,accepted=anneal(grams,counts,affected,sizes,m['quad_scores'],mono,250000,seed+i)
        scalar=score_segments([key[x] for x in segments],m)['total'];assert abs(score-scalar)<1e-6
        records.append({'seed':seed+i,'mapping':key.tolist(),'score':scalar,'accepted':int(accepted)})
        if score>best:best=score;selected=key.copy()
    freeze={'mapping':selected.tolist(),'key_sha256':digest(selected.tolist()),'score':best,'restarts':records,'prefix_sha256':digest(prefix)}
    (P/f'{label}.headfreeze.json').write_text(json.dumps(freeze,indent=2)+'\n');return {'status':'HEURISTIC_CANDIDATE','freeze':freeze,'seconds':time.monotonic()-start}
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal'];truth=json.loads((P/'truth.json').read_text())
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    datasets={'plant':truth['raw'],'actual':rows,'control':control};m=model('en')
    out={'result_sha256':sha(P/'result.json'),'code_sha256':sha(Path(__file__)),'profiles':[]}
    for record in r['profiles']:
        label=record['label'];key=record['result']['positions']
        if key is None:continue
        raw=datasets[label];prefix={}
        for name,row in raw.items():
            d=decode(row[1:2*len(row)//3],key);assert d['status']=='COMPLETE';prefix[name]=d['heads']
        f=fit(prefix,m,label,{'plant':336100,'actual':336500,'control':336600}[label]);entry={'label':label,'head_fit':f,'panels':{}}
        if f['status']=='HEURISTIC_CANDIDATE':
            headmap=f['freeze']['mapping']
            for name,row in raw.items():
                d=decode(row[1:],key)
                if d['status']=='COMPLETE':d['text']=''.join(m['alphabet'][headmap[h]] for h in d['heads'])
                entry['panels'][name]=d
            if label=='plant':
                entry['original_position_matches']=sum(a==b for a,b in zip(key,truth['positions']))
                entry['reserve_correct']=sum(sum(headmap[h]==c for h,c in zip(entry['panels'][name]['heads'][2*len(raw[name])//3-1:],plain[2*len(raw[name])//3-1:])) for name,plain in truth['plaintext'].items() if entry['panels'][name]['status']=='COMPLETE')
        out['profiles'].append(entry);(P/'readout.json').write_text(json.dumps(out,indent=2)+'\n')
        print(label,entry.get('original_position_matches'),entry.get('reserve_correct'),flush=True)
        for name,panel in entry['panels'].items():print(name,panel.get('text',panel),flush=True)
    (P/'readout.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
