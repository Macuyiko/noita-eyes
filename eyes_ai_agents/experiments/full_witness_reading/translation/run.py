import hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/homophonic_language'))
from experiments.full_witness_reading.translation.engine import anneal
from experiments.homophonic_language.run import trial_delta
from experiments.homophonic_language.language import monogram_table,score_segments
from experiments.numeric_middle_deck.run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def layout(rows):
    grams=np.array([row[t:t+4] for row in rows for t in range(len(row)-3)],dtype=np.int64)
    counts=np.bincount(np.array([c for row in rows for c in row]),minlength=26).astype(np.int64)
    affected=np.zeros((26,len(grams)),dtype=np.int64);sizes=np.zeros(26,dtype=np.int64)
    for c in range(26):
        ids=np.flatnonzero(np.any(grams==c,axis=1));sizes[c]=len(ids);affected[c,:len(ids)]=ids
    return grams,counts,affected,sizes

def mapped(rows,key):return [[int(key[c]) for c in row] for row in rows]
def fixture(plain,m,seed):
    present=set(c for row in plain for c in row);assert len(present)<=26
    chars=sorted(present)+[c for c in range(m['size']) if c not in present][:26-len(present)]
    rng=random.Random(seed);rng.shuffle(chars);inv={v:i for i,v in enumerate(chars)};rows=[[inv[c] for c in row] for row in plain]
    return dict(seed=seed,key=chars,rows=rows,plaintext=plain,key_sha256=sha(dump(chars)),input_sha256=sha(dump(rows)),plaintext_sha256=sha(dump(plain)))

def mechanics(rows,m,seed):
    rng=np.random.default_rng(seed);training=[r[:2*len(r)//3] for r in rows];grams,counts,aff,sizes=layout(training);mono=monogram_table(688,m['unigrams']);kinds=[0,0]
    for t in range(128):
        key=rng.permutation(m['size'])[:26].astype(np.int64);original=key.copy();first=int(rng.integers(26));old=int(key[first]);new=(old+1+int(rng.integers(m['size']-1)))%m['size']
        second=next((i for i,v in enumerate(key) if v==new),-1);kinds[second>=0]+=1
        letters=np.zeros(m['size'],dtype=np.int64)
        for c,n in enumerate(counts):letters[key[c]]+=n
        scores=np.array([m['quad_scores'][((key[g[0]]*m['size']+key[g[1]])*m['size']+key[g[2]])*m['size']+key[g[3]]] for g in grams])
        before=score_segments(mapped(training,key),m)['total']
        delta,_,_=trial_delta(key,first,second,new,counts,letters,grams,aff,sizes,m['quad_scores'],mono,m['size'],scores,np.zeros(len(grams),dtype=np.int64),1,np.empty(len(grams),dtype=np.int64),np.empty(len(grams)))
        after=score_segments(mapped(training,key),m)['total'];assert abs(after-before-delta)<1e-7 and len(set(key.tolist()))==26
        key[first]=old
        if second>=0:key[second]=new
        assert np.array_equal(key,original)
    assert min(kinds)>0;return dict(proposals=128,replacement=kinds[0],swap=kinds[1])

def fit(rows,m,seed,label):
    training=[r[:2*len(r)//3] for r in rows];grams,counts,aff,sizes=layout(training);mono=monogram_table(688,m['unigrams']);profiles=[];started=time.monotonic()
    for j in range(8):
        if time.monotonic()-started>=600:break
        score,key,accepted=anneal(grams,counts,aff,sizes,m['quad_scores'],mono,m['size'],250000,seed+j)
        key=key.tolist();assert len(set(key))==26
        scalar=score_segments(mapped(training,key),m)['total'];assert abs(score-scalar)<1e-6
        profiles.append(dict(seed=seed+j,key=key,key_sha256=sha(dump(key)),score=scalar,accepted=int(accepted),proposals=250000))
        print(label,'restart',j+1,'score',round(score,3),flush=True)
    out=dict(status='HEURISTIC_CANDIDATE' if len(profiles)==8 else 'UNKNOWN_INCOMPLETE',restarts=profiles,seconds=time.monotonic()-started)
    if profiles:
        selected=max(range(len(profiles)),key=lambda j:profiles[j]['score']);key=profiles[selected]['key'];decoded=mapped(rows,key)
        out.update(selected=selected,key=key,key_sha256=profiles[selected]['key_sha256'],decoded=decoded,texts=[''.join(m['alphabet'][c] for c in row) for row in decoded])
    return out

def accuracy(decoded,plain):return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,plain))

def main():
    cb=(ROOT/'data/corpus.json').read_bytes();assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    pb=(P.parent/'result.json').read_bytes();parent=json.loads(pb);actual=list(parent['decoded'].values());assert sum(map(len,actual))==1036
    priorpath=ROOT/'experiments/omission_block_moves/result.json';priorraw=priorpath.read_bytes();prior=json.loads(priorraw)
    models={lang:model(lang) for lang in ('en','fi')};plants={lang:[fixture(prior['plants'][lang][1 if lang=='en' else i]['plaintext'],m,307001+1000*li+i) for i in range(2)] for li,(lang,m) in enumerate(models.items())}
    deps=[P/'PLAN.md',P/'run.py',P/'engine.py',ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/numeric_middle_deck/run.py']
    r=dict(corpus_sha256=sha(cb),parent_sha256=sha(pb),prior_sha256=sha(priorraw),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},versions=dict(numpy=np.__version__,numba=numba.__version__),models={lang:{k:m[k] for k in ('alphabet','source_sha256','normalized_sha256','model_sha256')} for lang,m in models.items()},plants=plants,mechanics={},fits={},actual={},terminal=False)
    def save():(P/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save()
    for lang,m in models.items():r['mechanics'][lang]=mechanics(plants[lang][0]['rows'],m,307850+(lang=='fi'));save()
    print('MECHANICS PASS; FIXTURES FROZEN',flush=True)
    for li,(lang,m) in enumerate(models.items()):
        fm={k:m[k] for k in ('quad_scores','unigrams','size','alphabet')};r['fits'][lang]=[]
        for i,p in enumerate(plants[lang]):
            out=fit(p['rows'],fm,307900+10000*li+100*i,lang+'plant'+str(i));out['suffix_correct']=accuracy(out['decoded'],p['plaintext']);r['fits'][lang].append(out);save();print(lang,i,'RESERVE',out['suffix_correct'],flush=True)
        admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_correct']>=.9*348 for f in r['fits'][lang]);r['actual'][lang]=dict(admitted=admitted);save()
        if admitted:r['actual'][lang]['fit']=fit(actual,fm,308500+10000*li,lang+'fixedwitness');save()
    r['terminal']=True;save();print('ALL TRANSLATION FITS TERMINAL',flush=True)
if __name__=='__main__':main()
