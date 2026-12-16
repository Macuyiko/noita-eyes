import collections,hashlib,json,math,random,sys,time
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/polyphonic_viterbi'))
from block_engine import sweep
from experiments.polyphonic_viterbi.run import arrays
from experiments.polyphonic_viterbi.reference import decode as reference
from experiments.numeric_middle_deck.run import model
from experiments.homophonic_language.language import monogram_table
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def plant20(lengths,m,index,seed):
    reserve=m['values'][8*len(m['values'])//10:];offset=15000+3000*index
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
    C=list(range(83));rng.shuffle(C);rows=[];codes=[]
    for text in plain:
        previous=None;row=[];rr=[]
        for ch in text:
            rank=rng.choice(pools[ch]);available=C if previous is None else [c for c in C if c!=previous]
            previous=available[rank];row.append(previous);rr.append(rank)
        rows.append(row);codes.append(rr)
    q={c:i for i,c in enumerate(C)}
    assert [[F[q[c]-int(t>0 and q[row[t-1]]<q[c])] for t,c in enumerate(row)] for row in rows]==plain
    pairs=[v for c in range(83) for v in (F[q[c]],F[q[c]-1])]
    return dict(seed=seed,offset=offset,reserve_start_fraction='.8',C=C,F=F,pairs=pairs,rows=rows,codes=codes,plaintext=plain,key_sha256=sha(dump([C,F])),input_sha256=sha(dump(rows)),plaintext_sha256=sha(dump(plain)),reading_sha256=sha(dump(pairs)))

def fixtures():
    rng=np.random.default_rng(300100);records=[]
    for n in range(3,9):
        for case in range(2):
            rows=[[0]*n];raw,starts=arrays(rows);key=rng.integers(0,3,size=166,dtype=np.int64);quad=rng.uniform(-6,-.01,size=81);probs=np.array([.2,.3,.5]);mono=monogram_table(n,probs)
            initial=key.copy();best=reference(rows,key,quad,3,probs)['total'];pair=key[:2].tolist();scores=[]
            for a in range(3):
                for b in range(3):
                    candidate=key.copy();candidate[:2]=[a,b];score=reference(rows,candidate,quad,3,probs)['total'];scores.append(score)
                    if score>best:best=score;pair=[a,b]
            out=sweep(raw,starts,key,quad,mono,3,300200+10*n+case)
            result,score,order,chosen,curve,counts=out
            assert np.array_equal(initial,key) and sorted(order.tolist())==list(range(83)) and counts.tolist()==[9]*83
            assert np.array_equal(result[2:],initial[2:])
            got=reference(rows,result,quad,3,probs);assert abs(got['total']-best)<1e-9 and abs(score-best)<1e-9
            assert np.all(np.diff(curve)>=-1e-10)
            replay=initial.copy()
            for c,selected in zip(order,chosen):replay[2*c:2*c+2]=selected
            assert np.array_equal(replay,result)
            records.append(dict(n=n,case=case,initial=initial.tolist(),quad=quad.tolist(),probs=probs.tolist(),result=result.tolist(),score=float(score),candidate_scores=scores,order=order.tolist(),chosen=chosen.tolist(),curve=curve.tolist(),counts=counts.tolist()))
    return records

def fit(rows,m,seed,label,progress):
    training=[row[:2*len(row)//3] for row in rows];raw,starts=arrays(training);mono=monogram_table(len(raw),m['unigrams'])
    output=dict(status='RUNNING',starts=[],sweeps=[]);started=time.monotonic();incomplete=False
    for restart in range(4):
        rng=np.random.default_rng(seed+restart);initial=rng.choice(m['size'],size=166,p=m['unigrams']).astype(np.int64);key=initial.copy()
        output['starts'].append(dict(seed=seed+restart,key=initial.tolist(),key_sha256=sha(dump(initial.tolist()))))
        for iteration in range(4):
            if time.monotonic()-started>=600:incomplete=True;break
            sweepseed=seed+1000+10*restart+iteration
            out=sweep(raw,starts,key,m['quad_scores'],mono,m['size'],sweepseed)
            key,score,order,chosen,curve,counts=out
            scalar=reference(training,key,m['quad_scores'],m['size'],m['unigrams']);assert abs(score-scalar['total'])<1e-6
            rec=dict(restart=restart,iteration=iteration,seed=sweepseed,key=key.tolist(),key_sha256=sha(dump(key.tolist())),score=scalar['total'],order=order.tolist(),chosen=chosen.tolist(),curve=curve.tolist(),counts=counts.tolist())
            output['sweeps'].append(rec);output['seconds']=time.monotonic()-started;progress(output)
            print(label,'restart',restart+1,'sweep',iteration+1,'score',round(score,3),flush=True)
        if incomplete:break
    output['status']='HEURISTIC_CANDIDATE' if len(output['sweeps'])==16 else 'UNKNOWN_INCOMPLETE'
    output['seconds']=time.monotonic()-started
    if output['sweeps']:
        selected=max(range(len(output['sweeps'])),key=lambda j:output['sweeps'][j]['score']);rec=output['sweeps'][selected]
        decoded=reference(rows,rec['key'],m['quad_scores'],m['size'],m['unigrams'])['decoded']
        output.update(selected=selected,key=rec['key'],key_sha256=rec['key_sha256'],decoded=decoded,texts=[''.join(m['alphabet'][c] for c in row) for row in decoded])
    progress(output);return output

def correct(decoded,plain):return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,plain))

def main():
    assert not (P/'result.json').exists()
    cb=(ROOT/'data/corpus.json').read_bytes();rows=list(json.loads(cb)['full'].values());lengths=list(map(len,rows))
    assert sha(cb)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(lengths)==1036
    toys=fixtures();models={lang:model(lang) for lang in ('en','fi')}
    plants={lang:[plant20(lengths,m,i,300001+1000*mi+i) for i in range(2)] for mi,(lang,m) in enumerate(models.items())}
    deps=[P/'PLAN.md',P/'run.py',P/'block_engine.py',ROOT/'experiments/polyphonic_viterbi/run.py',ROOT/'experiments/polyphonic_viterbi/engine.py',ROOT/'experiments/polyphonic_viterbi/reference.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/language.py']
    initial={name:sha((P/name).read_bytes()) for name in ('PLAN.initial.md','run.initial.py')}
    result=dict(corpus_sha256=sha(cb),versions=dict(numpy=np.__version__,numba=numba.__version__),dependencies={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in deps},initial_preflight=dict(status='INVALID_SETUP',reason='Finnish final10percent reserve15548 insufficient for offset15000+1036; zero recovery fits ran',preserved_hashes=initial),fixtures=toys,sources={lang:{k:m[k] for k in ['alphabet','source_sha256','normalized_sha256','model_sha256']} for lang,m in models.items()},plants=plants,fits={},actual_fits={},terminal=False)
    def save():(P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save();print('BLOCK FIXTURES PASS; FRESH PLANTS FROZEN',flush=True)
    for mi,(lang,m) in enumerate(models.items()):
        fitmodel={k:m[k] for k in ('quad_scores','unigrams','size','alphabet')};result['fits'][lang]=[None,None]
        for i,p in enumerate(plants[lang]):
            def progress(out):result['fits'][lang][i]=out;save()
            fitted=fit(p['rows'],fitmodel,300900+10000*mi+100*i,lang+'plant'+str(i),progress)
            if 'decoded' in fitted:fitted['suffix_correct']=correct(fitted['decoded'],p['plaintext']);fitted['suffix_total']=348
            oracle=reference(p['rows'],p['pairs'],m['quad_scores'],m['size'],m['unigrams'])['decoded']
            fitted['oracle_diagnostic']=dict(decoded=oracle,suffix_correct=correct(oracle,p['plaintext']),suffix_total=348)
            progress(fitted);print(lang,'plant',i,'RESERVE',fitted.get('suffix_correct'),'ORACLE',fitted['oracle_diagnostic']['suffix_correct'],flush=True)
        admitted=all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_correct']>=.9*348 for f in result['fits'][lang]);result['actual_fits'][lang]=dict(admitted=admitted);save()
        if admitted:
            cp=ROOT/'experiments/omission_actual/inputs.json';cr=cp.read_bytes();assert sha(cr)=='72d7c97ed01c1af3fdcad315c558a1fcfc04cb551a8540309b52258e5688ff28'
            ctrl=next(c['full'] for c in json.loads(cr)['cases'] if c['name']=='control');result['control_sha256']=sha(cr)
            for name,data in [('actual',rows),('control',list(ctrl.values()))]:
                def progress_actual(out):result['actual_fits'][lang][name]=out;save()
                fitted=fit(data,fitmodel,301500+10000*mi+(100 if name=='control' else 0),lang+name,progress_actual);progress_actual(fitted)
    result['terminal']=True;save();print('ALL BLOCK FITS TERMINAL',flush=True)
if __name__=='__main__':main()
