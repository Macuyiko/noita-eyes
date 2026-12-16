import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
import numba
from engine import anneal,layout,prior
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def encode(codes,C):
    result=[]
    for row in codes:
        previous=None;out=[]
        for rank in row:
            available=C if previous is None else [c for c in C if c!=previous]
            previous=available[rank];out.append(previous)
        result.append(out)
    return result

def decode(rows,C,F):
    q={c:i for i,c in enumerate(C)}
    return [[F[q[c]-(i>0 and q[row[i-1]]<q[c])] for i,c in enumerate(row)] for row in rows]

def plant(lengths,m,index,seed):
    reserved=m['values'][8*len(m['values'])//10:];offset=16000+3000*index;values=reserved[offset:offset+1036].tolist();assert len(values)==1036
    plain=[];at=0
    for n in lengths:plain.append(values[at:at+n]);at+=n
    counts=collections.Counter(values);groups={c:1 for c in counts}
    while sum(groups.values())<82:
        c=max(groups,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(seed);ranks=list(range(82));rng.shuffle(ranks);F=[0]*83;pools={};at=0
    for c in sorted(groups):
        pool=ranks[at:at+groups[c]];at+=groups[c];pools[c]=pool
        for rank in pool:F[rank]=c
    C=list(range(83));rng.shuffle(C);codes=[[rng.choice(pools[c]) for c in row] for row in plain];raw=encode(codes,C)
    assert decode(raw,C,F)==plain
    return dict(seed=seed,offset=offset,C=C,F=F,codes=codes,plaintext=plain,rows=raw,key_sha256=sha(dump([C,F])),input_sha256=sha(dump(raw)),plaintext_sha256=sha(dump(plain)))

def fit(rows,m,seed,label):
    arrays=layout([row[:2*len(row)//3] for row in rows]);raw,prev,starts,ns,windows,pw,ps=arrays
    mono=prior.monogram_table(688,m['unigrams']);profiles=[];started=time.monotonic()
    for restart in range(16):
        if time.monotonic()-started>=600:break
        out=anneal(raw,prev,windows,pw,ps,m['quad_scores'],mono,m['unigrams'],1000000,seed+restart,restart!=0,False,False)
        C=out[1].tolist();F=out[2].tolist();decoded=decode(rows,C,F);train=[row[:2*len(row)//3] for row in decoded]
        scored=prior.score_segments(train,m);assert abs(scored['total']-out[0])<1e-5 and sum(out[3])==1000000
        profiles.append(dict(seed=seed+restart,C=C,F=F,key_sha256=sha(dump([C,F])),score=scored,attempts=out[3].tolist(),accepted=out[4].tolist()))
        print(label,'restart',restart+1,'score',round(scored['total'],3),flush=True)
    selected=max(range(len(profiles)),key=lambda i:profiles[i]['score']['total']) if profiles else None
    result=dict(status='HEURISTIC_CANDIDATE' if len(profiles)==16 else 'UNKNOWN_INCOMPLETE',profiles=profiles,selected=selected,seconds=time.monotonic()-started)
    if selected is not None:
        best=profiles[selected];decoded=decode(rows,best['C'],best['F']);suffix=[a[2*len(a)//3:] for a in decoded]
        result.update(decoded=decoded,texts=[''.join(m['alphabet'][v] for v in row) for row in decoded],suffix_score=prior.score_segments(suffix,m))
    return result

def accuracy(fit,p):
    if fit['status']!='HEURISTIC_CANDIDATE':return 0.
    correct=0
    for predicted,true in zip(fit['decoded'],p['plaintext']):
        cut=2*len(true)//3;correct+=sum(a==b for a,b in zip(predicted[cut:],true[cut:]))
    return correct/348

def main():
    cb=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(cb);rows=list(corpus['full'].values());lengths=list(map(len,rows))
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(lengths)==1036
    models={lang:model(lang) for lang in ('en','fi')};plants={lang:[plant(lengths,models[lang],i,291001+1000*mi+i) for i in range(2)] for mi,lang in enumerate(models)}
    deps=[P/'run.py',P/'engine.py',P/'make_engine.py',P/'PLAN.md',P.parent/'keyed_previous_omission/engine.py',P.parent/'keyed_rank/run.py',P.parent/'homophonic_language/language.py',P.parent/'homophonic_language/run.py',P.parent/'numeric_middle_deck/run.py']
    result=dict(corpus_sha256=sha(cb),versions=dict(numpy=np.__version__,numba=numba.__version__),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},
                sources={lang:{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']} for lang,m in models.items()},plants=plants,fits={},actual_fits={},terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save()
    traceplant=plants['en'][0];arrays=layout([r[:2*len(r)//3] for r in traceplant['rows']]);m=models['en']
    trace=anneal(arrays[0],arrays[1],arrays[4],arrays[5],arrays[6],m['quad_scores'],prior.monogram_table(688,m['unigrams']),m['unigrams'],512,291850,False,True,True)
    assert sum(trace[3])==512 and all(trace[3]>0)
    np.savez_compressed(P/'trace.npz',initial_C=trace[5],initial_F=trace[6],initial_score=trace[7],best_C=trace[1],best_F=trace[2],best_score=trace[0],trial_C=trace[8],trial_F=trace[9],state_C=trace[10],state_F=trace[11],scores=trace[12])
    result['trace_sha256']=sha((P/'trace.npz').read_bytes());save();print('TRACE READY',flush=True)
    for mi,lang in enumerate(models):
        result['fits'][lang]=[]
        for i,p in enumerate(plants[lang]):
            fitresult=fit(p['rows'],models[lang],291900+10000*mi+100*i,f'{lang}plant{i}')
            fitresult['suffix_accuracy']=accuracy(fitresult,p);result['fits'][lang].append(fitresult);save()
            print(lang,'PLANT',i,'ACCURACY',fitresult['suffix_accuracy'],flush=True)
        admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in result['fits'][lang]);result['actual_fits'][lang]=dict(admitted=admitted);save()
        if admitted:
            ctrlpath=ROOT/'experiments/omission_actual/inputs.json';ctrlraw=ctrlpath.read_bytes();assert sha(ctrlraw)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
            control=next(c['full'] for c in json.loads(ctrlraw)['cases'] if c['name']=='control');result['control_sha256']=sha(ctrlraw)
            for name,data in [('actual',rows),('control',control)]:result['actual_fits'][lang][name]=fit(data,models[lang],292400+10000*mi+(100 if name=='control' else 0),lang+name);save()
    result['terminal']=True;save();print('ALL FITS TERMINAL',flush=True)

if __name__=='__main__':main()
