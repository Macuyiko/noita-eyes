import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
import numba
from engine import decode,anneal
from reference import decode as reference
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.language import monogram_table
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def arrays(rows):
    return np.array([c for row in rows for c in row],dtype=np.int64),np.array([0]+list(itertools.accumulate(map(len,rows))),dtype=np.int64)

def fixtures():
    rng=np.random.default_rng(299100);records=[]
    for n in range(3,9):
        for case in range(2):
            row=rng.integers(0,83,size=n).tolist();key=rng.integers(0,3,size=166,dtype=np.int64)
            quad=rng.uniform(-6,-.01,size=3**4);probs=np.array([.2,.3,.5]);mono=monogram_table(n,probs)
            raw,starts=arrays([row]);score,out,markov=decode(raw,starts,key,quad,3,mono)
            oracle=reference([row],key,quad,3,probs)
            best=-math.inf
            for bits in itertools.product(range(2),repeat=n):
                text=[int(key[2*c+b]) for c,b in zip(row,bits)]
                value=sum(float(quad[((a*3+b)*3+c)*3+d]) for a,b,c,d in zip(text,text[1:],text[2:],text[3:]))
                best=max(best,value)
            assert abs(markov-best)<1e-10 and out.tolist()==oracle['decoded'][0] and abs(score-oracle['total'])<1e-9
            records.append(dict(length=n,case=case,score=float(score),markov=float(markov),paths=2**n))
    # Singleton candidate pairs force static strings; changing them changes output.
    raw,starts=arrays([[0,1,2,3,4]]);quad=np.zeros(81);probs=np.array([.2,.3,.5])
    for ch in (0,1):
        _,out,_=decode(raw,starts,np.full(166,ch,dtype=np.int64),quad,3,monogram_table(5,probs))
        assert out.tolist()==[ch]*5
    return records

def plant(lengths,m,index,seed):
    reserve=m['values'][9*len(m['values'])//10:];offset=9000+3000*index
    values=reserve[offset:offset+1036].tolist();assert len(values)==1036,(m['alphabet'],len(reserve),offset)
    plain=[];at=0
    for n in lengths:plain.append(values[at:at+n]);at+=n
    counts=collections.Counter(values);groups={c:1 for c in counts}
    while sum(groups.values())<82:
        c=max(groups,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(seed);ranks=list(range(82));rng.shuffle(ranks);F=[0]*83;pools={};at=0
    for c in sorted(groups):
        pools[c]=ranks[at:at+groups[c]];at+=groups[c]
        for rank in pools[c]:F[rank]=c
    C=list(range(83));rng.shuffle(C);raw=[];codes=[]
    for text in plain:
        prev=None;row=[];rr=[]
        for ch in text:
            rank=rng.choice(pools[ch]);available=C if prev is None else [c for c in C if c!=prev]
            prev=available[rank];row.append(prev);rr.append(rank)
        raw.append(row);codes.append(rr)
    q={c:i for i,c in enumerate(C)}
    decoded=[[F[q[c]-int(t>0 and q[row[t-1]]<q[c])] for t,c in enumerate(row)] for row in raw]
    assert decoded==plain
    pairs=[reading for c in range(83) for reading in (F[q[c]],F[q[c]-1])]
    return dict(seed=seed,offset=offset,reserve_start_fraction='.9',C=C,F=F,pairs=pairs,rows=raw,codes=codes,plaintext=plain,key_sha256=sha(dump([C,F])),input_sha256=sha(dump(raw)),plaintext_sha256=sha(dump(plain)),reading_sha256=sha(dump(pairs)))

def fit(rows,m,seed,label):
    training=[r[:2*len(r)//3] for r in rows];raw,starts=arrays(training);mono=monogram_table(len(raw),m['unigrams'])
    records=[];started=time.monotonic()
    for restart in range(8):
        if time.monotonic()-started>=600:break
        score,key,accepted=anneal(raw,starts,m['quad_scores'],mono,m['unigrams'],25000,seed+restart)
        ref=reference(training,key,m['quad_scores'],m['size'],m['unigrams'])
        assert abs(score-ref['total'])<1e-6
        records.append(dict(seed=seed+restart,key=key.tolist(),key_sha256=sha(dump(key.tolist())),score=ref['total'],accepted=int(accepted),proposals=25000))
        print(label,'restart',restart+1,'score',round(score,3),flush=True)
    selected=max(range(len(records)),key=lambda i:records[i]['score']) if records else None
    result=dict(status='HEURISTIC_CANDIDATE' if len(records)==8 else 'UNKNOWN_INCOMPLETE',restarts=records,selected=selected,seconds=time.monotonic()-started)
    if selected is not None:
        best=records[selected];decoded=reference(rows,best['key'],m['quad_scores'],m['size'],m['unigrams'])
        result.update(key=best['key'],key_sha256=best['key_sha256'],decoded=decoded['decoded'],texts=[''.join(m['alphabet'][c] for c in row) for row in decoded['decoded']])
    return result

def accuracy(decoded,plain):
    return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,plain))

def main():
    cb=(ROOT/'data/corpus.json').read_bytes();corpus=json.loads(cb);rows=list(corpus['full'].values());lengths=list(map(len,rows))
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(lengths)==1036
    toy=fixtures();models={lang:model(lang) for lang in ('en','fi')}
    plants={lang:[plant(lengths,m,i,299001+1000*mi+i) for i in range(2)] for mi,(lang,m) in enumerate(models.items())}
    dependencies=[P/'run.py',P/'engine.py',P/'reference.py',P/'PLAN.md',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py']
    result=dict(corpus_sha256=sha(cb),versions=dict(numpy=np.__version__,numba=numba.__version__),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in dependencies},sources={lang:{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']} for lang,m in models.items()},fixtures=toy,plants=plants,fits={},actual_fits={},terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save();print('FIXTURES PASS; FOUR FRESH INPUTS FROZEN',flush=True)
    for mi,(lang,m) in enumerate(models.items()):
        result['fits'][lang]=[]
        for i,p in enumerate(plants[lang]):
            truepairs=reference(p['rows'],p['pairs'],m['quad_scores'],m['size'],m['unigrams'])
            diagnostic=dict(decoded=truepairs['decoded'],suffix_correct=accuracy(truepairs['decoded'],p['plaintext']),suffix_total=348,scope='supplied true unordered pairs; NOT fitter initialization')
            fitted=fit(p['rows'],m,299900+10000*mi+100*i,lang+'plant'+str(i))
            fitted['oracle_diagnostic']=diagnostic
            if 'decoded' in fitted:fitted['suffix_correct']=accuracy(fitted['decoded'],p['plaintext']);fitted['suffix_total']=348
            result['fits'][lang].append(fitted);save();print(lang,'plant',i,'reserve',fitted.get('suffix_correct'),'oracle',diagnostic['suffix_correct'],flush=True)
        admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_correct']>=.9*348 for f in result['fits'][lang])
        result['actual_fits'][lang]=dict(admitted=admitted);save()
        if admitted:
            controlpath=ROOT/'experiments/omission_actual/inputs.json';controlraw=controlpath.read_bytes()
            assert sha(controlraw)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
            controls=json.loads(controlraw)['cases'];ctrl=next(c['full'] for c in controls if c['name']=='control')
            result['control_sha256']=sha(controlraw)
            for name,data in [('actual',rows),('control',list(ctrl.values()))]:
                result['actual_fits'][lang][name]=fit(data,m,300500+10000*mi+(100 if name=='control' else 0),lang+name);save()
    result['terminal']=True;save();print('ALL FITS TERMINAL',flush=True)
if __name__=='__main__':main()
